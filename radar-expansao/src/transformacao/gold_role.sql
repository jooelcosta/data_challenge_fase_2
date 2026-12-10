BEGIN;
GRANT USAGE ON SCHEMA gold TO radar_silver;
GRANT SELECT, INSERT ON gold.publicacao, gold.tentativa, gold.ranking_expansao,
    gold.sinal_economico, gold.validacao_ranking TO radar_silver;
GRANT SELECT, INSERT, UPDATE ON gold.ativa TO radar_silver;
GRANT SELECT, INSERT, UPDATE, DELETE ON gold.painel_municipal_anual,
    gold.indicadores_municipio, gold.contexto_macro TO radar_silver;

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'radar_gold_leitor') THEN
        CREATE ROLE radar_gold_leitor NOLOGIN;
    END IF;
END
$$;
GRANT USAGE ON SCHEMA gold TO radar_gold_leitor;
GRANT SELECT ON gold.ativa, gold.painel_municipal_anual, gold.indicadores_municipio,
    gold.ranking_expansao, gold.contexto_macro, gold.sinal_economico,
    gold.validacao_ranking TO radar_gold_leitor;
COMMIT;
