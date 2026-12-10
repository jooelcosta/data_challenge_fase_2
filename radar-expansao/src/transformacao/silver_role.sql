BEGIN;
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'radar_silver') THEN
        CREATE ROLE radar_silver LOGIN;
    END IF;
END
$$;
GRANT USAGE ON SCHEMA bronze, silver TO radar_silver;
GRANT SELECT ON bronze.execucao_oficial, bronze.lote_oficial TO radar_silver;
GRANT SELECT, INSERT, UPDATE ON silver.regiao, silver.uf, silver.municipio, silver.calendario,
    silver.indicador, silver.observacao, silver.observacao_macro, silver.carga TO radar_silver;
DO $$
BEGIN
    IF to_regclass('silver.evidencia') IS NOT NULL THEN
        GRANT SELECT, INSERT ON silver.evidencia, silver.cadastro_evidencia,
            silver.dependencia_evidencia TO radar_silver;
    END IF;
END
$$;
DO $$
BEGIN
    IF EXISTS (
        SELECT FROM pg_roles AS r
        WHERE pg_has_role('radar_silver', r.oid, 'MEMBER')
          AND (has_table_privilege(r.oid, 'bronze.execucao', 'SELECT')
            OR has_table_privilege(r.oid, 'bronze.lote', 'SELECT')
            OR has_any_column_privilege(r.oid, 'bronze.execucao', 'SELECT')
            OR has_any_column_privilege(r.oid, 'bronze.lote', 'SELECT'))
    ) THEN
        RAISE EXCEPTION 'radar_silver pode ler tabelas brutas da Bronze';
    END IF;
END
$$;
COMMIT;
