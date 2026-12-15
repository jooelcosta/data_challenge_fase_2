BEGIN;
CREATE TABLE IF NOT EXISTS silver.evidencia (
    lote_id bigint PRIMARY KEY REFERENCES bronze.lote,
    execucao_bronze_id uuid NOT NULL REFERENCES bronze.execucao,
    rota text NOT NULL,
    parametros jsonb NOT NULL,
    lote_pai_id bigint REFERENCES bronze.lote,
    sha256 text,
    periodos jsonb,
    janela_inicio date,
    janela_fim date,
    precedencia timestamptz NOT NULL,
    sgs_observacoes integer CHECK (sgs_observacoes >= 0),
    CHECK ((janela_inicio IS NULL AND janela_fim IS NULL)
        OR (janela_inicio IS NOT NULL AND janela_fim IS NOT NULL AND janela_fim >= janela_inicio))
);

CREATE TABLE IF NOT EXISTS silver.cadastro_evidencia (
    lote_municipios_id bigint PRIMARY KEY REFERENCES silver.evidencia,
    lote_ufs_id bigint NOT NULL REFERENCES silver.evidencia
);
CREATE TABLE IF NOT EXISTS silver.dependencia_evidencia (
    execucao_bronze_id uuid,
    rota text,
    lote_id bigint NOT NULL REFERENCES silver.evidencia,
    PRIMARY KEY (execucao_bronze_id, rota)
);
COMMIT;
