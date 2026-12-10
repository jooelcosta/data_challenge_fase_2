"""Integração com PostgreSQL real e transporte HTTP controlado."""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from unittest.mock import Mock, patch
from uuid import UUID

import requests
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from src.ingestao.__main__ import main
from src.ingestao.collector import Collector
from src.ingestao.pipeline import Pipeline, month_key, shift_month
from src.ingestao.sources import (
    AGGREGATES, IND, IPCA, MUNICIPALITIES, PIB, POP, STATES, VAB, series_request,
)
from src.ingestao.store import Pending, Store, connect

from test_bronze import CODES, ibge_payload, response

TEST_URL = os.environ.get("BRONZE_TEST_DB_URL")
CONFIG = {"modo": "revisao"}


@unittest.skipUnless(TEST_URL, "BRONZE_TEST_DB_URL ausente")
class PostgresTest(unittest.TestCase):
    def setUp(self):
        try:
            self.connection = self.enterContext(connect(TEST_URL))
        except (SQLAlchemyError, ValueError, ImportError, Pending):
            self.fail("Falha ao conectar ao PostgreSQL de teste.")
        self.store = Store(self.connection)
        self.get = Mock()
        self.client = Collector(self.store, self.get, interval=0, sleep=lambda _: None,
                                jitter=lambda *_: 0)

    def rows(self, run):
        with self.connection.begin():
            return self.store.query(
                """SELECT * FROM bronze.lote WHERE execucao_id=:run ORDER BY id""",
                run=run,
            ).mappings().all()

    def test_evidence_before_acceptance_and_after_invalid_response(self):
        request = series_request(IPCA, "202610")
        valid = b'[{"valor":"0"}, {"valor":"-"}, {"valor":"..."}]\n'
        invalid = b" {\n invalid JSON\n"
        self.get.side_effect = [
            response(400, body=valid), response(200, body=invalid), requests.ConnectionError(),
        ]
        with self.assertRaisesRegex(Pending, "evidência pendente"), self.store.run(None, CONFIG):
            run = self.store.execution
            for i, message in enumerate(("HTTP 400", "JSON inválido", "transporte"), 1):
                with self.assertRaisesRegex(Pending, message):
                    self.client.load(request, lambda x: x)
                row, = self.rows(run)
                self.assertEqual(row["tentativas"], i)
                self.assertIsNotNone(row["coletado_em"])
                if i == 1:
                    self.assertEqual(row["corpo"].encode(), valid)
                    self.assertEqual(row["resposta"], [{"valor": "0"}, {"valor": "-"},
                                                       {"valor": "..."}])
                else:
                    self.assertEqual(row["corpo"].encode(), invalid)
                    self.assertIsNone(row["resposta"])
                    self.assertEqual(row["http_status"], 200)
                    if i == 2:
                        last_http_at = row["coletado_em"]
                    else:
                        self.assertEqual(row["coletado_em"], last_http_at)
            with self.assertRaises(IntegrityError), self.connection.begin():
                self.store.query(
                    """INSERT INTO bronze.lote (execucao_id, chave, fonte, rota, parametros)
                       VALUES (:run, :key, 'IBGE', :route, '{}')""",
                    run=run, key=row["chave"], route=row["rota"],
                )
            with self.assertRaises(IntegrityError), self.connection.begin():
                self.store.query("UPDATE bronze.lote SET tentativas=-1 WHERE id=:id", id=row["id"])
            with self.assertRaises(IntegrityError), self.connection.begin():
                self.store.query("UPDATE bronze.lote SET lote_pai_id=-1 WHERE id=:id", id=row["id"])
            raise Pending("evidência pendente")


    def test_retains_bytes_when_postgresql_text_cannot_represent_response(self):
        request = series_request(IPCA, "202610")
        self.get.return_value = response(200, body=b"\xff\x00corpo")
        with self.assertRaisesRegex(Pending, "JSON inválido"), self.store.run(None, CONFIG):
            run = self.store.execution
            self.client.load(request, lambda x: x)
        row, = self.rows(run)
        self.assertIsNone(row["corpo"])
        self.assertEqual(bytes(row["corpo_bytes"]), b"\xff\x00corpo")
        self.assertIsNone(row["resposta"])

    def test_lock_survives_commit_with_controlled_read_write(self):
        if os.environ.get("BRONZE_REQUIRE_TLS") == "1":
            self.assertTrue(self.connection.connection.driver_connection.info.ssl_in_use)
        self.store = Store(self.connection, origin="simulada")
        self.client.store = self.store
        with self.store.run(None, CONFIG):
            run = self.store.execution
            self.get.return_value = response(200, ibge_payload(IPCA, "202610", {"1": "0.10"}))
            self.client.load(series_request(IPCA, "202610"), lambda x: x)
            with connect(TEST_URL) as second:
                other = Store(second, origin="simulada")
                with self.assertRaisesRegex(Pending, "em andamento"), other.run(run, None):
                    self.fail("bloqueio não foi mantido após o commit")
                with second.begin():
                    result = other.query(
                        "SELECT status, resposta FROM bronze.lote WHERE execucao_id=:run", run=run,
                    ).mappings().one()
                self.assertEqual(result["status"], "aceito")
                with second.begin():
                    self.assertEqual(other.query(
                        "SELECT count(*) FROM bronze.lote_oficial WHERE execucao_id=:run", run=run,
                    ).scalar_one(), 0)
                self.assertEqual(result["resposta"], ibge_payload(IPCA, "202610", {"1": "0.10"}))

    def test_official_history_excludes_simulated_municipal_evidence(self):
        simulated = Store(self.connection, origin="simulada")
        simulated_collector = Collector(simulated, self.get, interval=0)
        self.get.return_value = response(200, ibge_payload(POP, "2091", {CODES[0]: "1"}))
        with simulated.run(None, CONFIG):
            simulated_run = simulated.execution
            simulated_collector.municipal(POP, "2091", (CODES[0],))
        simulated_lot, = self.rows(simulated_run)

        with self.assertRaisesRegex(Pending, "Execução desconhecida"):
            with self.store.run(simulated_run, None):
                self.fail("retomada oficial reutilizou execução simulada")

        with self.store.run(None, CONFIG):
            official = self.store.historical(series_request(POP, "2091", (CODES[0],)).route)
            self.assertNotIn(simulated_lot["id"], {row["id"] for row in official})
        self.assertEqual(self.rows(simulated_run), [simulated_lot])

    def test_history_requires_accepted_official_execution(self):
        request = series_request(POP, "2092", (CODES[0],))
        self.get.return_value = response(200, ibge_payload(POP, "2092", {CODES[0]: "1"}))
        with self.assertRaises(Pending), self.store.run(None, CONFIG):
            pending_run = self.store.execution
            self.client.municipal(POP, "2092", (CODES[0],))
            raise Pending("outra requisição pendente")
        with self.store.run(None, CONFIG):
            accepted_run = self.store.execution
            self.client.municipal(POP, "2092", (CODES[0],))
        pending_lot, = self.rows(pending_run)
        accepted_lot, = self.rows(accepted_run)
        self.assertEqual(pending_lot["status"], "aceito")
        with self.store.run(None, CONFIG):
            history = self.store.historical(request.route)
        self.assertEqual([row["id"] for row in history], [accepted_lot["id"]])

    def test_split_persists_children_and_resumes_only_failed_singleton(self):
        failed = f"N6[{CODES[1]}]"
        def transport(url, params, **_):
            if "," in params["localidades"] or params["localidades"] == failed:
                raise requests.Timeout()
            return response(200, ibge_payload(POP, "2021", {CODES[0]: "0"}))
        self.get.side_effect = transport
        with self.assertRaises(Pending), self.store.run(None, CONFIG):
            run = self.store.execution
            self.client.municipal(POP, "2021", list(reversed(CODES)))
        parent, ok, pending = self.rows(run)
        self.assertEqual([parent["status"], ok["status"], pending["status"]],
                         ["dividido", "aceito", "pendente"])
        self.assertEqual([parent["tentativas"], ok["tentativas"], pending["tentativas"]], [5, 1, 5])
        self.assertEqual(ok["lote_pai_id"], parent["id"])
        self.assertEqual(pending["lote_pai_id"], parent["id"])
        self.get.reset_mock(side_effect=True)
        self.get.return_value = response(200, ibge_payload(POP, "2021", {CODES[1]: "1"}))
        with self.store.run(run, None):
            self.assertEqual(self.client.municipal(POP, "2021", CODES), dict(zip(CODES, ("0", "1"))))
        self.get.assert_called_once()
        self.assertEqual(self.get.call_args.kwargs["params"]["localidades"], failed)
        final_parent, unchanged, fixed = self.rows(run)
        self.assertEqual(ok, unchanged)
        self.assertEqual(final_parent["status"], "aceito")
        self.assertEqual(fixed["tentativas"], 6)

    def test_individual_omission_needs_evidence(self):
        self.get.side_effect = [
            response(200, ibge_payload(POP, "2021", {CODES[0]: "0"})),
            requests.ConnectionError(),
        ]
        with self.assertRaises(Pending), self.store.run(None, CONFIG):
            run = self.store.execution
            self.client.municipal(POP, "2021", CODES)
        parent, child = self.rows(run)
        self.assertEqual(parent["status"], "checando")
        self.assertEqual(child["status"], "pendente")
        self.get.side_effect = [
            response(200, ibge_payload(POP, "2021", {})),
        ]
        with self.store.run(run, None):
            self.assertEqual(self.client.municipal(POP, "2021", CODES), {CODES[0]: "0"})
        parent, child = self.rows(run)
        self.assertEqual(parent["status"], "aceito")
        self.assertEqual(child["erro"], "ausência territorial confirmada")

    def test_initial_and_incremental_reference_discovery(self):
        months = [month_key(shift_month(date(2024, 11, 1), i)) for i in range(24)]
        catalog = {
            POP.aggregate: ((POP,), ["2019", "2021", "2024", "2026"]),
            PIB.aggregate: ((PIB, VAB, IND), ["2019", "2021", "2022", "2023"]),
            IPCA.aggregate: ((IPCA,), months),
        }

        def transport(url, params, **_):
            if url.endswith(STATES):
                return response(200, [{"id": 25, "sigla": "PB",
                                       "regiao": {"id": 2, "nome": "Nordeste", "sigla": "NE"}}])
            if url.endswith(MUNICIPALITIES):
                return response(200, [{"id": code, "nome": code} for code in CODES])
            if "/bcdata.sgs." in url:
                return response(200, [{"data": params["dataInicial"], "valor": "5.20"}])
            aggregate, endpoint, *tail = url.split(AGGREGATES + "/")[1].split("/")
            series, periods = catalog[int(aggregate)]
            if endpoint == "metadados":
                return response(200, {
                    "id": aggregate, "nivelTerritorial": {"Administrativo": [series[0].level]},
                    "variaveis": [{"id": s.variable, "nome": s.name, "unidade": s.unit} for s in series],
                })
            if not tail:
                return response(200, [{"id": p} for p in periods])
            period, _, code = tail
            selected = next(s for s in series if str(s.variable) == code)
            codes = params["localidades"][3:-1].split(",")
            value = "..." if selected in {VAB, IND} and period in {"2022", "2023"} else "1"
            return response(200, ibge_payload(selected, period, dict.fromkeys(codes, value)))

        self.get.side_effect = transport
        config = {"modo": "inicial", "hoje": "2026-11-15", "ano_inicio": "2019",
                  "ano_fim": "2023", "lote": 100}
        with self.store.run(None, config) as saved:
            Pipeline(self.client, saved).run()
            initial = self.store.execution
        with self.store.run(None, {**config, "modo": "incremental"}) as saved:
            Pipeline(self.client, saved).run()
            incremental = self.store.execution
        initial_rows = self.rows(initial)
        incremental_rows = self.rows(incremental)
        self.assertEqual(sum("/variaveis/" in row["rota"] and "/7060/" in row["rota"]
                             for row in initial_rows), 24)
        self.assertTrue(any("/periodos/2024/" in row["rota"] for row in incremental_rows))
        self.assertFalse(any("/periodos/2019/" in row["rota"] for row in incremental_rows))
        with self.connection.begin():
            refs = self.store.query(
                "SELECT referencias FROM bronze.execucao WHERE id=:id", id=incremental,
            ).scalar_one()
        self.assertEqual(refs["mes_nacional"], "202610")
        self.assertEqual(refs["abertura_industrial"], "2021")
        self.assertIn("5938/517/2021", refs["lotes_municipais_reutilizados"])

    def test_cli_partial_resume_and_two_revisions_preserve_evidence(self):
        config = ["--modo", "revisao", "--serie", "9324", "--ano-inicio", "2021",
                  "--ano-fim", "2021", "--lote", "1"]
        root = f"{AGGREGATES}/{POP.aggregate}"
        phase = "partial"
        def transport(url, params, **_):
            if url.endswith(STATES):
                return response(200, [{"id": 25, "sigla": "PB",
                                       "regiao": {"id": 2, "nome": "Nordeste", "sigla": "NE"}}])
            if url.endswith(MUNICIPALITIES):
                return response(200, [{"id": code, "nome": code} for code in CODES])
            if url.endswith(f"{root}/metadados"):
                return response(200, {
                    "id": POP.aggregate, "nivelTerritorial": {"Administrativo": ["N6"]},
                    "variaveis": [{"id": POP.variable, "nome": POP.name, "unidade": POP.unit}],
                })
            if url.endswith(f"{root}/periodos"):
                return response(200, [{"id": "2021"}])
            if "/7060/metadados" in url:
                return response(200, {
                    "id": IPCA.aggregate, "nivelTerritorial": {"Administrativo": ["N1"]},
                    "variaveis": [{"id": IPCA.variable, "nome": IPCA.name, "unidade": IPCA.unit}],
                })
            if "/7060/periodos" in url:
                if url.endswith("/periodos"):
                    return response(200, [{"id": "202610"}])
                return response(200, ibge_payload(IPCA, "202610", {"1": "-0.2"}))
            code = params["localidades"][3:-1]
            if phase == "partial" and code == CODES[1]:
                return response(400, {"diagnostico": "parâmetro rejeitado no teste"})
            return response(200, ibge_payload(POP, "2021", {code: "9" if phase == "revision" else "0"}))

        def invoke(args):
            out, err = io.StringIO(), io.StringIO()
            with patch.dict(os.environ, {"DB_URL": TEST_URL}), patch(
                "src.ingestao.__main__.requests.Session", return_value=session,
            ), patch("src.ingestao.__main__.Collector", side_effect=lambda store, get, interval:
                       Collector(store, get, 0)), redirect_stdout(out), redirect_stderr(err):
                code = main(args)
            return code, UUID(out.getvalue().splitlines()[0].split()[0].split("=")[1]), err.getvalue()

        session = requests.Session()
        self.addCleanup(session.close)
        session.get = Mock(side_effect=transport)
        code, run, diagnostics = invoke(config)
        self.assertEqual(code, 1, diagnostics)
        before = self.rows(run)
        self.assertEqual([row["status"] for row in before], ["aceito"] * 5 + ["pendente"])
        phase = "resume"
        session.get.reset_mock()
        code, resumed, diagnostics = invoke(["--retomar", str(run)])
        self.assertEqual(code, 0, diagnostics)
        self.assertEqual(run, resumed)
        session.get.assert_called_once()
        after = self.rows(run)
        self.assertEqual(before[:5], after[:5])
        self.assertEqual(after[-1]["tentativas"], 2)

        phase = "revision"
        code, revised, diagnostics = invoke(config)
        self.assertEqual(code, 0, diagnostics)
        self.assertNotEqual(run, revised)
        self.assertNotEqual(after[-1]["corpo"], self.rows(revised)[-1]["corpo"])
        self.assertEqual(after, self.rows(run))
        code, national, diagnostics = invoke(["--modo", "revisao", "--serie", "ipca",
                                              "--mes-inicio", "2026-10", "--mes-fim", "2026-10"])
        self.assertEqual(code, 0, diagnostics)
        self.assertNotIn(national, {run, revised})
        self.assertEqual(self.rows(national)[-1]["parametros"]["classificacao"], "315[7169]")
        print(f"evidência PostgreSQL controlada: pendente/aceita={run}; revisão municipal={revised}; "
              f"revisão IPCA={national}; lote municipal anterior preservado={after[-1]['id']}; "
              f"chave={after[-1]['chave']}; tentativas={after[-1]['tentativas']}")
