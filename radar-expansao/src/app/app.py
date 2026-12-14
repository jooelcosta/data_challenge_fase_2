"""Radar de Expansão — painel Streamlit (lê apenas a Gold)."""
from __future__ import annotations

import base64
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dados  # noqa: E402
from dados import CRITERIOS, MOTIVOS_EXCLUSAO, numero, percentual, reais, reais_compacto  # noqa: E402

FUSO = ZoneInfo("America/Sao_Paulo")

ASSETS = Path(__file__).resolve().parent / "assets"

# Identidade visual do Restaurante do Trabalhador: preto como base, verde e azul vivos, priorizando tons escuros.
# Ordem fixa por critério (peso da indústria, tamanho da indústria, mercado, crescimento, semelhança),
# alternando tons claros e escuros para que critérios vizinhos não se confundam (docs/identidade_visual.md).
PALETA = {
    "dark": {"series": ["#00A83E", "#2F5BFF", "#00D45A", "#0078E8", "#5E5E5E"], "surface": "#0B0B0B", "texto": "#F5F5F5", "destaque": "#3D7EFF"},
    "light": {"series": ["#007E33", "#2F5BFF", "#00A83E", "#0050B3", "#4A4A4A"], "surface": "#FFFFFF", "texto": "#141414", "destaque": "#2F5BFF"},
}

st.set_page_config(page_title="Radar de Expansão · Paraíba", page_icon=str(ASSETS / "logo_icone.svg"),
                   layout="wide")
st.logo(str(ASSETS / "logo.svg"), size=56, icon_image=str(ASSETS / "logo_icone.svg"), icon_size=40)


@st.cache_data(ttl=600, show_spinner="Carregando a publicação ativa da Gold…")
def carregar(url: str):
    return dados.ler_gold(url)


def tema() -> dict:
    try:
        tipo = st.context.theme.type or "dark"
    except Exception:
        tipo = "dark"
    return PALETA["light" if tipo == "light" else "dark"]


def hora_local(valor) -> str:
    if valor is None:
        return "—"
    instante = pd.Timestamp(valor)
    if instante.tzinfo is None:
        instante = instante.tz_localize("UTC")
    return instante.tz_convert(FUSO).strftime("%d/%m/%Y %H:%M")


def mes_ano(valor) -> str:
    if valor is None or pd.isna(valor):
        return "—"
    return pd.Timestamp(valor).strftime("%m/%Y")


# --------------------------------------------------------------------------- dados

url = dados.url_leitura()
if not url:
    st.error("Configuração ausente: defina `DB_READ_URL` no ambiente, no `.env` ou nos segredos do Streamlit.")
    st.stop()

try:
    gold = carregar(url)
except Exception as exc:  # conexão ou permissão
    st.error("Não foi possível ler a Gold. Verifique a conexão e as permissões do usuário de leitura.")
    st.caption(type(exc).__name__)
    st.stop()

if gold is None:
    st.warning("Ainda não há publicação válida na Gold.")
    st.stop()

cores = tema()
rotulos = [rotulo for _, rotulo, _, _ in CRITERIOS]

# --------------------------------------------------------------------------- barra lateral

with st.sidebar:
    st.header("Atualização")
    st.write(f"Publicação ativa: `{str(gold.publicacao['execucao_id'])[:8]}`")
    st.write(f"Publicada em {hora_local(gold.publicacao['criada_em'])}")
    if gold.tentativa:
        estado = gold.tentativa["estado"]
        icone = {"publicada": "✅", "sem_novidade": "⏸️", "falha": "⚠️"}.get(estado, "•")
        texto = {"publicada": "publicou dados", "sem_novidade": "sem dados novos",
                 "falha": "falhou — a publicação anterior segue válida"}.get(estado, estado)
        st.write(f"Última tentativa: {icone} {texto} ({hora_local(gold.tentativa['registrada_em'])})")
    st.caption("Fontes: IBGE (população, PIB, VAB e IPCA) e Banco Central (Selic e dólar).")


# A análise cobre só a Paraíba (PRD, seção 6): sem filtros de UF e região.
ranking = gold.ranking
classificados = dados.classificados(ranking)
indicadores = gold.indicadores
anos = classificados.iloc[0] if not classificados.empty else None

# --------------------------------------------------------------------------- cabeçalho e recomendação

bandeira = base64.b64encode((ASSETS / "bandeira_paraiba.svg").read_bytes()).decode()
st.markdown(
    "# Radar de Expansão · Paraíba "
    f'<img src="data:image/svg+xml;base64,{bandeira}" alt="Bandeira da Paraíba" '
    'style="height: 0.75em; vertical-align: middle; margin-left: 0.25em; border-radius: 4px; '
    'box-shadow: 0 0 0 1px #3A3A3A">',
    unsafe_allow_html=True)
st.caption(f"Restaurante do Trabalhador — onde abrir a próxima unidade entre os {len(ranking)} municípios "
           "da Paraíba, perto de polos industriais, e se é hora de expandir.")

sinal = gold.sinal
tom = dados.SINAL_TOM.get(sinal.get("sinal"), "insuficiente")
mensagem = (f"**Momento econômico: {sinal.get('sinal', 'dados insuficientes')}** — "
            f"{int(sinal['favoraveis']) if sinal.get('favoraveis') is not None else '—'} de 3 indicadores favoráveis "
            f"({mes_ano(sinal.get('mes_atual'))} contra {mes_ano(sinal.get('mes_anterior'))}).")
if sinal.get("motivo"):
    mensagem += f" {sinal['motivo']}"
{"favoravel": st.success, "cautela": st.warning, "esperar": st.error}.get(tom, st.info)(
    mensagem, icon={"favoravel": "🟢", "cautela": "🟡", "esperar": "🔴"}.get(tom, "ℹ️"))

if classificados.empty:
    st.info("Nenhum município classificado nesta publicação.")
else:
    st.subheader("Top 3 recomendados")
    colunas = st.columns(3)
    for coluna, (_, linha) in zip(colunas, classificados.head(3).iterrows()):
        with coluna.container(border=True):
            st.markdown(f"### {int(linha['posicao'])}º {linha['municipio']}")
            st.metric("Score de potencial", numero(linha["score"], 1) + " / 100")
            motivos = dados.principais_motivos(linha["contribuicoes"])
            st.markdown("**Por quê:** " + " e ".join(
                f"{rotulo.lower()} (+{numero(pontos, 1)} pts)" for rotulo, pontos in motivos))
            st.caption(
                f"Indústria = {percentual(linha['participacao'])} da economia · "
                f"VAB industrial {reais_compacto(linha['vab_industria_brl'])} · "
                f"{numero(linha['populacao'])} habitantes · "
                f"crescimento {percentual(linha['crescimento'])} em 5 anos")
    st.caption(
        f"Referências: população {int(anos['ano_populacao'])}, crescimento {int(anos['ano_base'])}–"
        f"{int(anos['ano_populacao'])}, indústria (VAB) {int(anos['ano_industria'])}. "
        "O ranking indica onde olhar; a visita ao distrito confirma refeitórios próprios e o movimento nos três turnos.")

# --------------------------------------------------------------------------- abas

aba_rank, aba_ind, aba_macro, aba_hist, aba_metodo = st.tabs(
    ["Top 10 e robustez", "Indicadores municipais", "Cenário econômico", "Histórico", "Como o ranking é calculado"])

with aba_rank:
    if classificados.empty:
        st.info("Nenhum município classificado nesta publicação.")
    else:
        top = classificados.head(10)
        st.subheader("Top 10 — composição do score")
        longo = dados.contribuicoes_longas(top)
        ordem_cidades = list(top["municipio"])
        barras = alt.Chart(longo).mark_bar(stroke=cores["surface"], strokeWidth=2).encode(
            y=alt.Y("municipio:N", sort=ordem_cidades, title=None),
            x=alt.X("sum(pontos):Q", title="Score (pontos de 0 a 100)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("criterio:N", title=None,
                            scale=alt.Scale(domain=rotulos, range=cores["series"]),
                            legend=alt.Legend(orient="top", direction="horizontal")),
            order=alt.Order("ordem:Q"),
            tooltip=[alt.Tooltip("municipio:N", title="Município"),
                     alt.Tooltip("criterio:N", title="Critério"),
                     alt.Tooltip("nota:Q", title="Nota (0–100)", format=".1f"),
                     alt.Tooltip("peso:Q", title="Peso (%)", format=".0f"),
                     alt.Tooltip("pontos:Q", title="Pontos no score", format=".1f")],
        )
        totais = top[["municipio", "score"]].assign(rotulo=top["score"].map(lambda v: numero(v, 1)))
        rotulos_score = alt.Chart(totais).mark_text(align="left", dx=4, fontWeight="bold", color=cores["texto"]).encode(
            y=alt.Y("municipio:N", sort=ordem_cidades), x="score:Q", text="rotulo:N")
        st.altair_chart((barras + rotulos_score).properties(height=380), width="stretch")

        st.subheader("Notas e valores brutos")
        mostrar_todos = st.toggle(f"Mostrar todos os {len(classificados)} classificados", value=False)
        ordenacoes = {
            "Score (posição)": ("posicao", True),
            "Peso da indústria (% do VAB)": ("participacao", False),
            "Tamanho da indústria (VAB industrial)": ("vab_industria_brl", False),
            "Tamanho do mercado (população)": ("populacao", False),
            "Crescimento da população": ("crescimento", False),
            "Semelhança com as unidades atuais": ("nota_semelhanca", False),
        }
        escolha = st.selectbox("Ordenar por", list(ordenacoes))
        coluna, crescente = ordenacoes[escolha]
        base = classificados if mostrar_todos else top
        if escolha != "Score (posição)":
            base = classificados.sort_values(coluna, ascending=crescente)
            st.caption(f"Ordenação entre os {len(classificados)} municípios pontuáveis (população ≥ 30 mil, "
                       "sem unidade atual).")
            if not mostrar_todos:
                base = base.head(10)
        tabela = pd.DataFrame({
            "Posição": base["posicao"].astype(int),
            "Município": base["municipio"],
            "Score": base["score"],
            "Peso da indústria": base["nota_participacao"],
            "Tamanho da indústria": base["nota_vab"],
            "Tamanho do mercado": base["nota_populacao"],
            "Crescimento": base["nota_crescimento"],
            "Semelhança": base["nota_semelhanca"],
            "Indústria (% do VAB)": base["participacao"],
            "VAB industrial (R$)": base["vab_industria_brl"],
            "População": base["populacao"],
            "Crescimento 5 anos (%)": base["crescimento"],
        })
        nota = st.column_config.NumberColumn(format="%.1f")
        st.dataframe(tabela, hide_index=True, width="stretch", column_config={
            "Score": st.column_config.ProgressColumn(format="%.1f", min_value=0, max_value=100),
            **{rotulo: nota for rotulo in rotulos},
            "Indústria (% do VAB)": st.column_config.NumberColumn(format="%.1f%%"),
            "VAB industrial (R$)": st.column_config.NumberColumn(format="localized"),
            "População": st.column_config.NumberColumn(format="localized"),
            "Crescimento 5 anos (%)": st.column_config.NumberColumn(format="%.1f%%"),
        })
        pesos = top.iloc[0]["pesos"]
        st.caption("Pesos: " + " · ".join(
            f"{rotulo} {numero(float(pesos[chave]) * 100)}%" for chave, rotulo, _, _ in CRITERIOS)
            + ". Notas de 0 a 100 comparando os municípios pontuáveis entre si.")

    st.subheader("Robustez do ranking")
    sens = dados.resumo_sensibilidade(gold.validacao)
    retro = dados.resumo_retroativo(gold.validacao)
    c1, c2, c3 = st.columns(3)
    if sens["pior"] is not None:
        c1.metric("Pesos ±20%: pior cenário", f"{sens['pior']} de 10 cidades mantidas",
                  help="32 combinações em que cada peso é multiplicado por 0,8 ou 1,2. Meta: ao menos 7.")
        c2.metric("Cenários dentro da meta (≥ 7)", f"{sens['sucessos']} de {sens['cenarios']}")
    if retro:
        posicoes = retro["posicoes"]
        nomes = gold.indicadores.set_index("codigo_ibge")["municipio"]
        texto = ", ".join(f"{nomes.get(cod, cod)} {pos}º" for cod, pos in sorted(posicoes.items(), key=lambda x: x[1]))
        c3.metric("Validação retroativa", {"sucesso": "✅ Aprovada", "falha": "❌ Reprovada"}.get(
            retro["resultado"], "Inconclusiva"),
                  help="As 2 cidades atuais, incluídas no ranking, devem ficar no terço superior.")
        st.caption(f"Retroativo: {texto} entre {retro['universo']} municípios (terço superior = até a "
                   f"{retro['limite']}ª posição).")
    with st.expander("Ver os 32 cenários de sensibilidade"):
        st.dataframe(dados.cenarios_tabela(gold.validacao), hide_index=True, width="stretch")

    with st.expander("Cobertura e municípios fora do ranking"):
        excluidos = ranking[ranking["elegibilidade"] == "excluido"]
        st.write(f"{len(ranking)} municípios avaliados · {len(classificados)} classificados · "
                 f"{len(excluidos)} fora do ranking.")
        resumo = excluidos.groupby("motivo").size().rename("Municípios").reset_index()
        resumo["Motivo"] = resumo["motivo"].map(lambda m: MOTIVOS_EXCLUSAO.get(m, m))
        st.dataframe(resumo[["Motivo", "Municípios"]], hide_index=True)
        atuais = excluidos[excluidos["motivo"] == "unidade_atual"]["municipio"].tolist()
        if atuais:
            st.caption("Unidades atuais (simuladas): " + ", ".join(atuais) + ".")
        st.dataframe(
            excluidos[["municipio", "populacao", "motivo"]].assign(
                motivo=excluidos["motivo"].map(lambda m: MOTIVOS_EXCLUSAO.get(m, m))).rename(
                columns={"municipio": "Município", "populacao": "População", "motivo": "Motivo"}),
            hide_index=True, width="stretch",
            column_config={"População": st.column_config.NumberColumn(format="localized")})

with aba_ind:
    st.subheader("Indicadores dos municípios")
    busca = st.text_input("Buscar município", "")
    ind = indicadores
    if busca:
        ind = ind[ind["municipio"].str.contains(busca, case=False, regex=False)]
    med = ind["medidas"]
    tabela = pd.DataFrame({
        "Município": ind["municipio"],
        "UF": ind["uf"],
        "População": ind["populacao"],
        "Ano pop.": med.map(lambda m: dados.ano_medida(m, "populacao")),
        "PIB (R$)": ind["pib_brl"],
        "Ano PIB": med.map(lambda m: dados.ano_medida(m, "pib_brl")),
        "PIB per capita (R$)": ind["pib_per_capita_brl"],
        "Ano PIB per capita": med.map(lambda m: dados.ano_medida(m, "pib_per_capita_brl")),
        "Crescimento 5 anos (%)": ind["crescimento"],
        "Base do crescimento": med.map(lambda m: dados.ano_medida(m, "crescimento", "ano_base")),
    })
    ano = st.column_config.NumberColumn(format="%d")
    st.dataframe(tabela, hide_index=True, width="stretch", height=520, column_config={
        "População": st.column_config.NumberColumn(format="localized"),
        "PIB (R$)": st.column_config.NumberColumn(format="localized"),
        "PIB per capita (R$)": st.column_config.NumberColumn(format="localized"),
        "Crescimento 5 anos (%)": st.column_config.NumberColumn(format="%.1f%%"),
        "Ano pop.": ano, "Ano PIB": ano, "Ano PIB per capita": ano, "Base do crescimento": ano,
    })
    st.caption("PIB em reais correntes. O PIB per capita é calculado pelo Radar com PIB e população estimada "
               "do mesmo ano, por isso o ano pode diferir do PIB mais recente. O PIB municipal sai com cerca "
               "de dois anos de atraso.")

with aba_macro:
    st.subheader("Cenário econômico nacional")
    comparacao = sinal.get("comparacao") or {}
    leituras = {
        "selic": ("Selic (meta, % a.a.)", "Crédito para abrir a unidade", "p.p."),
        "ipca": ("IPCA acumulado 12 meses (%)", "Custo dos alimentos e preço do prato", "p.p."),
        "cambio": ("Dólar compra médio (R$/US$)", "Equipamentos de cozinha importados", "R$"),
    }
    colunas = st.columns(3)
    for coluna, (chave, (titulo, leitura, unidade)) in zip(colunas, leituras.items()):
        item = comparacao.get(chave) or {}
        atual = sinal.get(f"{chave}_atual")
        variacao = sinal.get(f"{chave}_variacao")
        casas = 4 if chave == "cambio" else 2
        valor = numero(atual, casas) if chave != "cambio" else reais(atual, 4)
        delta = None if variacao is None or pd.isna(variacao) else (
            f"{numero(variacao, casas)} {unidade} em 12 meses")
        tendencia = item.get("tendencia") or sinal.get(f"{chave}_tendencia")
        coluna.metric(titulo, valor, delta, delta_color="inverse")
        coluna.caption(f"{leitura}: {'✅ favorável' if tendencia == 'favoravel' else '⚠️ desfavorável' if tendencia == 'desfavoravel' else '➖ neutro' if tendencia == 'neutro' else '—'}")
    st.caption(f"Comparação de {mes_ano(sinal.get('mes_atual'))} com {mes_ano(sinal.get('mes_anterior'))}. "
               "Queda é favorável. O sinal vale para o país todo e fica fora do score das cidades.")

    macro = gold.macro
    serie = alt.Chart(macro).encode(x=alt.X("yearmonth(mes):T", title=None, axis=alt.Axis(format="%m/%Y")))
    graf_selic = serie.mark_line(strokeWidth=2, color=cores["destaque"], interpolate="step-after").encode(
        y=alt.Y("selic:Q", title="% a.a.", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("yearmonth(mes):T", title="Mês", format="%m/%Y"),
                 alt.Tooltip("selic:Q", title="Selic (% a.a.)", format=".2f")])
    graf_cambio = serie.mark_line(strokeWidth=2, color=cores["destaque"], point=alt.OverlayMarkDef(size=40)).encode(
        y=alt.Y("cambio:Q", title="R$/US$", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("yearmonth(mes):T", title="Mês", format="%m/%Y"),
                 alt.Tooltip("cambio:Q", title="Dólar médio (R$/US$)", format=".4f"),
                 alt.Tooltip("cotacoes:Q", title="Cotações no mês")])
    graf_ipca = serie.mark_bar(color=cores["destaque"], cornerRadiusEnd=4).encode(
        y=alt.Y("ipca:Q", title="% no mês"),
        tooltip=[alt.Tooltip("yearmonth(mes):T", title="Mês", format="%m/%Y"),
                 alt.Tooltip("ipca:Q", title="IPCA no mês (%)", format=".2f"),
                 alt.Tooltip("ipca_12m:Q", title="IPCA 12 meses (%)", format=".2f")])
    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown("**Selic — meta no fim do mês**")
        st.altair_chart(graf_selic.properties(height=240), width="stretch")
    with g2:
        st.markdown("**IPCA — variação mensal**")
        st.altair_chart(graf_ipca.properties(height=240), width="stretch")
    with g3:
        st.markdown("**Dólar — média mensal**")
        st.altair_chart(graf_cambio.properties(height=240), width="stretch")
    with st.expander("Ver a tabela mensal"):
        st.dataframe(pd.DataFrame({
            "Mês": macro["mes"].dt.strftime("%m/%Y"),
            "Selic (% a.a.)": macro["selic"],
            "IPCA no mês (%)": macro["ipca"],
            "IPCA 12 meses (%)": macro["ipca_12m"],
            "Dólar médio (R$/US$)": macro["cambio"],
            "Cotações": macro["cotacoes"],
        }), hide_index=True, width="stretch", column_config={
            "Dólar médio (R$/US$)": st.column_config.NumberColumn(format="%.4f"),
            "IPCA 12 meses (%)": st.column_config.NumberColumn(format="%.2f"),
        })
    if (macro["sessoes_esperadas"] == "nao_validadas").any():
        st.caption("A média do dólar usa as cotações publicadas no mês, sem preencher dias faltantes; "
                   "a conferência contra o calendário oficial de pregões ainda está pendente.")

with aba_hist:
    st.subheader("Série histórica por município")
    painel = gold.painel
    municipios = sorted(painel["municipio"].unique())
    padrao = classificados.iloc[0]["municipio"] if not classificados.empty else municipios[0]
    h1, h2 = st.columns(2)
    escolhido = h1.selectbox("Município", municipios, index=municipios.index(padrao))
    medidas_hist = {
        "População": ("populacao", "pessoas"),
        "PIB (R$ correntes)": ("pib_brl", "R$"),
        "PIB per capita (R$)": ("pib_per_capita_brl", "R$"),
        "VAB industrial (R$ correntes)": ("vab_industria_brl", "R$"),
        "Peso da indústria (% do VAB)": ("participacao", "%"),
    }
    medida = h2.selectbox("Indicador", list(medidas_hist))
    coluna, unidade = medidas_hist[medida]
    serie_mun = painel[painel["municipio"] == escolhido].dropna(subset=[coluna]).sort_values("ano")
    if serie_mun.empty:
        st.info("Sem observações deste indicador para o município.")
    else:
        anos_disp = serie_mun["ano"].astype(int)
        inicio, fim = st.select_slider("Anos", options=list(anos_disp), value=(anos_disp.min(), anos_disp.max()))
        serie_mun = serie_mun[(serie_mun["ano"] >= inicio) & (serie_mun["ano"] <= fim)]
        grafico = alt.Chart(serie_mun).mark_line(
            strokeWidth=2, color=cores["destaque"], point=alt.OverlayMarkDef(size=60)).encode(
            x=alt.X("ano:O", title=None),
            y=alt.Y(f"{coluna}:Q", title=unidade, scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("ano:O", title="Ano"), alt.Tooltip(f"{coluna}:Q", title=medida, format=",.2f")])
        st.altair_chart(grafico.properties(height=320), width="stretch")
        st.caption("Valores nominais. Anos sem estimativa de população ou sem abertura industrial do IBGE "
                   "ficam fora da série.")

with aba_metodo:
    st.subheader("Como o ranking é calculado")
    st.markdown(
        """
1. **Universo:** os 223 municípios da Paraíba.
2. **Filtros:** população de pelo menos 30 mil habitantes, para sustentar café da manhã, almoço e jantar;
   ficam de fora as cidades onde a rede já opera (João Pessoa e Campina Grande, unidades simuladas).
3. **Notas de 0 a 100:** cada critério compara os municípios que passaram nos filtros. O maior valor
   recebe 100 e o menor recebe 0.
4. **Score final:** soma de cada nota multiplicada pelo seu peso.
""")
    st.dataframe(pd.DataFrame([
        ["Peso da indústria", "Participação da indústria no valor adicionado do município", "IBGE — PIB dos Municípios", "30%"],
        ["Tamanho da indústria", "Valor adicionado pela indústria (R$)", "IBGE — PIB dos Municípios", "20%"],
        ["Tamanho do mercado", "População residente estimada", "IBGE — Estimativas de população", "20%"],
        ["Crescimento", "Crescimento da população em 5 anos", "IBGE — Estimativas de população", "15%"],
        ["Semelhança", "Proximidade do perfil com as 2 cidades onde a rede já opera", "IBGE", "15%"],
    ], columns=["Critério", "O que mede", "Fonte", "Peso"]), hide_index=True, width="stretch")
    st.markdown(
        """
**Sinal de momento econômico (fora do score):** compara o último mês com dados nos três indicadores ao
mesmo mês do ano anterior. Queda da Selic, do IPCA acumulado em 12 meses e do dólar é favorável.
2 ou 3 favoráveis = *favorável para expandir*; 1 = *cautela*; nenhum = *esperar*.

**Robustez:** os pesos são alterados em ±20% em 32 combinações; a meta é manter ao menos 7 das 10 cidades.
Na validação retroativa, as duas cidades atuais entram no ranking e devem ficar no terço superior.

**Limitações e próximos passos**
- O dado industrial mais recente com abertura por setor é de 2021; o IBGE publicou 2022 e 2023 sem essa abertura.
- O PIB per capita aparece como informação e não entra no score.
- **Distrito Industrial Metropolitano:** é novo e ainda não aparece nos dados oficiais — é uma oportunidade
  a acompanhar.
- O ranking escolhe o município. Indústrias grandes podem ter refeitório próprio: a visita ao distrito
  confirma a demanda e o movimento nos três turnos.
- Cliente, ticket e unidades atuais são simulados (Data Challenge Xperiun, Fase 2).
""")
