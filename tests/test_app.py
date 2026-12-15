"""Testes do painel Streamlit.

As regras de exibição e a execução do app usam os CSVs homologados da Gold
(docs/validacao_gold_csv) como fixture. O teste de integração com o banco roda
somente com APP_TEST_DB_URL definido (usuário somente leitura).
"""
import csv
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "app"))

import dados  # noqa: E402

CSV = RAIZ / "docs" / "validacao_gold_csv"
APP = str(RAIZ / "src" / "app" / "app.py")


def _ler(nome: str) -> list[dict]:
    csv.field_size_limit(10**9)
    with open(CSV / nome, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def gold_dos_csv() -> dados.Gold:
    indicadores = _ler("gold_indicadores_municipio.csv")
    geo = {linha["codigo_ibge"]: linha for linha in indicadores}
    ranking = []
    for linha in _ler("gold_ranking_expansao.csv"):
        base = geo[linha["codigo_ibge"]]
        ranking.append({**linha, "municipio": base["municipio"], "uf": base["uf"], "regiao": base["regiao"]})
    publicacao = _ler("gold_publicacao.csv")[0]
    tentativas = sorted(_ler("gold_tentativa.csv"), key=lambda t: t["registrada_em"], reverse=True)
    return dados.montar({
        "publicacao": [{"execucao_id": publicacao["id"], "criada_em": publicacao["criada_em"]}],
        "tentativa": tentativas[:1],
        "ranking": ranking,
        "indicadores": indicadores,
        "macro": _ler("gold_contexto_macro.csv"),
        "sinal": _ler("gold_sinal_economico.csv"),
        "validacao": _ler("gold_validacao_ranking.csv"),
        "painel": _ler("gold_painel_municipal_anual.csv"),
    })


class RegrasDeExibicaoTest(unittest.TestCase):
    """PRD seções 5 e 7; SPEC 'Dashboard e critérios de aceite'."""

    @classmethod
    def setUpClass(cls):
        cls.gold = gold_dos_csv()

    def test_classificados_em_ordem_com_dez_no_top(self):
        cls = dados.classificados(self.gold.ranking)
        self.assertEqual(len(cls), 17)
        self.assertEqual(list(cls["posicao"].head(10)), list(range(1, 11)))
        self.assertEqual(cls.iloc[0]["municipio"], "Santa Rita")

    def test_contribuicoes_somam_o_score_e_seguem_ordem_fixa(self):
        top = dados.classificados(self.gold.ranking).head(10)
        longo = dados.contribuicoes_longas(top)
        self.assertEqual(len(longo), 50)
        self.assertEqual(list(longo["criterio"].head(5)), [c[1] for c in dados.CRITERIOS])
        somas = longo.groupby("posicao")["pontos"].sum()
        for _, linha in top.iterrows():
            self.assertAlmostEqual(somas[int(linha["posicao"])], linha["score"], places=6)

    def test_principais_motivos_ordenados_por_pontos(self):
        motivos = dados.principais_motivos({"participacao": "30", "populacao": "20", "semelhanca": "13.3"})
        self.assertEqual(motivos, [("Peso da indústria", 30.0), ("Tamanho do mercado", 20.0)])

    def test_sensibilidade_e_retroativo(self):
        sens = dados.resumo_sensibilidade(self.gold.validacao)
        self.assertEqual(sens["cenarios"], 32)
        self.assertGreaterEqual(sens["pior"], sens["meta"])
        retro = dados.resumo_retroativo(self.gold.validacao)
        self.assertEqual(retro["resultado"], "sucesso")
        self.assertEqual(set(retro["posicoes"]), {"2507507", "2504009"})
        tabela = dados.cenarios_tabela(self.gold.validacao)
        self.assertEqual(len(tabela), 32)
        self.assertEqual(tabela.iloc[0]["Peso da indústria"], "×1,2")

    def test_regiao_mapeada_e_sinal_reconhecido(self):
        self.assertEqual(set(self.gold.indicadores["regiao_nome"]), {"Nordeste"})
        self.assertIn(self.gold.sinal["sinal"], dados.SINAL_TOM)

    def test_formatacao_pt_br(self):
        self.assertEqual(dados.numero(1234567.891, 2), "1.234.567,89")
        self.assertEqual(dados.reais_compacto(567741000), "R$ 567,7 mi")
        self.assertEqual(dados.percentual(25.4987), "25,5%")
        self.assertEqual(dados.numero(float("nan")), "—")


class ExecucaoDoAppTest(unittest.TestCase):
    """O app renderiza sem exceções a partir da publicação ativa."""

    def setUp(self):
        import streamlit as st

        st.cache_data.clear()
        patcher = mock.patch.object(dados, "url_leitura", return_value="postgresql://teste")
        patcher.start()
        self.addCleanup(patcher.stop)

    def _rodar(self, gold):
        from streamlit.testing.v1 import AppTest

        patcher = mock.patch.object(dados, "ler_gold", return_value=gold)
        patcher.start()
        self.addCleanup(patcher.stop)
        app = AppTest.from_file(APP, default_timeout=60)
        app.run()
        return app

    def test_renderiza_top3_sinal_e_abas(self):
        app = self._rodar(gold_dos_csv())
        self.assertFalse(app.exception, [e.message for e in app.exception])
        markdown = " ".join(m.value for m in app.markdown)
        self.assertIn("1º Santa Rita", markdown)
        self.assertIn("Por quê:", markdown)
        self.assertTrue(any("favorável para expandir" in s.value for s in app.success))
        self.assertEqual([t.label for t in app.tabs][:5], [
            "Top 10 e robustez", "Indicadores municipais", "Cenário econômico", "Histórico",
            "Como o ranking é calculado"])
        self.assertGreaterEqual(len(app.dataframe), 4)

    def test_foco_na_paraiba_sem_filtros_e_com_logo(self):
        with mock.patch("streamlit.logo") as logo:
            app = self._rodar(gold_dos_csv())
        titulo = next(m.value for m in app.markdown if m.value.startswith("# Radar de Expansão"))
        self.assertIn("Paraíba", titulo)
        self.assertIn('alt="Bandeira da Paraíba"', titulo)
        self.assertFalse(app.multiselect, "a análise cobre só a Paraíba: sem filtros de UF e região")
        self.assertTrue(logo.called, "logo do Restaurante do Trabalhador ausente")
        self.assertTrue(logo.call_args.args[0].endswith("logo.svg"))
        self.assertTrue(all((Path(APP).parent / "assets" / nome).exists()
                            for nome in ("logo.svg", "logo_icone.svg", "logo_fundo_claro.svg", "bandeira_paraiba.svg")))

    def test_interacoes_de_ordenacao_e_historico(self):
        app = self._rodar(gold_dos_csv())
        app.selectbox[0].select("Crescimento da população").run()
        app.toggle[0].set_value(True).run()
        municipio = next(s for s in app.selectbox if s.label == "Município")
        municipio.select("Patos").run()
        indicador = next(s for s in app.selectbox if s.label == "Indicador")
        indicador.select("PIB per capita (R$)").run()
        self.assertFalse(app.exception, [e.message for e in app.exception])

    def test_sem_publicacao_mostra_aviso(self):
        app = self._rodar(None)
        self.assertFalse(app.exception)
        self.assertTrue(any("Ainda não há publicação" in w.value for w in app.warning))


@unittest.skipUnless(os.environ.get("APP_TEST_DB_URL"), "defina APP_TEST_DB_URL (usuário somente leitura)")
class LeituraDoBancoTest(unittest.TestCase):
    def test_le_publicacao_ativa_consistente(self):
        gold = dados.ler_gold(os.environ["APP_TEST_DB_URL"])
        self.assertIsNotNone(gold)
        ativa = str(gold.publicacao["execucao_id"])
        self.assertEqual(len(dados.classificados(gold.ranking).head(10)), 10)
        self.assertTrue(gold.sinal)
        self.assertEqual(len(gold.validacao), 33)
        self.assertEqual(str(gold.sinal["execucao_id"]), ativa)


if __name__ == "__main__":
    unittest.main()
