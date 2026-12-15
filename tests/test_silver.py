"""Cenários do contrato Silver com PostgreSQL e lotes Bronze controlados."""

import io
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.ingestao.sources import (
    AGGREGATES, IPCA, MUNICIPALITIES, PIB, POP, STATES, ibge, series_request, sgs_request,
)
from src.ingestao.store import Pending, Store, connect, json_text
from src.transformacao.__main__ import main
from src.transformacao.publish import Publisher

from test_bronze import CODES, ibge_payload


URL = os.environ.get("SILVER_TEST_DB_URL")
READER_URL = os.environ.get("SILVER_TEST_READER_URL")


class SilverCliTest(unittest.TestCase):
    def test_missing_config(self):
        err = io.StringIO()
        with patch.dict(os.environ, {"SILVER_DB_URL": ""}), redirect_stderr(err):
            self.assertEqual(main(["--execucao", str(uuid4())]), 1)
        self.assertIn("SILVER_DB_URL", err.getvalue())


@unittest.skipUnless(URL and READER_URL, "PostgreSQL Silver de teste não configurado")
class SilverIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.admin = self.enterContext(connect(URL))
        self.reader = self.enterContext(connect(READER_URL))
        self.store = Store(self.admin)
        self.publisher = Publisher(self.reader)

    def lot(self, request, body, *, parent=None, note=None, code=200):
        with self.admin.begin():
            row = self.store._plan(request, parent)
        if body is not None:
            raw = json_text(body)
            self.store.attempt(row, None, (code, raw, datetime.now(timezone.utc)), raw)
        self.store.accept(row, note)
        return row["id"]

    @contextmanager
    def execution(self, mode="revisao", origin="oficial"):
        self.store = Store(self.admin, origin=origin)
        with self.store.run(None, {"modo": mode}):
            yield self.store.execution

    def catalogs(self, names):
        self.lot(ibge(STATES), [{"id": 25, "sigla": "PB", "nome": "Paraíba",
                                 "regiao": {"id": 2, "sigla": "NE", "nome": "Nordeste"}}])
        self.lot(ibge(MUNICIPALITIES), [{"id": c, "nome": n} for c, n in names.items()])
        self.store.report(municipios=len(names))

    def metadata(self, series, periods):
        base = f"{AGGREGATES}/{series.aggregate}"
        self.lot(ibge(base + "/metadados"), {
            "id": series.aggregate, "nivelTerritorial": {"Administrativo": [series.level]},
            "variaveis": [{"id": series.variable, "nome": series.name, "unidade": series.unit}],
        })
        self.lot(ibge(base + "/periodos"), [{"id": p} for p in periods])

    def query(self, sql, **params):
        with self.reader.begin():
            return self.publisher.query(sql, **params).all()

    def sgs(self, raw):
        day = date(2025, 10, 1)
        return self.lot(sgs_request(432, day, day), [{"data": "01/10/2025", "valor": raw}])

    def run_cli(self, *ids):
        out = io.StringIO()
        err = io.StringIO()
        arguments = [item for run in ids for item in ("--execucao", str(run))]
        with patch.dict(os.environ, {"SILVER_DB_URL": READER_URL}), redirect_stdout(out), redirect_stderr(err):
            code = main(arguments)
        return code, out.getvalue(), err.getvalue()

    def test_permissions(self):
        for table in ("execucao", "lote"):
            self.query(f"SELECT * FROM bronze.{table}_oficial LIMIT 1")
            with self.assertRaises(DBAPIError) as exc:
                self.query(f"SELECT * FROM bronze.{table} LIMIT 1")
            self.assertEqual(exc.exception.orig.pgcode, "42501")

    def test_role_deployment_rejects_indirect_raw_access(self):
        deployment = (Path(__file__).resolve().parents[1] /
                      "src/transformacao/silver_role.sql").read_text()
        audit = deployment[deployment.rindex("DO $$"):deployment.rindex("COMMIT;")]
        paths = (
            ("GRANT SELECT (id) ON bronze.execucao TO PUBLIC",),
            ("CREATE ROLE silver_test_raw_reader",
             "GRANT SELECT ON bronze.lote TO silver_test_raw_reader",
             "GRANT silver_test_raw_reader TO radar_silver"),
        )
        for statements in paths:
            transaction = self.admin.begin()
            try:
                for statement in statements:
                    self.admin.execute(text(statement))
                with self.assertRaisesRegex(DBAPIError, "pode ler tabelas brutas"):
                    self.admin.execute(text(audit))
            finally:
                transaction.rollback()

    def test_fact_constraints(self):
        invalid = (
            ("INSERT INTO silver.observacao_macro VALUES "
             "('BCB','432','1900-01-01',1,'observado','1',-1)", "23503"),
            ("INSERT INTO silver.observacao_macro VALUES "
             "('BCB','432','1900-01-01',1,'ausente_origem','1',-1)", "23514"),
        )
        for statement, sqlstate in invalid:
            with self.assertRaises(DBAPIError) as error:
                self.query(statement)
            self.assertEqual(error.exception.orig.pgcode, sqlstate)

    def test_municipal_tree_and_macro_with_revision(self):
        with self.execution("inicial") as initial:
            self.catalogs(dict(zip(CODES, ("Campina Grande", "João Pessoa"))))
            for series, period in ((POP, "2024"), (PIB, "2024"), (IPCA, "202510")):
                self.metadata(series, [period])
            parent = self.lot(series_request(POP, "2024", CODES), None,
                              note="lote concluído pelos filhos")
            zero_id = self.lot(series_request(POP, "2024", [CODES[0]]),
                               ibge_payload(POP, "2024", {CODES[0]: "0"}), parent=parent)
            absent_id = self.lot(series_request(POP, "2024", [CODES[1]]),
                                 ibge_payload(POP, "2024", {}), parent=parent,
                                 note="ausência territorial confirmada")
            parent_pib = self.lot(series_request(PIB, "2024", CODES),
                                  ibge_payload(PIB, "2024", {CODES[0]: "1.2345"}))
            child_pib = self.lot(series_request(PIB, "2024", [CODES[1]]),
                                 ibge_payload(PIB, "2024", {CODES[1]: "..."}), parent=parent_pib)
            self.lot(series_request(IPCA, "202510"), ibge_payload(IPCA, "202510", {"1": "-0.20"}))
            self.sgs("15.00")
        with self.execution("incremental") as inherited:
            self.store.report(lotes_municipais_reutilizados={"6579/9324/2024": [parent]})
        with self.execution() as revision:
            self.catalogs({CODES[0]: "Campina Grande"})
            self.lot(series_request(POP, "2024", [CODES[0]]),
                     ibge_payload(POP, "2024", {CODES[0]: "-"}))
            self.sgs("14.00")
        code, output, err = self.run_cli(initial)
        self.assertEqual(code, 0, err)
        self.assertIn("Silver aceita", output)
        facts = self.query("""
            SELECT valor, status, valor_origem, lote_id FROM silver.observacao
            ORDER BY variavel_id DESC, codigo_ibge
            """)
        self.assertEqual(facts, [
            (Decimal(0), "observado", "0", zero_id),
            (None, "ausente_origem", None, absent_id),
            (Decimal("1234.5"), "observado", "1.2345", parent_pib),
            (None, "ausente_origem", "...", child_pib),
        ])
        code, _, err = self.run_cli(inherited)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.query("""
            SELECT manifesto->'lotes' @> CAST(:lots AS jsonb)
            FROM silver.carga WHERE :run=ANY(execucoes)
            """, run=inherited, lots=json_text([parent, zero_id, absent_id])), [(True,)])
        code, _, err = self.run_cli(revision, initial)
        self.assertEqual(code, 0, err)
        self.publisher.publish([initial])
        self.assertEqual(self.query("SELECT ativo FROM silver.municipio ORDER BY codigo_ibge"),
                         [(True,), (False,)])
        self.assertEqual(self.query("SELECT valor_origem FROM silver.observacao_macro ORDER BY fonte"),
                         [("14.00",), ("-0.20",)])
        self.assertEqual(self.query("""
            SELECT valor_origem FROM silver.observacao WHERE variavel_id=9324 ORDER BY codigo_ibge
            """), [("-",), (None,)])
        self.assertTrue(self.query("""
            SELECT 1 FROM silver.carga WHERE manifesto->'lotes' @> CAST(:lots AS jsonb)
            """, lots=json_text([zero_id, absent_id, child_pib])))

    def test_missing_catalog_and_invalid_ipca(self):
        with self.execution() as missing:
            self.lot(series_request(IPCA, "190010"), ibge_payload(IPCA, "190010", {"1": "1"}))
        self.assertEqual(self.run_cli(missing)[0], 1)
        with self.execution() as invalid:
            self.metadata(IPCA, ["202510"])
            data = ibge_payload(IPCA, "202510", {"1": "1"})
            data[0]["resultados"][0]["classificacoes"][0]["categoria"] = {"123": "Incorreta"}
            lot_id = self.lot(series_request(IPCA, "202510"), data)
        code, _, error = self.run_cli(invalid)
        self.assertEqual(code, 1)
        self.assertIn(f"lote {lot_id}", error)

    def test_rejects_ineligible_and_conflicting_evidence(self):
        for origin in ("simulada", "nao_classificada"):
            with self.execution(origin=origin) as run:
                pass
            code, _, error = self.run_cli(run)
            self.assertEqual(code, 1)
            self.assertIn(str(run), error)
        with self.assertRaises(Pending):
            with self.execution() as pending:
                raise Pending("teste")
        self.assertEqual(self.run_cli(pending)[0], 1)
        self.assertEqual(self.run_cli(uuid4())[0], 1)

        with self.execution() as conflict:
            first = self.sgs("14")
            self.lot(sgs_request(432, date(2025, 10, 1), date(2025, 10, 2)),
                     [{"data": "01/10/2025", "valor": "15"}])
        before = self.query("SELECT * FROM silver.observacao_macro ORDER BY fonte,serie,referencia")
        code, _, error = self.run_cli(conflict)
        self.assertEqual(code, 1)
        self.assertIn("conflitantes", error)
        self.assertEqual(self.query("SELECT * FROM silver.observacao_macro ORDER BY fonte,serie,referencia"),
                         before)
        self.assertTrue(self.query("SELECT 1 FROM bronze.lote_oficial WHERE id=:id", id=first))

    def test_concurrent_publications(self):
        with self.execution() as older:
            self.sgs("12")
        with self.execution() as newer:
            self.sgs("13")

        def load(run):
            with connect(READER_URL) as connection:
                return Publisher(connection).publish([run])

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(len(set(pool.map(load, (newer, older)))), 2)
        self.assertEqual(self.query("""
            SELECT valor FROM silver.observacao_macro WHERE fonte='BCB' AND serie='432'
            """), [(Decimal(13),)])

    def test_transaction_rollback(self):
        with self.execution() as revision:
            self.sgs("99")
        write_facts = Publisher.facts

        def write_then_fail(publisher, batch):
            write_facts(publisher, batch)
            publisher.query("INSERT INTO silver.calendario VALUES ('2000-01-01', 2001, 1)")

        before = self.query("SELECT valor FROM silver.observacao_macro WHERE serie='432'")
        with patch.object(Publisher, "facts", autospec=True, side_effect=write_then_fail):
            code, _, error = self.run_cli(revision)
        self.assertEqual(code, 1)
        self.assertIn("falha PostgreSQL", error)
        self.assertEqual(self.query("SELECT valor FROM silver.observacao_macro WHERE serie='432'"), before)
        self.assertEqual(self.query("""
            SELECT status FROM silver.carga WHERE :run=ANY(execucoes)
            """, run=revision), [("falha",)])
