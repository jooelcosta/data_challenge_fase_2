BEGIN;
CREATE SCHEMA IF NOT EXISTS bronze;

CREATE TABLE IF NOT EXISTS bronze.execucao (
    id uuid PRIMARY KEY,
    modo text NOT NULL CHECK (modo IN ('inicial', 'incremental', 'revisao')),
    status text NOT NULL CHECK (status IN ('executando', 'pendente', 'aceita')),
    iniciada_em timestamptz NOT NULL DEFAULT now(),
    finalizada_em timestamptz,
    configuracao jsonb NOT NULL,
    referencias jsonb NOT NULL DEFAULT '{}'
);

ALTER TABLE bronze.execucao ADD COLUMN IF NOT EXISTS origem text NOT NULL
    DEFAULT 'nao_classificada'
    CHECK (origem IN ('oficial', 'simulada', 'nao_classificada'));

CREATE TABLE IF NOT EXISTS bronze.lote (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    execucao_id uuid NOT NULL REFERENCES bronze.execucao (id),
    chave text NOT NULL,
    fonte text NOT NULL CHECK (fonte IN ('IBGE', 'BCB')),
    rota text NOT NULL,
    parametros jsonb NOT NULL,
    lote_pai_id bigint,
    status text NOT NULL DEFAULT 'pendente'
        CHECK (status IN ('pendente', 'aceito', 'dividido', 'checando')),
    tentativas integer NOT NULL DEFAULT 0 CHECK (tentativas >= 0),
    http_status integer CHECK (http_status BETWEEN 100 AND 599),
    resposta jsonb,
    corpo text,
    corpo_bytes bytea,
    coletado_em timestamptz,
    aceito_em timestamptz,
    erro text,
    UNIQUE (execucao_id, chave),
    UNIQUE (execucao_id, id),
    FOREIGN KEY (execucao_id, lote_pai_id) REFERENCES bronze.lote (execucao_id, id),
    CHECK (lote_pai_id <> id),
    CHECK ((status = 'aceito') = (aceito_em IS NOT NULL)),
    CHECK ((http_status IS NULL AND corpo IS NULL AND corpo_bytes IS NULL AND coletado_em IS NULL)
        OR (http_status IS NOT NULL AND (corpo IS NULL) <> (corpo_bytes IS NULL)
            AND coletado_em IS NOT NULL))
);

CREATE INDEX IF NOT EXISTS lote_pai_idx ON bronze.lote (execucao_id, lote_pai_id);
CREATE INDEX IF NOT EXISTS lote_historico_idx ON bronze.lote (fonte, rota)
    WHERE status = 'aceito' AND lote_pai_id IS NULL;
CREATE OR REPLACE VIEW bronze.execucao_oficial AS
SELECT * FROM bronze.execucao WHERE origem = 'oficial';

CREATE OR REPLACE VIEW bronze.lote_oficial AS
SELECT l.* FROM bronze.lote l
JOIN bronze.execucao_oficial e ON e.id = l.execucao_id;

COMMIT;
