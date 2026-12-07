import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

import requests
from sqlalchemy.exc import OperationalError

from src.ingestao.__main__ import main, project_date
from src.ingestao.collector import Collector, decode, retry_delay
from src.ingestao.pipeline import Pipeline, month_key, no_sgs_values, shift_month
from src.ingestao.sources import (
    IND, IPCA, PIB, POP, VAB, chunks, ibge_values, metadata, series_request,
    sgs_request, sgs_values,
)
from src.ingestao.store import Pending, connect

CODES = ("2504009", "2507507")


def ibge_payload(series, period, values):
    return [{
        "id": str(series.variable), "variavel": series.name, "unidade": series.unit,
        "resultados": [{
            "classificacoes": [{"id": "315", "categoria": {"7169": "Índice geral"}}]
            if series == IPCA else [],
            "series": [
                {"localidade": {"id": code, "nivel": {"id": series.level}},
                 "serie": {period: value}}
                for code, value in values.items()
            ],
        }],
    }]


def response(status, payload=None, *, body=None, headers=None):
    return SimpleNamespace(
        status_code=status, content=body if body is not None else json.dumps(payload).encode(),
        headers=headers or {},
    )


class ContractsTest(unittest.TestCase):
    def test_municipal_routes_and_sorted_identity(self):
        for series, variable in ((VAB, 498), (IND, 517)):
            query = series_request(series, "2021", reversed(CODES))
            self.assertEqual(query.route, f"/api/v3/agregados/5938/periodos/2021/variaveis/{variable}")
            self.assertEqual(query.params, {"localidades": f"N6[{','.join(CODES)}]"})
            self.assertEqual(query, series_request(series, "2021", CODES))
        self.assertEqual(list(map(len, chunks([f"25{i:05d}" for i in reversed(range(223))], 100))),
                         [100, 100, 23])

    def test_metadata_validates_identity_units_and_level(self):
        payload = {"id": 5938, "nivelTerritorial": {"Administrativo": ["N6"]},
                   "variaveis": [{"id": s.variable, "nome": s.name, "unidade": s.unit}
                                 for s in (PIB, VAB, IND)]}
        metadata(payload, (PIB, VAB, IND))
        payload["variaveis"][2]["nome"] = VAB.name
        with self.assertRaisesRegex(ValueError, "variável divergente"):
            metadata(payload, (PIB, VAB, IND))

    def test_absent_markers_and_territorial_omission(self):
        raw = ibge_payload(POP, "2021", dict(zip(CODES, ("0", "..."))))
        self.assertEqual(ibge_values(raw, POP, "2021", CODES), dict(zip(CODES, ("0", "..."))))
        raw = ibge_payload(POP, "2021", {CODES[0]: "-"})
        self.assertEqual(ibge_values(raw, POP, "2021", CODES), {CODES[0]: "-"})

    def test_vab_blank_unit_requires_setorial_absence(self):
        for series in (VAB, IND):
            absent = dict.fromkeys(CODES, "...")
            raw = ibge_payload(series, "2022", absent)
            raw[0]["unidade"] = ""
            self.assertEqual(ibge_values(raw, series, "2022", CODES), absent)
            raw[0]["resultados"][0]["series"][0]["serie"]["2022"] = "0"
            with self.assertRaisesRegex(ValueError, "unidade divergente"):
                ibge_values(raw, series, "2022", CODES)
            raw = ibge_payload(series, "2022", absent)
            raw[0]["unidade"] = "%"
            with self.assertRaisesRegex(ValueError, "unidade divergente"):
                ibge_values(raw, series, "2022", CODES)

    def test_conflicting_period_duplicates(self):
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            decode('{"2021":"0", "2021":"-"}', strict=True)
        self.assertEqual(decode('{"2021":"0", "2021":"0"}', strict=True), {"2021": "0"})

    def test_ipca_category_territory_month_and_negative(self):
        query = series_request(IPCA, "202510")
        self.assertEqual(query.params, {"localidades": "N1[1]", "classificacao": "315[7169]"})
        self.assertEqual(ibge_values(ibge_payload(IPCA, "202510", {"1": "-0.10"}), IPCA,
                                     "202510", ("1",)), {"1": "-0.10"})
        wrong_category = ibge_payload(IPCA, "202510", {"1": "0"})
        wrong_category[0]["resultados"][0]["classificacoes"][0]["categoria"] = {"2": "Grupo"}
        for invalid in (wrong_category, ibge_payload(IPCA, "202511", {"1": "0"}),
                        ibge_payload(IPCA, "202510", {"2": "0"}),
                        ibge_payload(POP, "202510", {"1": "0"})):
            with self.subTest(payload=invalid), self.assertRaises(ValueError):
                ibge_values(invalid, IPCA, "202510", ("1",))

    def test_sgs_dates_window_decimal_and_no_data_signature(self):
        start, end = date(2025, 10, 1), date(2025, 10, 31)
        for code in (432, 10813):
            query = sgs_request(code, start, end)
            self.assertIn(f".{code}/dados", query.url)
            self.assertEqual(query.params, {"formato": "json", "dataInicial": "01/10/2025",
                                            "dataFinal": "31/10/2025"})
        with self.assertRaises(ValueError):
            sgs_request(432, start, date(2035, 10, 2))
        self.assertEqual(sgs_values([{"data": "02/10/2025", "valor": "5.0200"}], start, end),
                         {date(2025, 10, 2): "5.0200"})
        for invalid in ("2025-10-02", "01/11/2025", "2/10/2025"):
            with self.assertRaises(ValueError):
                sgs_values([{"data": invalid, "valor": "5.0200"}], start, end)
        self.assertFalse(no_sgs_values(404, {"erro": "não encontrado"}))
        self.assertTrue(no_sgs_values(404, {"erro": {
            "statusCode": 404,
            "detail": "br.gov.bcb.pec.sgs.comum.excecoes.SGSNegocioException: Value(s) not found",
        }}))


class RetryTest(unittest.TestCase):
    def setUp(self):
        self.store = Mock()
        self.store.plan.return_value = {"status": "pendente"}
        self.get = Mock()
        self.sleep = Mock()
        self.client = Collector(self.store, self.get, interval=0, sleep=self.sleep,
                                jitter=lambda *_: 0)
        self.query = series_request(IPCA, "202510")

    def test_retry_after_backoff_and_cap(self):
        self.get.side_effect = [
            response(429, headers={"Retry-After": "8"}), response(503), requests.Timeout(),
            response(503), requests.Timeout(),
        ]
        with self.assertRaisesRegex(Pending, "timeout"):
            self.client.load(self.query, lambda x: x)
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], [8, 2, 4, 8])
        self.assertEqual(self.get.call_count, 5)
        self.assertEqual(self.store.attempt.call_count, 5)
        self.assertEqual(self.get.call_args.kwargs["timeout"], 30)
        self.assertEqual(retry_delay("Sun, 06 Dec 2026 15:00:05 GMT",
                                     datetime(2026, 12, 6, 15, tzinfo=timezone.utc)), 5)

    def test_rate_limit_between_calls(self):
        self.client.interval = 1
        self.client.clock = lambda: 10
        self.client._get(self.query)
        self.client._get(self.query)
        self.sleep.assert_called_once_with(1)

    def test_parameter_error_is_not_split_or_retried(self):
        self.get.return_value = response(400, {"erro": "parâmetro inválido"})
        self.store.plan.return_value = {"status": "pendente", "corpo": None}
        with self.assertRaisesRegex(Pending, "HTTP 400"):
            self.client.municipal(POP, "2021", CODES)
        self.assertEqual(self.get.call_count, 1)
        self.store.children.assert_not_called()


class PlanningTest(unittest.TestCase):
    def setUp(self):
        self.collector = Mock()
        self.store = self.collector.store
        self.pipeline = Pipeline(self.collector, {"modo": "inicial", "hoje": "2026-12-06",
                                                 "ano_inicio": "2023", "ano_fim": "2023", "lote": 100})

    def test_municipal_reference_fallback_and_missing_exact_population_base(self):
        self.pipeline.codes = list(CODES)
        def catalog(series):
            years = ["2020", "2021", "2025"] if series[0] == POP else ["2020", "2021", "2022", "2023"]
            self.pipeline.catalog[series[0].aggregate] = years
            return years
        self.pipeline.municipality_catalog = Mock()
        self.pipeline.catalog_for = Mock(side_effect=catalog)
        self.collector.municipal.side_effect = lambda series, year, codes: dict.fromkeys(
            codes, "..." if series in {VAB, IND} and year > "2021" else "9",
        )
        self.pipeline.municipal_references()
        reports = [call.kwargs for call in self.store.report.call_args_list]
        self.assertIn({"populacao": "2025", "populacao_base": "2020",
                       "populacao_base_ausente": None, "pib": "2023"}, reports)
        self.pipeline.observations.clear()
        self.store.report.reset_mock()
        original_catalog = self.pipeline.catalog_for.side_effect
        def without_base(series):
            periods = original_catalog(series)
            if series[0] == POP:
                periods = ["2021", "2025"]
                self.pipeline.catalog[POP.aggregate] = periods
            return periods
        self.pipeline.catalog_for.side_effect = without_base
        self.pipeline.municipal_references()
        reports = [call.kwargs for call in self.store.report.call_args_list]
        self.assertIn({"populacao": "2025", "populacao_base": None,
                       "populacao_base_ausente": "2020", "pib": "2023"}, reports)
        self.assertIn({"abertura_industrial": "2021"}, reports)
        self.assertIn({"ano_comum_pib_populacao": dict.fromkeys(CODES, "2021")}, reports)
        self.assertTrue(any(call.args[:2] == (IND, "2022")
                            for call in self.collector.municipal.call_args_list))

    def test_incremental_incomplete_and_latest_two(self):
        self.pipeline.config["modo"] = "incremental"
        self.pipeline.codes = list(CODES)
        self.pipeline.catalog = {5938: ["2019", "2020", "2021", "2022"]}
        historical = "execucao-anterior"
        rows = [{"id": 1, "execucao_id": historical, "parametros": {"localidades": f"N6[{','.join(CODES)}]"}}]
        self.store.historical.side_effect = lambda route: rows if "/2019/" in route else []
        self.collector.replay_municipal.return_value = dict.fromkeys(CODES, "1")
        self.collector.municipal.return_value = dict.fromkeys(CODES, "2")
        for year in self.pipeline.catalog[5938]:
            self.pipeline.municipal(PIB, year)
        self.assertEqual([call.args[1] for call in self.collector.municipal.call_args_list],
                         ["2020", "2021", "2022"])

    def test_closed_month_in_project_timezone(self):
        self.assertEqual(project_date(datetime(2026, 12, 1, 1, tzinfo=timezone.utc)),
                         date(2026, 11, 30))

    def test_complete_national_window_with_selic_before_compared_month(self):
        months = [month_key(shift_month(date(2024, 11, 1), i)) for i in range(24)]
        self.pipeline.catalog_for = Mock(return_value=months)
        self.pipeline.ipca = Mock(return_value="0")
        def sgs(code, start, end):
            if code == 432 and end == date(2026, 10, 31):
                return {}
            return {end: "9.00"}
        self.pipeline.sgs = Mock(side_effect=sgs)
        self.pipeline.national_references()
        self.assertEqual([call.args[0] for call in self.pipeline.ipca.call_args_list], months)
        report = self.store.report.call_args.kwargs
        self.assertEqual(report["mes_nacional"], "202610")
        self.assertEqual(report["lacunas_nacionais"][0]["mes"], "202611")
        self.assertEqual(report["cobertura_nacional"]["selic"]["202610"], "2026-09-30")
        self.pipeline.sgs.assert_any_call(10813, date(2026, 10, 1), date(2026, 10, 31))

    def test_confirmed_gap_falls_back_but_failure_leaves_candidate_pending(self):
        months = [month_key(shift_month(date(2024, 11, 1), i)) for i in range(25)]
        self.pipeline.catalog_for = Mock(return_value=months)
        self.pipeline.ipca = Mock(side_effect=lambda p: "..." if p == "202611" else "0")
        self.pipeline.sgs = Mock(side_effect=lambda code, start, end: {end: "9.00"})
        self.pipeline.national_references()
        self.assertEqual(self.store.report.call_args.kwargs["mes_nacional"], "202610")
        self.assertEqual(self.store.report.call_args.kwargs["lacunas_nacionais"][0]["ipca_ausente"],
                         ["202611"])
        self.pipeline.ipca.side_effect = Pending("timeout HTTP")
        self.store.report.reset_mock()
        with self.assertRaisesRegex(Pending, "timeout"):
            self.pipeline.national_references()
        self.store.report.assert_not_called()


class CliTest(unittest.TestCase):
    def invoke(self, env, error=None):
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, env, clear=True), patch("src.ingestao.__main__.load_dotenv"), \
             patch("src.ingestao.__main__.connect", side_effect=error) as connect, \
             patch("src.ingestao.__main__.requests.Session") as http, \
             redirect_stdout(out), redirect_stderr(err):
            code = main(["--modo", "incremental"])
        http.assert_not_called()
        return code, err.getvalue(), connect

    def test_missing_configuration_precedes_http(self):
        code, error, connect = self.invoke({})
        connect.assert_not_called()
        self.assertEqual(code, 2)
        self.assertIn("DB_URL", error)

    def test_connection_errors_do_not_disclose_credentials(self):
        url = "postgresql://usuario:segredo@localhost/db"
        code, error, _ = self.invoke({"DB_URL": url}, OperationalError(None, {}, Exception(url)))
        self.assertEqual(code, 1)
        self.assertNotIn("segredo", error)
        self.assertNotIn("usuario", error)

    def test_supabase_requires_tls_and_session_mode(self):
        bad_urls = (
            ("postgresql://role:secret@db.example.supabase.co:5432/postgres", "sslmode"),
            ("postgresql://role:secret@pooler.supabase.com:6543/postgres?sslmode=require",
             "Session Pooler"),
        )
        with patch("sqlalchemy.create_engine") as create:
            for url, error in bad_urls:
                with self.assertRaisesRegex(Pending, error):
                    connect(url)
                create.assert_not_called()
            connect("postgresql://role:secret@pooler.supabase.com:5432/postgres?sslmode=require")
            self.assertEqual(create.call_args.args[0].drivername, "postgresql+psycopg2")
            self.assertEqual(create.call_args.args[0].query["sslmode"], "require")
