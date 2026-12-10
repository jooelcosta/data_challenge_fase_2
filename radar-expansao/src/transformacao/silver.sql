BEGIN;
CREATE SCHEMA IF NOT EXISTS silver;

CREATE TABLE IF NOT EXISTS silver.regiao (
    codigo_regiao char(1) PRIMARY KEY,
    nome text NOT NULL
);

CREATE TABLE IF NOT EXISTS silver.uf (
    codigo_uf char(2) PRIMARY KEY,
    sigla char(2) NOT NULL UNIQUE,
    nome text NOT NULL,
    codigo_regiao char(1) NOT NULL REFERENCES silver.regiao,
    lote_cadastro_id bigint NOT NULL REFERENCES bronze.lote
);

CREATE TABLE IF NOT EXISTS silver.municipio (
    codigo_ibge char(7) PRIMARY KEY,
    codigo_uf char(2) NOT NULL REFERENCES silver.uf,
    nome text NOT NULL,
    ativo boolean NOT NULL
);

CREATE TABLE IF NOT EXISTS silver.calendario (
    data date PRIMARY KEY,
    ano smallint NOT NULL CHECK (ano = extract(year FROM data)),
    mes smallint NOT NULL CHECK (mes = extract(month FROM data))
);

CREATE TABLE IF NOT EXISTS silver.indicador (
    agregado_id integer,
    variavel_id integer,
    nome text NOT NULL,
    unidade_origem text NOT NULL,
    unidade_padrao text NOT NULL,
    fator_conversao numeric NOT NULL CHECK (fator_conversao > 0),
    PRIMARY KEY (agregado_id, variavel_id)
);

CREATE TABLE IF NOT EXISTS silver.observacao (
    agregado_id integer,
    variavel_id integer,
    codigo_ibge char(7) REFERENCES silver.municipio,
    ano smallint,
    referencia date NOT NULL REFERENCES silver.calendario,
    valor numeric CHECK (valor >= 0),
    status text NOT NULL,
    valor_origem text,
    lote_id bigint NOT NULL REFERENCES bronze.lote,
    PRIMARY KEY (agregado_id, variavel_id, codigo_ibge, ano),
    FOREIGN KEY (agregado_id, variavel_id) REFERENCES silver.indicador,
    CHECK (referencia = make_date(ano, 1, 1)),
    CHECK ((status = 'observado' AND valor IS NOT NULL AND valor_origem IS NOT NULL)
        OR (status = 'ausente_origem' AND valor IS NULL))
);

CREATE TABLE IF NOT EXISTS silver.observacao_macro (
    fonte text,
    serie text,
    referencia date REFERENCES silver.calendario,
    valor numeric,
    status text NOT NULL,
    valor_origem text,
    lote_id bigint NOT NULL REFERENCES bronze.lote,
    PRIMARY KEY (fonte, serie, referencia),
    CHECK ((fonte = 'IBGE' AND serie = '7060/63' AND extract(day FROM referencia) = 1)
        OR (fonte = 'BCB' AND serie IN ('432', '10813'))),
    CHECK ((status = 'observado' AND valor IS NOT NULL AND valor_origem IS NOT NULL)
        OR (status = 'ausente_origem' AND valor IS NULL))
);

CREATE TABLE IF NOT EXISTS silver.carga (
    id uuid PRIMARY KEY,
    registrada_em timestamptz NOT NULL DEFAULT now(),
    execucoes uuid[] NOT NULL,
    versao text NOT NULL,
    manifesto jsonb,
    status text NOT NULL,
    lote_id bigint,
    erro text,
    CHECK ((status = 'aceita' AND manifesto IS NOT NULL AND erro IS NULL)
        OR (status = 'falha' AND manifesto IS NULL AND erro IS NOT NULL))
);
COMMIT;
