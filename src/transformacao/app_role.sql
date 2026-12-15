-- Usuário de login do Streamlit: somente leitura da Gold.
-- Aplicar depois de gold_role.sql, com o papel de migração.
-- A senha não fica no repositório: defina-a com
--   ALTER ROLE radar_app PASSWORD '...';
-- e use a URL resultante em DB_READ_URL (.env ou segredos do Streamlit Cloud).
BEGIN;
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'radar_app') THEN
        CREATE ROLE radar_app LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;
    END IF;
END
$$;
GRANT radar_gold_leitor TO radar_app;

-- Estado da publicação ativa e da última tentativa, exibidos no painel.
-- Colunas restritas: o manifesto e o erro detalhado ficam fora do app.
GRANT SELECT (id, criada_em) ON gold.publicacao TO radar_gold_leitor;
GRANT SELECT (id, registrada_em, estado, execucao_id) ON gold.tentativa TO radar_gold_leitor;

ALTER ROLE radar_app SET default_transaction_read_only = on;
ALTER ROLE radar_app SET statement_timeout = '30s';
COMMIT;
