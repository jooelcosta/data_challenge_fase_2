# Validação da ingestão Bronze

Execução em 06/12/2026. Python 3.12.16 na `.venv` e PostgreSQL 17.9 em
instância local descartável com socket Unix, encerrada após a verificação.
A última execução da suíte usou libpq 17.9 compilada com OpenSSL.

## Comandos e resultados locais

| Comando | Resultado observado |
| --- | --- |
| `python3.12 -m venv .venv` e `python -m pip install -r requirements.txt` | Dependências instaladas. A compilação do psycopg2 no macOS usou o `pg_config` da instalação de teste e o caminho do OpenSSL em `LDFLAGS`. |
| `python -m pip check` | `No broken requirements found.` |
| `git check-ignore .env .env.local .env.production` | Os três arquivos foram ignorados. O arquivo `.env.example` está versionado com variáveis vazias. |
| `psql -X -v ON_ERROR_STOP=1 -f src/transformacao/schema.sql` | DDL aplicado duas vezes com sucesso. |
| `python -m src.ingestao --criar-schema` | DDL aplicado e reaplicado com sucesso em um banco de teste novo. A conexão foi lida de `DB_URL`. |
| `BRONZE_TEST_DB_URL="$DB_URL" python -m unittest discover -s tests -v` | 24 testes passaram, sendo 17 unitários e 7 integrações com PostgreSQL real. O transporte HTTP das integrações foi controlado. |

A suíte verificou unicidade de requisição, vínculo de lote pai, contador de
tentativas, preservação exata do corpo, JSON com os literais de origem, limpeza
do JSON após corpo inválido e preservação da evidência HTTP após falha de
transporte. Também exercitou checagem territorial individual, divisão persistida,
exclusão mútua após commit, carga inicial, incremental, retomada e revisão.

### Proveniência da carga controlada

| Operação | ID | Resultado observado |
| --- | --- | --- |
| Revisão municipal e retomada | `1c23490f-8273-4196-9fee-f20f3c9d148c` | A primeira passagem saiu com código 1, com cinco lotes aceitos e um pendente. A retomada fez uma única chamada HTTP, saiu com código 0 e preservou os cinco registros aceitos. |
| Nova revisão municipal | `0060850a-1ce9-46c7-b325-0e6702eae685` | Aceita com novo corpo. Todos os registros da execução anterior permaneceram acessíveis e idênticos. |
| Nova revisão nacional | `d0d68bf3-4fbc-4fb3-a701-cffb4f744ea1` | Aceita com novo ID. A requisição do IPCA gravou a categoria `315[7169]`. |

Na retomada municipal, o lote `169`, chave
`ee294871229701a1668a28e98512b2dcc3a228feae1eb00a747f2f1db9ecbd54`, foi aceito
na segunda tentativa. Era uma requisição IBGE
`/api/v3/agregados/6579/periodos/2021/variaveis/9324` com
`localidades=N6[2507507]`.

### Consultas públicas reais

- `python -m src.ingestao --modo revisao --serie ipca --mes-inicio 2026-10 --mes-fim 2026-10`
  coletou do IBGE e gravou no PostgreSQL local. A execução
  `4db12910-6024-454c-9aa9-1462c4679ff5` terminou como aceita. Metadados,
  períodos e a observação `202610` foram aceitos, cada um com HTTP 200 e uma
  tentativa. A observação usou `N1[1]` e `315[7169]`.
- A consulta ao SGS 10813 para 05/10/2025 devolveu HTTP 404 com
  `SGSNegocioException: Value(s) not found`. O coletor reconhece esse
  diagnóstico do SGS como evidência de ausência. A busca anterior da Selic
  tem como limite a primeira referência declarada para SGS 432, 05/03/1999.
  [Catálogo oficial da meta Selic](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom)

## Decisões técnicas da implementação

- O DDL acrescenta campos operacionais às duas tabelas previstas.
  `configuracao` e `referencias` guardam parâmetros da execução, referências e
  lotes históricos reutilizados. `aceito_em` delimita o histórico aceitável para
  uma execução. `corpo_bytes` preserva os bytes de respostas que o tipo
  `text` do PostgreSQL não consegue representar.
- Um período municipal pode satisfazer o incremental se os lotes aceitos
  de uma execução anterior cobrem o cadastro atual, incluindo os descendentes
  de lotes divididos. A releitura dos dois últimos períodos é feita na execução atual.
- `--criar-schema` usa a mesma configuração PostgreSQL da CLI e aplica o
  arquivo SQL. Isso evita colocar o valor de `DB_URL` nos argumentos do processo.

## Pendências

- **Validação remota bloqueante para a tarefa 3.4.** O integrante responsável
  pelo Supabase deve disponibilizar um banco de teste autorizado no projeto
  existente. Ainda é preciso aplicar o DDL, verificar TLS, gravar e ler um
  lote controlado e confirmar que o bloqueio persiste após commit no modo
  de conexão do host. Os comandos estão no [README](../README.md).
- **Validação humana.** Manter a change aberta até a revisão humana e a
  conclusão da integração remota.
- **Dependente de exploração.** A cobertura das sessões esperadas de câmbio
  permanece sem calendário validado. A Bronze registra quantidade e extremos
  observados.
