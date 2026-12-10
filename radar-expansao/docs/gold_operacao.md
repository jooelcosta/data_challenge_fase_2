# Publicação e validação da Gold

Execute os comandos na pasta `radar-expansao/`. Aplique as migrações no ambiente remoto e execute a carga remota após a autorização correspondente. A Bronze e a Silver precisam estar instaladas.

## Migração e carga

```sh
psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f src/transformacao/silver_evidence.sql
psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f src/transformacao/silver_role.sql
psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f src/transformacao/gold.sql
psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f src/transformacao/gold_role.sql
```

Use o papel de migração para localizar o acervo oficial já aceito e as execuções anteriormente publicadas na Silver.

```sql
SELECT id, modo, iniciada_em, referencias
FROM bronze.execucao_oficial WHERE status='aceita' ORDER BY iniciada_em, id;

SELECT DISTINCT origem.id, origem.iniciada_em
FROM silver.carga c CROSS JOIN LATERAL unnest(c.execucoes) AS x(id)
JOIN bronze.execucao_oficial origem ON origem.id=x.id
WHERE c.status='aceita' AND origem.status='aceita'
ORDER BY origem.iniciada_em, origem.id;
```

Forneça, como argumentos `--execucao` repetidos, os UUIDs oficiais que compõem o histórico municipal e nacional já validado. Use `SILVER_DB_URL` com o papel `radar_silver` e conexão direta ou Session Pooler com TLS no Supabase. A CLI usa apenas evidência persistida. Inclua as revisões oficiais que completam as janelas mensais históricas.

```sh
.venv/bin/python -m src.transformacao --gold \
  --execucao "$UUID_BRONZE_INICIAL" --execucao "$UUID_BRONZE_REVISAO"
psql -X -v ON_ERROR_STOP=1 "$AUDIT_DB_URL" -f docs/gold_validacao.sql
```

A publicação conjunta repovoa as evidências no próprio commit. Se for necessário preparar o histórico Silver separadamente, execute a chamada legada com os mesmos UUIDs, sem a opção `--gold`. Para retomar uma falha, repita a chamada conjunta com os UUIDs correspondentes. O ponteiro ativo preserva a publicação anterior até um commit bem-sucedido.

O papel `radar_silver` usa as duas views oficiais da Bronze, escreve na Silver e promove a Gold. O grupo `radar_gold_leitor` tem leitura das saídas e do apontador. O papel de auditoria usado nas consultas deve ter também leitura em `gold.publicacao` e `gold.tentativa`. Consulte essas tabelas em uma transação de leitura com snapshot consistente.

## Teste local isolado

Use PostgreSQL descartável. Aplique `schema.sql`, `silver.sql`, `silver_evidence.sql`, `silver_role.sql`, `gold.sql` e `gold_role.sql` nessa ordem em quatro bancos vazios. Configure as variáveis abaixo com conexões **locais**.

| Banco | Variáveis |
| --- | --- |
| Bronze | `BRONZE_TEST_DB_URL` com o dono do banco |
| Silver | `SILVER_TEST_DB_URL` com o dono e `SILVER_TEST_READER_URL` com `radar_silver` |
| Gold | `GOLD_TEST_DB_URL` com o dono e `GOLD_TEST_PUBLISHER_URL` com `radar_silver` |
| Reprodução | `GOLD_TEST_REPLAY_URL` com o dono, em banco distinto e vazio |

```sh
.venv/bin/python -m unittest discover -s tests -v
openspec validate implement-gold --strict
```

No teste de reprodução, a Bronze da publicação original é copiada para o banco isolado com seus IDs de lote. O normalizador Silver é executado novamente e o hash de insumos Gold é comparado ao manifesto anterior. Para reprodução de um histórico oficial, use as execuções oficiais e as dependências listadas no manifesto e preserve os valores de precedência. Restrinja o snapshot Silver às chaves e lotes indicados no manifesto antes de conferir os resultados com a versão do método e o fechamento registrados.
