"""Leitura da Gold e funções de apoio do painel Streamlit.

O painel lê apenas o schema gold, com o usuário somente leitura `radar_app`
(DB_READ_URL). Todas as consultas rodam em uma única transação REPEATABLE READ,
para que ranking, sinal, validação e tabelas correntes venham da mesma
publicação ativa.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

# (chave em pesos/contribuições, rótulo, coluna da nota, coluna do valor bruto)
CRITERIOS = [
    ("participacao", "Peso da indústria", "nota_participacao", "participacao"),
    ("vab_industria_brl", "Tamanho da indústria", "nota_vab", "vab_industria_brl"),
    ("populacao", "Tamanho do mercado", "nota_populacao", "populacao"),
    ("crescimento", "Crescimento", "nota_crescimento", "crescimento"),
    ("semelhanca", "Semelhança", "nota_semelhanca", None),
]
ROTULO_CRITERIO = {chave: rotulo for chave, rotulo, _, _ in CRITERIOS}

REGIOES = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}

MOTIVOS_EXCLUSAO = {
    "abaixo_do_piso": "População abaixo de 30 mil habitantes",
    "unidade_atual": "Município com unidade atual da rede",
}

SINAL_TOM = {
    "favorável para expandir": "favoravel",
    "cautela": "cautela",
    "esperar": "esperar",
}

NUMERICAS = [
    "populacao", "participacao", "vab_industria_brl", "vab_total_brl", "crescimento",
    "nota_participacao", "nota_vab", "nota_populacao", "nota_crescimento",
    "nota_semelhanca", "score", "pib_brl", "pib_per_capita_brl", "selic", "cambio",
    "ipca", "ipca_12m", "selic_atual", "selic_anterior", "selic_variacao",
    "cambio_atual", "cambio_anterior", "cambio_variacao", "ipca_atual",
    "ipca_anterior", "ipca_variacao", "intersecao", "posicao", "ano",
    "ano_populacao", "ano_base", "ano_industria", "favoraveis", "cotacoes",
]
JSONB = ["contribuicoes", "pesos", "medidas", "impedimentos", "posicoes", "detalhes",
         "comparacao", "ultimos_meses", "series"]


@dataclass
class Gold:
    """Saídas da publicação ativa, já normalizadas para exibição."""

    publicacao: dict
    tentativa: dict | None
    ranking: pd.DataFrame
    indicadores: pd.DataFrame
    macro: pd.DataFrame
    sinal: dict
    validacao: pd.DataFrame
    painel: pd.DataFrame


# --------------------------------------------------------------------------- conexão

def url_leitura() -> str | None:
    """DB_READ_URL do ambiente, do .env do projeto ou dos segredos do Streamlit."""
    url = os.environ.get("DB_READ_URL")
    if url:
        return url
    env = Path(__file__).resolve().parents[2] / ".env"
    if env.exists():
        from dotenv import dotenv_values

        url = dotenv_values(env).get("DB_READ_URL")
        if url:
            return url
    try:
        import streamlit as st

        return st.secrets.get("DB_READ_URL")
    except Exception:  # sem secrets.toml
        return None


CONSULTAS = {
    "publicacao": """
        SELECT a.execucao_id, p.criada_em
        FROM gold.ativa a JOIN gold.publicacao p ON p.id = a.execucao_id""",
    "tentativa": """
        SELECT estado, registrada_em, execucao_id
        FROM gold.tentativa ORDER BY registrada_em DESC, id LIMIT 1""",
    "ranking": """
        SELECT r.*, i.municipio, i.uf, i.regiao
        FROM gold.ranking_expansao r
        JOIN gold.indicadores_municipio i USING (codigo_ibge)
        WHERE r.execucao_id = :execucao
        ORDER BY r.posicao NULLS LAST, r.codigo_ibge""",
    "indicadores": "SELECT * FROM gold.indicadores_municipio ORDER BY municipio",
    "macro": """
        SELECT mes, selic, cambio, ipca, ipca_12m, cotacoes, primeira_cotacao,
               ultima_cotacao, selic_data, series, selic_estado, ipca_estado,
               cambio_estado, sessoes_esperadas
        FROM gold.contexto_macro ORDER BY mes""",
    "sinal": "SELECT * FROM gold.sinal_economico WHERE execucao_id = :execucao",
    "validacao": """
        SELECT cenario, pesos, intersecao, posicoes, resultado, motivo, detalhes
        FROM gold.validacao_ranking WHERE execucao_id = :execucao ORDER BY cenario""",
    "painel": """
        SELECT codigo_ibge, ano, municipio, uf, populacao, pib_brl, vab_total_brl,
               vab_industria_brl, pib_per_capita_brl, participacao
        FROM gold.painel_municipal_anual ORDER BY codigo_ibge, ano""",
}


def ler_gold(url: str) -> Gold | None:
    """Lê a publicação ativa. Devolve None se ainda não houver publicação."""
    from sqlalchemy import create_engine, make_url, text

    # SQLAlchemy 2.1 usa psycopg (v3) por padrão em postgresql://; o projeto usa psycopg2.
    destino = make_url(url)
    if destino.drivername in ("postgresql", "postgres"):
        destino = destino.set(drivername="postgresql+psycopg2")
    engine = create_engine(destino, pool_pre_ping=True)
    try:
        with engine.connect().execution_options(
            isolation_level="REPEATABLE READ", postgresql_readonly=True
        ) as conn:
            pub = conn.execute(text(CONSULTAS["publicacao"])).mappings().first()
            if pub is None:
                return None
            params = {"execucao": pub["execucao_id"]}
            brutos = {"publicacao": [dict(pub)]}
            for nome, sql in CONSULTAS.items():
                if nome == "publicacao":
                    continue
                linhas = conn.execute(text(sql), params).mappings().all()
                brutos[nome] = [dict(linha) for linha in linhas]
    finally:
        engine.dispose()
    return montar(brutos)


# --------------------------------------------------------------------------- normalização

def _jsonb(valor):
    if isinstance(valor, str):
        valor = valor.strip()
        return json.loads(valor) if valor else None
    return valor


def _frame(linhas: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(linhas)
    for coluna in df.columns:
        if coluna in JSONB:
            df[coluna] = df[coluna].map(_jsonb)
        elif coluna in NUMERICAS:
            df[coluna] = pd.to_numeric(df[coluna].map(lambda v: None if v in ("", None) else v),
                                       errors="coerce").astype(float)
    for coluna in ("codigo_ibge", "uf", "regiao", "motivo", "elegibilidade"):
        if coluna in df.columns:
            df[coluna] = df[coluna].map(lambda v: v.strip() if isinstance(v, str) else v)
    return df


def montar(brutos: dict[str, list[dict]]) -> Gold:
    """Converte linhas cruas (do banco ou de CSV) nas estruturas do painel."""
    ranking = _frame(brutos["ranking"])
    ranking["regiao_nome"] = ranking["regiao"].map(lambda c: REGIOES.get(str(c), str(c)))
    indicadores = _frame(brutos["indicadores"])
    indicadores["regiao_nome"] = indicadores["regiao"].map(lambda c: REGIOES.get(str(c), str(c)))
    macro = _frame(brutos["macro"])
    macro["mes"] = pd.to_datetime(macro["mes"])
    sinal = _frame(brutos["sinal"]).iloc[0].to_dict() if brutos["sinal"] else {}
    tentativas = brutos.get("tentativa") or []
    return Gold(
        publicacao=brutos["publicacao"][0],
        tentativa=tentativas[0] if tentativas else None,
        ranking=ranking,
        indicadores=indicadores,
        macro=macro,
        sinal=sinal,
        validacao=_frame(brutos["validacao"]),
        painel=_frame(brutos["painel"]),
    )


# --------------------------------------------------------------------------- regras de exibição

def classificados(ranking: pd.DataFrame) -> pd.DataFrame:
    df = ranking[ranking["elegibilidade"] == "classificado"]
    return df.sort_values("posicao").reset_index(drop=True)


def principais_motivos(contribuicoes: dict, n: int = 2) -> list[tuple[str, float]]:
    """Os n critérios que mais somaram pontos ao score, com os pontos de cada um."""
    itens = [(ROTULO_CRITERIO.get(k, k), float(v)) for k, v in (contribuicoes or {}).items()]
    itens.sort(key=lambda item: (-item[1], item[0]))
    return itens[:n]


def contribuicoes_longas(top: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por município e critério, na ordem fixa dos critérios."""
    linhas = []
    for _, linha in top.iterrows():
        for ordem, (chave, rotulo, coluna_nota, _) in enumerate(CRITERIOS):
            linhas.append({
                "posicao": int(linha["posicao"]),
                "municipio": linha["municipio"],
                "criterio": rotulo,
                "ordem": ordem,
                "pontos": float(linha["contribuicoes"][chave]),
                "nota": float(linha[coluna_nota]),
                "peso": float(linha["pesos"][chave]) * 100,
            })
    return pd.DataFrame(linhas)


def resumo_sensibilidade(validacao: pd.DataFrame) -> dict:
    sens = validacao[validacao["cenario"].str.startswith("sens_")]
    if sens.empty:
        return {"cenarios": 0, "sucessos": 0, "pior": None, "meta": 7}
    return {
        "cenarios": len(sens),
        "sucessos": int((sens["resultado"] == "sucesso").sum()),
        "pior": int(sens["intersecao"].min()),
        "meta": 7,
    }


def resumo_retroativo(validacao: pd.DataFrame) -> dict | None:
    retro = validacao[validacao["cenario"] == "retroativo"]
    if retro.empty:
        return None
    linha = retro.iloc[0]
    detalhes = linha["detalhes"] or {}
    return {
        "resultado": linha["resultado"],
        "motivo": linha["motivo"],
        "posicoes": linha["posicoes"] or {},
        "limite": detalhes.get("limite"),
        "universo": detalhes.get("universo"),
    }


def cenarios_tabela(validacao: pd.DataFrame) -> pd.DataFrame:
    """Cenários de sensibilidade com os multiplicadores de cada peso."""
    sens = validacao[validacao["cenario"].str.startswith("sens_")].copy()
    rotulos = [rotulo for _, rotulo, _, _ in CRITERIOS]

    def fatores(cenario: str) -> list[str]:
        partes = cenario.removeprefix("sens_").split("_")
        return [f"×{int(p) / 10:.1f}".replace(".", ",") for p in partes]

    for i, rotulo in enumerate(rotulos):
        sens[rotulo] = sens["cenario"].map(lambda c, i=i: fatores(c)[i])
    sens["Cidades mantidas no Top 10"] = sens["intersecao"].astype(int)
    sens["Resultado"] = sens["resultado"]
    return sens[rotulos + ["Cidades mantidas no Top 10", "Resultado"]].reset_index(drop=True)


def ano_medida(medidas: dict | None, chave: str, campo: str = "ano"):
    valor = ((medidas or {}).get(chave) or {}).get(campo)
    return int(valor) if valor not in (None, "") else None


# --------------------------------------------------------------------------- formatação pt-BR

def numero(valor, casas: int = 0) -> str:
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return "—"
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def reais(valor, casas: int = 0) -> str:
    texto = numero(valor, casas)
    return texto if texto == "—" else f"R$ {texto}"


def reais_compacto(valor) -> str:
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return "—"
    for limite, sufixo in ((1e9, "bi"), (1e6, "mi"), (1e3, "mil")):
        if abs(valor) >= limite:
            return f"R$ {numero(valor / limite, 1)} {sufixo}"
    return reais(valor)


def percentual(valor, casas: int = 1) -> str:
    texto = numero(valor, casas)
    return texto if texto == "—" else f"{texto}%"
