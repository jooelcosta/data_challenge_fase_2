"""Oráculos analíticos e integração local da publicação Gold."""

import io
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from decimal import Decimal
from fractions import Fraction
from random import Random
from unittest.mock import patch
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from src.ingestao.pipeline import month_end
from src.ingestao.sources import AGGREGATES, IND, PIB, POP, VAB, ibge, series_request, sgs_request
from src.ingestao.store import Pending, connect
from src.transformacao.__main__ import main
from src.transformacao.gold_publish import digest, publish_joint
from src.transformacao.macro import monthly, signal
from src.transformacao.municipal import indicators
from src.transformacao.ranking import WEIGHTS, evaluate, fit, order, retroactive, sensitivity, weight_map
from test_bronze import ibge_payload
import test_silver

ADMIN = os.environ.get("GOLD_TEST_DB_URL")
PUBLISHER = os.environ.get("GOLD_TEST_PUBLISHER_URL")
REPLAY = os.environ.get("GOLD_TEST_REPLAY_URL")
UNITS = ("2504009", "2507507")
CANDIDATES = tuple(f"25000{i:02d}" for i in range(1, 11))
TODAY = date(2026, 11, 15)


def municipal_fact(code, series, year, value, lot=1):
    return dict(codigo_ibge=code, agregado_id=series.aggregate, variavel_id=series.variable,
                ano=year, valor=None if value is None else Decimal(value), lote_id=lot,
                status="ausente_origem" if value is None else "observado")


def macro_fact(series, day, value, lot=1):
    return dict(serie=series, referencia=day, valor=None if value is None else Decimal(value),
                lote_id=lot, status="ausente_origem" if value is None else "observado")


def window(start, end, lot=1):
    return dict(janela_inicio=start, janela_fim=end, lote_id=lot)


class GoldMathTest(unittest.TestCase):
    def test_municipal_references_and_lack_of_data(self):
        code, zero, obsolete = "2500001", "2500002", "2500003"
        places = [dict(codigo_ibge=c, nome=c, codigo_regiao="2", ativo=c != obsolete)
                  for c in (code, zero, obsolete)]
        facts = [
            municipal_fact(code, POP, 2021, 32000), municipal_fact(code, POP, 2026, 40000),
            municipal_fact(code, PIB, 2021, 192000000), municipal_fact(code, PIB, 2023, 240000000),
            municipal_fact(code, VAB, 2021, 80), municipal_fact(code, IND, 2021, 20),
            municipal_fact(code, VAB, 2022, 80), municipal_fact(code, IND, 2022, None),
            municipal_fact(zero, POP, 2021, 0), municipal_fact(zero, POP, 2022, 30000),
            municipal_fact(zero, POP, 2026, 35000), municipal_fact(zero, PIB, 2021, 10),
            municipal_fact(zero, VAB, 2021, 80), municipal_fact(zero, IND, 2021, 0),
            municipal_fact(obsolete, VAB, 2021, 80), municipal_fact(obsolete, IND, 2021, 81),
            municipal_fact(obsolete, POP, 2026, 40000), municipal_fact(obsolete, PIB, 2026, 240000000),
        ]
        annual, current, profiles, refs = indicators(places, facts, [2021, 2026])
        historical = {(row["codigo_ibge"], row["ano"]): row for row in annual}
        self.assertEqual(len(current), 2)
        self.assertEqual(refs["industria"], 2021)
        self.assertEqual(current[0]["pib_brl"], 240000000)
        self.assertEqual(current[0]["medidas"]["pib_brl"]["ano"], 2023)
        self.assertEqual(current[0]["pib_per_capita_brl"], 6000)
        self.assertEqual(current[0]["medidas"]["pib_per_capita_brl"]["ano"], 2021)
        self.assertEqual(current[0]["crescimento"], 25)
        self.assertEqual(current[1]["medidas"]["crescimento"]["estado"], "denominador_nao_positivo")
        self.assertEqual(historical[zero, 2021]["populacao"], 0)
        self.assertEqual(historical[obsolete, 2026]["pib_per_capita_brl"], 6000)
        self.assertEqual(historical[zero, 2021]["participacao"], 0)
        self.assertEqual(historical[obsolete, 2021]["medidas"]["participacao"]["estado"], "fora_da_faixa")
        self.assertEqual(historical[code, 2022]["medidas"]["vab_industria_brl"]["estado"],
                         "ausente_origem")
        self.assertEqual(profiles[code]["participacao"]["valor"], 25)
        _, newer, _, _ = indicators(places, facts, [2027])
        self.assertEqual(newer[0]["medidas"]["populacao"]["estado"], "sem_cobertura")
        self.assertIsNone(newer[0]["crescimento"])

    def test_scaling_score_and_ties(self):
        notes, audit = fit(
            {"low": (0, 10, 30000, 0), "high": (100, 10, 50000, 100),
             "middle": (50, 10, 40000, 25)},
            {"unit1": (0, 10, 40000, 25), "unit2": (101, 10, 29000, 100)})
        self.assertEqual(audit["referencias"]["unit2"], (100, 50, 0, 100))
        self.assertEqual(notes["middle"], (50, 50, 50, 25, Fraction(175, 2)))
        weights = weight_map(WEIGHTS)
        _, scores = order(notes, weights)
        self.assertEqual(scores["middle"], Fraction(415, 8))
        ranked, _ = order({"c": (10, 0, 0, 0, 0), "b": (0, 15, 0, 0, 0),
                           "a": (10, 0, 0, 0, 0), "z": (0, Fraction(150001, 10000), 0, 0, 0)},
                          weights)
        self.assertEqual(ranked, ["z", "a", "c", "b"])

    def test_nonconstant_postgresql_decimals_use_exact_normalization(self):
        profiles = {
            "a": (Fraction(1, 3), Decimal("100.01"), Decimal("35000"), Fraction(1, 7)),
            "b": (Fraction(2, 3), Decimal("300.03"), Decimal("45000"), Fraction(3, 7)),
        }
        reference = (Fraction(1, 2), Decimal("200.02"), Decimal("40000"), Fraction(2, 7))
        notes, audit = fit(profiles, {"referencia": reference})
        self.assertEqual(audit["referencias"]["referencia"], (50, 50, 50, 50))
        self.assertEqual(notes["a"], (0, 0, 0, 0, 50))
        self.assertEqual(notes["b"], (100, 100, 100, 100, 50))

    def test_eligibility(self):
        def profile(population):
            return {key: {"valor": value, "estado": "observado"} for key, value in
                    dict(participacao=20, vab_industria_brl=10, vab_total_brl=50,
                         populacao=population, crescimento=25).items()}

        profiles = {code: profile(30000) for code in CANDIDATES}
        profiles.update({UNITS[0]: profile(29999), UNITS[1]: profile(40000),
                         "2507777": profile(29999)})
        rows, scenarios, _ = evaluate(profiles, UNITS)
        self.assertEqual([row["posicao"] for row in rows if "posicao" in row], list(range(1, 11)))
        self.assertEqual(rows[-1]["motivo"], "abaixo_do_piso")
        self.assertEqual(scenarios[-1]["resultado"], "inconclusivo")
        profiles[UNITS[1]]["crescimento"] = {"valor": None, "estado": "sem_cobertura"}
        with self.assertRaisesRegex(Pending, "Perfil de referência incompleto"):
            evaluate(profiles, UNITS)
        del profiles[CANDIDATES[0]]
        profiles[UNITS[1]] = profile(40000)
        with self.assertRaisesRegex(Pending, "9 candidatos"):
            evaluate(profiles, UNITS)

    def test_sensitivity_independent_expected_intersections(self):
        rng = Random(288)
        points = {f"{code:02d}": tuple(rng.randrange(101) for _ in WEIGHTS) for code in range(24)}
        expected = [10, 8, 8, 7, 9, 8, 8, 7, 8, 7, 6, 6, 8, 7, 8, 6,
                    9, 10, 10, 10, 9, 10, 9, 9, 9, 9, 9, 8, 9, 10, 9, 10]
        base, _ = order(points, weight_map(WEIGHTS))
        rows = sensitivity(points, base)
        self.assertEqual([row["intersecao"] for row in rows], expected)
        self.assertEqual(sum(row["pior"] and row["resultado"] == "falha" for row in rows), 3)
        self.assertTrue(all(sum(row["pesos"].values()) == 1 for row in rows))
        stable = {str(i): (i,) * 5 for i in range(20)}
        self.assertEqual([row["intersecao"] for row in sensitivity(stable, list(map(str, range(19, -1, -1))))],
                         [10] * 32)

    def test_retroactive_recalibrates_and_does_not_use_self(self):
        def profile(position):
            value = 12 - position
            return (value, value, 30000 + value, value)

        for positions, status in (((2, 4), "sucesso"), ((2, 5), "falha")):
            units = {str(p): profile(p) for p in positions}
            candidates = {str(p): profile(p) for p in range(1, 12) if p not in positions}
            row = retroactive(candidates, units, weight_map(WEIGHTS))
            self.assertEqual(row["posicoes"], {str(p): p for p in positions})
            self.assertEqual((row["limite"], row["resultado"]), (4, status))
            retro_notes, _ = fit(candidates | units, units)
            self.assertEqual(retro_notes[str(positions[0])][-1], 100 - 10 * (positions[1] - positions[0]))

    def test_macro_coverage_and_ipca_compound(self):
        months = [date(2025, m, 1) for m in range(1, 13)]
        december = months[-1]
        facts = [macro_fact("7060/63", month, rate) for month, rate in zip(months, [0] * 10 + [1, 2])]
        facts += [macro_fact("432", date(2024, 12, 30), "11.25"),
                  macro_fact("10813", date(2025, 12, 2), 5),
                  macro_fact("10813", date(2025, 12, 30), 6)]
        windows = [window(december, date(2025, 12, 15), 2),
                   window(date(2025, 12, 16), date(2025, 12, 31), 3)]
        rows = monthly(facts, windows, date(2026, 1, 1))
        self.assertEqual(rows[december]["ipca_12m"], Fraction(151, 50))
        self.assertEqual(rows[december]["cambio"], Fraction(11, 2))
        self.assertEqual(rows[december]["cotacoes"], 2)
        self.assertEqual(rows[december]["primeira_cotacao"], date(2025, 12, 2))
        self.assertEqual(rows[december]["ultima_cotacao"], date(2025, 12, 30))
        self.assertEqual(rows[december]["selic_data"], date(2024, 12, 30))
        self.assertNotIn(december, monthly(facts, windows, december))
        partial = monthly(facts[1:], windows[1:], date(2026, 1, 1))[december]
        self.assertIsNone(partial["cambio"])
        self.assertEqual(partial["cambio_estado"], "janela_parcial")
        self.assertIsNone(partial["ipca_12m"])
        month = date(2026, 1, 1)
        empty = monthly(facts, [window(month, month_end(month))], date(2026, 2, 1))
        self.assertEqual(empty[month]["cambio_estado"], "janela_integral_vazia")
        facts[0]["valor"] = Decimal("-1")
        self.assertEqual(monthly(facts, windows, date(2026, 1, 1))[december]["ipca_12m"],
                         Fraction(9949, 5000))

    def test_signal_fallback_neutral_and_labels(self):
        previous, current, incomplete = (date(y, m, 1) for y, m in ((2024, 1), (2025, 1), (2025, 2)))
        for values, label in (((9, 9, 10), "favorável para expandir"),
                              ((9, 10, 11), "cautela"), ((10, 11, 10), "esperar")):
            rows = {
                previous: dict(selic=10, cambio=10, ipca_12m=10),
                current: dict(zip(("selic", "cambio", "ipca_12m"), values)),
                incomplete: dict(selic=9, cambio=None, ipca_12m=9),
            }
            result = signal(rows)
            self.assertEqual(result["sinal"], label)
            self.assertEqual(result["mes_atual"], current)
            self.assertEqual(result["ultimos_meses"]["selic"], incomplete)
            self.assertIn("neutra", [item["tendencia"] for item in result["comparacao"].values()])
            del rows[previous]
            self.assertEqual(signal(rows)["sinal"], "dados insuficientes")

    def test_identity_canonicalizes_numeric_values(self):
        self.assertEqual(digest({"x": Decimal("1.00")}), digest({"x": Fraction(1)}))


@unittest.skipUnless(ADMIN and PUBLISHER and REPLAY, "PostgreSQL Gold local não configurado")
class GoldPostgresTest(unittest.TestCase):
    def query(self, sql, **params):
        with self.admin.begin():
            return self.admin.execute(text(sql), params).all()

    def fixture(self):
        # Reutiliza a construção de evidências Bronze da suíte Silver.
        fixture = test_silver.SilverIntegrationTest()
        fixture.admin = self.admin
        codes = UNITS + CANDIDATES
        with fixture.execution("inicial") as run:
            fixture.catalogs({code: code for code in codes})
            fixture.metadata(POP, ["2021", "2026"])
            base = f"{AGGREGATES}/{PIB.aggregate}"
            fixture.lot(ibge(base + "/metadados"), {
                "id": PIB.aggregate, "nivelTerritorial": {"Administrativo": ["N6"]},
                "variaveis": [{"id": series.variable, "nome": series.name, "unidade": series.unit}
                              for series in (PIB, VAB, IND)],
            })
            fixture.lot(ibge(base + "/periodos"), [{"id": "2021"}])
            for series, year, value in ((POP, "2021", "32000"), (POP, "2026", "40000"),
                                        (PIB, "2021", "192000"), (VAB, "2021", "100000"),
                                        (IND, "2021", "25000")):
                fixture.lot(series_request(series, year, codes),
                            ibge_payload(series, year, dict.fromkeys(codes, value)))
            start, finish = date(2026, 10, 1), date(2026, 10, 31)
            fixture.lot(sgs_request(10813, start, finish), [
                {"data": "02/10/2026", "valor": "5"}, {"data": "30/10/2026", "valor": "6"}])
            fixture.lot(sgs_request(10813, date(2026, 9, 1), date(2026, 9, 30)), {
                "erro": {"statusCode": 404, "detail":
                         "br.gov.bcb.pec.sgs.comum.excecoes.SGSNegocioException: Value(s) not found"}
            }, code=404)
        return fixture, run

    def execute(self, run):
        with connect(PUBLISHER) as db:
            return publish_joint(db, [run], today=TODAY)

    def test_joint_promotion_revision_replay_and_concurrency(self):
        self.admin = self.enterContext(connect(ADMIN))
        fixture, run = self.fixture()
        with connect(PUBLISHER) as db:
            for table in ("execucao", "lote"):
                with self.assertRaises(DBAPIError), db.begin():
                    db.execute(text(f"SELECT * FROM bronze.{table}"))
        args = ["--execucao", str(run)]
        with patch.dict(os.environ, {"SILVER_DB_URL": PUBLISHER}), redirect_stdout(io.StringIO()):
            self.assertEqual(main(args), 0)
        self.assertEqual(self.query("""
            SELECT sgs_observacoes FROM silver.evidencia
            WHERE rota LIKE '%.10813/dados' ORDER BY janela_inicio
            """), [(0,), (2,)])
        first, state = self.execute(run)
        self.assertEqual(state, "publicada")
        self.assertEqual(self.execute(run), (first, "sem_novidade"))
        with connect(PUBLISHER) as db:
            self.assertEqual(publish_joint(db, [run], today=date(2027, 1, 1)),
                             (first, "sem_novidade"))
        self.assertEqual(self.query("""
            SELECT codigo_ibge,posicao,score FROM gold.ranking_expansao
            WHERE execucao_id=:id AND posicao IS NOT NULL ORDER BY posicao
            """, id=first), [(code, i, Decimal("57.5")) for i, code in enumerate(CANDIDATES, 1)])
        self.assertEqual(self.query("SELECT cambio,cambio_estado FROM gold.contexto_macro ORDER BY mes"),
                         [(None, "janela_integral_vazia"), (Decimal("5.5"), "observado")])
        self.assertEqual(self.query("""
            SELECT count(*),min(intersecao) FROM gold.validacao_ranking
            WHERE execucao_id=:id AND intersecao IS NOT NULL
            """, id=first), [(32, 10)])

        with fixture.execution() as revision:
            revised_lot = fixture.lot(series_request(PIB, "2021", CANDIDATES[:1]),
                                      ibge_payload(PIB, "2021", {CANDIDATES[0]: "..."}))
        with patch("src.transformacao.gold_publish.promote", side_effect=Pending("falha controlada")):
            with self.assertRaisesRegex(Pending, "falha controlada"):
                self.execute(revision)
        self.assertEqual(self.query("SELECT execucao_id FROM gold.ativa"), [(first,)])
        self.assertEqual(self.query("SELECT count(*) FROM gold.publicacao"), [(1,)])
        self.assertEqual(self.query("SELECT count(*) FROM silver.evidencia WHERE lote_id=:lot",
                                    lot=revised_lot), [(0,)])
        self.assertEqual(self.query("SELECT count(*) FROM gold.tentativa WHERE estado='falha'"), [(1,)])

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(self.execute, [revision, revision]))
        second = results[0][0]
        self.assertNotEqual(second, first)
        self.assertEqual({row[0] for row in results}, {second})
        self.assertEqual({row[1] for row in results}, {"publicada", "sem_novidade"})
        self.assertEqual(self.execute(run), (second, "sem_novidade"))
        self.assertEqual(self.query("""
            SELECT pib_brl,medidas->'pib_brl'->>'estado' FROM gold.indicadores_municipio
            WHERE codigo_ibge=:code
            """, code=CANDIDATES[0]), [(None, "ausente_origem")])

        manifest, = self.query("SELECT manifesto FROM gold.publicacao WHERE id=:id", id=first)[0]
        self.assertIn(run, {UUID(row["execucao_bronze_id"])
                            for row in manifest["insumos"]["lotes"]})
        self.assertTrue(any(row["sha256"] for row in manifest["insumos"]["lotes"]))
        with connect(REPLAY) as replay:
            for table in ("execucao", "lote"):
                column = "id" if table == "execucao" else "execucao_id"
                rows, = self.query(f"""
                    SELECT jsonb_agg(to_jsonb(b) ORDER BY id)::text FROM bronze.{table} b
                    WHERE {column}=:run
                    """, run=run)[0]
                with replay.begin():
                    replay.execute(text(f"""
                        INSERT INTO bronze.{table} OVERRIDING SYSTEM VALUE
                        SELECT * FROM jsonb_populate_recordset(NULL::bronze.{table}, CAST(:rows AS jsonb))
                        """), {"rows": rows})
            replay_id, _ = publish_joint(replay, [run], today=TODAY)
            with replay.begin():
                reproduced = replay.execute(text("""
                    SELECT hash_insumos FROM gold.publicacao WHERE id=:id
                    """), {"id": replay_id}).scalar_one()
        self.assertEqual(self.query("SELECT hash_insumos FROM gold.publicacao WHERE id=:id", id=first),
                         [(reproduced,)])
        with fixture.execution() as macro_run:
            fixture.lot(sgs_request(432, date(2026, 10, 1), date(2026, 10, 31)),
                        [{"data": "01/10/2026", "valor": "11.25"}])
        output, error = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {"SILVER_DB_URL": PUBLISHER}), redirect_stdout(output), redirect_stderr(error):
            self.assertEqual(main(["--gold", "--execucao", str(macro_run)]), 0, error.getvalue())
        third, = self.query("SELECT execucao_id FROM gold.ativa")[0]
        self.assertNotEqual(third, second)
        for column in ("score", "posicao", "pesos", "nota_semelhanca", "contribuicoes"):
            self.assertEqual(self.query(f"""
                SELECT codigo_ibge,{column} FROM gold.ranking_expansao
                WHERE execucao_id=:id ORDER BY codigo_ibge
                """, id=second), self.query(f"""
                SELECT codigo_ibge,{column} FROM gold.ranking_expansao
                WHERE execucao_id=:id ORDER BY codigo_ibge
                """, id=third))
        with fixture.execution() as invalid:
            fixture.lot(series_request(POP, "2026", CANDIDATES[:1]),
                        ibge_payload(POP, "2026", {CANDIDATES[0]: "29999"}))
        with self.assertRaisesRegex(Pending, "9 candidatos"):
            self.execute(invalid)
        self.assertEqual(self.query("SELECT execucao_id FROM gold.ativa"), [(third,)])
        with self.admin.begin():
            self.admin.execute(text("SET LOCAL ROLE radar_gold_leitor"))
            self.assertEqual(self.admin.execute(text("SELECT execucao_id FROM gold.ativa")).scalar_one(),
                             third)
        for forbidden in ("gold.publicacao", "silver.observacao", "bronze.lote"):
            with self.assertRaises(DBAPIError), self.admin.begin():
                self.admin.execute(text("SET LOCAL ROLE radar_gold_leitor"))
                self.admin.execute(text(f"SELECT * FROM {forbidden}"))
        output, error = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {"SILVER_DB_URL": PUBLISHER}), redirect_stdout(output), redirect_stderr(error):
            self.assertEqual(main(["--gold", "--execucao", "00000000-0000-0000-0000-000000000000"]), 1)
        self.assertIn("Execução oficial aceita indisponível", error.getvalue())
        self.assertNotIn(PUBLISHER, error.getvalue())
