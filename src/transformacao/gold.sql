BEGIN;
CREATE SCHEMA IF NOT EXISTS gold;

CREATE TABLE IF NOT EXISTS gold.publicacao (
    id uuid PRIMARY KEY,
    carga_silver_id uuid NOT NULL REFERENCES silver.carga,
    hash_insumos char(64) NOT NULL,
    criada_em timestamptz NOT NULL DEFAULT now(),
    manifesto jsonb NOT NULL
);

CREATE TABLE IF NOT EXISTS gold.ativa (
    unica boolean PRIMARY KEY DEFAULT true CHECK (unica),
    execucao_id uuid NOT NULL REFERENCES gold.publicacao
);

CREATE TABLE IF NOT EXISTS gold.tentativa (
    id uuid PRIMARY KEY,
    execucoes_bronze uuid[] NOT NULL,
    carga_silver_id uuid REFERENCES silver.carga,
    execucao_id uuid REFERENCES gold.publicacao,
    registrada_em timestamptz NOT NULL DEFAULT now(),
    estado text NOT NULL CHECK (estado IN ('publicada','sem_novidade','falha')),
    erro text,
    CHECK ((estado = 'falha' AND erro IS NOT NULL AND carga_silver_id IS NULL AND execucao_id IS NULL)
        OR (estado <> 'falha' AND erro IS NULL AND carga_silver_id IS NOT NULL AND execucao_id IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS gold.painel_municipal_anual (
    codigo_ibge char(7) REFERENCES silver.municipio,
    ano smallint,
    municipio text NOT NULL,
    uf char(2) NOT NULL,
    populacao bigint,
    pib_brl numeric,
    vab_total_brl numeric,
    vab_industria_brl numeric,
    pib_per_capita_brl numeric,
    participacao numeric,
    medidas jsonb NOT NULL,
    atualizado_em timestamptz NOT NULL,
    PRIMARY KEY (codigo_ibge, ano)
);
CREATE INDEX IF NOT EXISTS gold_painel_ano_uf ON gold.painel_municipal_anual (ano, uf);

CREATE TABLE IF NOT EXISTS gold.indicadores_municipio (
    codigo_ibge char(7) PRIMARY KEY REFERENCES silver.municipio,
    municipio text NOT NULL,
    uf char(2) NOT NULL,
    regiao char(1) NOT NULL,
    populacao bigint,
    pib_brl numeric,
    pib_per_capita_brl numeric,
    crescimento numeric,
    medidas jsonb NOT NULL
);

CREATE TABLE IF NOT EXISTS gold.ranking_expansao (
    execucao_id uuid REFERENCES gold.publicacao,
    codigo_ibge char(7) REFERENCES silver.municipio,
    elegibilidade text NOT NULL,
    motivo text,
    populacao bigint,
    participacao numeric,
    vab_industria_brl numeric,
    vab_total_brl numeric,
    crescimento numeric,
    ano_populacao smallint,
    ano_base smallint,
    ano_industria smallint,
    nota_participacao numeric,
    nota_vab numeric,
    nota_populacao numeric,
    nota_crescimento numeric,
    nota_semelhanca numeric,
    contribuicoes jsonb,
    pesos jsonb,
    score numeric CHECK (score BETWEEN 0 AND 100),
    posicao integer CHECK (posicao > 0),
    medidas jsonb NOT NULL,
    impedimentos jsonb NOT NULL,
    PRIMARY KEY (execucao_id, codigo_ibge),
    UNIQUE (execucao_id, posicao),
    CHECK ((elegibilidade = 'classificado' AND motivo IS NULL AND posicao IS NOT NULL
        AND score IS NOT NULL AND pesos IS NOT NULL AND contribuicoes IS NOT NULL
        AND nota_participacao IS NOT NULL AND nota_vab IS NOT NULL AND nota_populacao IS NOT NULL
        AND nota_crescimento IS NOT NULL AND nota_semelhanca IS NOT NULL)
        OR (elegibilidade = 'excluido' AND motivo IS NOT NULL AND posicao IS NULL
        AND score IS NULL AND pesos IS NULL AND contribuicoes IS NULL
        AND nota_participacao IS NULL AND nota_vab IS NULL AND nota_populacao IS NULL
        AND nota_crescimento IS NULL AND nota_semelhanca IS NULL))
);

CREATE TABLE IF NOT EXISTS gold.contexto_macro (
    mes date PRIMARY KEY CHECK (extract(day FROM mes) = 1),
    selic numeric,
    cambio numeric,
    ipca numeric,
    ipca_12m numeric,
    cotacoes integer NOT NULL CHECK (cotacoes >= 0),
    primeira_cotacao date,
    ultima_cotacao date,
    selic_data date,
    series jsonb NOT NULL,
    selic_estado text NOT NULL,
    ipca_estado text NOT NULL,
    cambio_estado text NOT NULL,
    sessoes_esperadas text NOT NULL,
    lotes jsonb NOT NULL
);

CREATE TABLE IF NOT EXISTS gold.sinal_economico (
    execucao_id uuid PRIMARY KEY REFERENCES gold.publicacao,
    mes_atual date,
    mes_anterior date,
    selic_atual numeric,
    selic_anterior numeric,
    selic_variacao numeric,
    selic_tendencia text,
    cambio_atual numeric,
    cambio_anterior numeric,
    cambio_variacao numeric,
    cambio_tendencia text,
    ipca_atual numeric,
    ipca_anterior numeric,
    ipca_variacao numeric,
    ipca_tendencia text,
    comparacao jsonb,
    ultimos_meses jsonb NOT NULL,
    favoraveis integer CHECK (favoraveis BETWEEN 0 AND 3),
    sinal text NOT NULL,
    motivo text
);

CREATE TABLE IF NOT EXISTS gold.validacao_ranking (
    execucao_id uuid REFERENCES gold.publicacao,
    cenario text,
    pesos jsonb NOT NULL,
    intersecao integer CHECK (intersecao BETWEEN 0 AND 10),
    posicoes jsonb,
    resultado text NOT NULL CHECK (resultado IN ('sucesso','falha','inconclusivo')),
    motivo text,
    detalhes jsonb NOT NULL,
    PRIMARY KEY (execucao_id, cenario)
);
COMMIT;
