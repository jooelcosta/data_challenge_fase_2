# Radar de Expansão

## Painel Streamlit

O painel lê apenas a Gold, com o usuário somente leitura `radar_app`. Ele abre
com o sinal econômico e o Top 3 com os critérios que mais pesaram, e traz em
abas o Top 10 com notas e robustez, os indicadores municipais, o cenário
econômico mensal, o histórico por município e a explicação do ranking.

Crie o usuário uma vez, com o papel de migração, depois de `gold_role.sql`, e
defina a senha fora do repositório:

```sh
psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f src/transformacao/app_role.sql
# ALTER ROLE radar_app PASSWORD '...';
```

No Supabase, o usuário do pooler é `radar_app.<ref-do-projeto>`. Coloque a URL
em `DB_READ_URL` no `.env` (local) ou nos segredos do Streamlit Cloud e rode, na
pasta `radar-expansao/`:

```sh
python -m pip install -r requirements.txt
python -m streamlit run src/app/app.py
```

No Windows, ative o ambiente com `.venv\Scripts\activate`. Testes do painel
(o de banco só roda com `APP_TEST_DB_URL` apontando para o usuário de leitura):

```sh
python -m unittest tests.test_app -v
```

Use a pasta `n8n/` para guardar o workflow exportado em JSON.

## Ingestão Bronze

Na pasta `radar-expansao/`, com Python 3.12, instale as dependências. O
`psycopg2` precisa do compilador e dos arquivos de desenvolvimento da
`libpq`, com `pg_config` no `PATH`. Em macOS, configure o caminho do OpenSSL
em `LDFLAGS` caso ele esteja fora das buscas padrão do compilador.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Para PostgreSQL local, preencha `DB_URL` em `.env` com uma URI PostgreSQL.
Exemplo com dados fictícios: `postgresql://radar:SENHA_FICTICIA@localhost:5432/radar`.
A CLI também lê `DB_URL` do ambiente, com precedência sobre `.env`.

Para o Supabase existente, use **Connect** no painel desse projeto. Escolha
**Direct connection** se o host alcançar o endpoint direto ou **Session Pooler**
na porta 5432 para um host apenas IPv4. Use TLS com `sslmode=require` ou
`sslmode=verify-full` e o certificado CA configurado. A sessão é mantida
durante a execução para o bloqueio entre commits. O **Transaction Pooler**
é incompatível com esse bloqueio. Injete `DB_URL` como segredo no host.
Consulte a
[documentação de conexão do Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres).

Aplique o mesmo DDL em PostgreSQL local e Supabase com o papel autorizado.
Com `DB_URL` no ambiente ou em `.env`, use:

```sh
python -m src.ingestao --criar-schema
python -m src.ingestao --modo inicial --ano-inicio 2018 --ano-fim 2026
python -m src.ingestao --modo incremental
python -m src.ingestao --retomar ID_DA_EXECUCAO
```

As revisões geram um novo ID. Exemplos:

```sh
python -m src.ingestao --modo revisao --serie municipal --ano-inicio 2021 --ano-fim 2021
python -m src.ingestao --modo revisao --serie 517 --ano-inicio 2021 --ano-fim 2021
python -m src.ingestao --modo revisao --serie ipca --mes-inicio 2025-10 --mes-fim 2026-10
python -m src.ingestao --modo revisao --serie 432 --data-inicio 2025-10-01 --data-fim 2025-10-31
python -m src.ingestao --modo revisao --serie 10813 --data-inicio 2026-10-01 --data-fim 2026-10-31
```

`--lote` e `--intervalo` configuram o tamanho dos lotes municipais (até 100) e o
intervalo mínimo entre chamadas (em segundos). O padrão é 100 e 1 segundo. A
retomada conserva os parâmetros e a data de referência da execução original.
Consulte `bronze.execucao` para referências e pendências e `bronze.lote` para
corpo, proveniência e diagnóstico das respostas.

```sh
python -m unittest discover -s tests -v
# Use um banco de teste isolado, com o DDL aplicado.
BRONZE_TEST_DB_URL="$DB_URL" python -m unittest discover -s tests -v
```


Para verificar TLS, gravação, leitura e bloqueio após commit no modo de conexão
do host, use um banco Supabase de teste autorizado e aplique o DDL antes de
executar o teste controlado.

```sh
python -m src.ingestao --criar-schema
BRONZE_TEST_DB_URL="$DB_URL" BRONZE_REQUIRE_TLS=1 PYTHONPATH=tests:. \
  python -m unittest test_bronze_postgres.PostgresTest.test_lock_survives_commit_with_controlled_read_write -v
```

A consulta oficial da Bronze usa `bronze.execucao_oficial` e
`bronze.lote_oficial`. Execuções de teste e execuções legadas sem proveniência
classificada ficam fora dessas views, do incremental e da retomada da CLI.
Conceda ao futuro papel leitor da Silver acesso às views oficiais.

### Carga Silver

Com uma identidade de implantação, aplique `src/transformacao/schema.sql` (Bronze),
`src/transformacao/silver.sql` e `src/transformacao/silver_role.sql`, nessa ordem.
Configure a autenticação do papel `radar_silver` no PostgreSQL e sua URL em
`SILVER_DB_URL`. No Supabase, use TLS e conexão direta ou Session Pooler.
Confirme que o papel consegue ler as duas views oficiais da Bronze e que a
leitura direta de `bronze.execucao` e `bronze.lote` retorna permissão negada.

```sh
python -m src.transformacao --execucao UUID_BRONZE_INICIAL --execucao UUID_BRONZE_REVISAO
```

Substitua os UUIDs pelos de execuções oficiais aceitas. Repita a opção para
cargas adicionais. O resultado informa o ID da carga Silver. Consulte
`silver.carga` para o manifesto de sucesso ou o diagnóstico de falha. A
publicação é transacional e revisões parciais preservam as demais chaves.
