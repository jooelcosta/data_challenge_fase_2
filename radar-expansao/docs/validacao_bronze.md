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

- **Validação humana.** O relatório foi aprovado. Após a verificação final,
  a change foi arquivada em 07/12/2026.
- **Dependente de exploração.** A cobertura das sessões esperadas de câmbio
  permanece sem calendário validado. A Bronze registra quantidade e extremos
  observados.

### Tentativa remota em 07/12/2026

O endpoint direto do Supabase respondeu via IPv6. Após configurar as duas URIs
com TLS obrigatório, o PostgreSQL devolveu falha de autenticação por senha
para ambas. A leitura de schemas, a validação de TLS na sessão, o teste de
bloqueio remoto e a verificação de gravação e leitura seguem pendentes.
A tentativa não executou DDL nem gravou no banco remoto.

### Reteste remoto em 07/12/2026

Após atualização do `.env`, `DB_URL` e `DB_READ_URL` autenticaram e
confirmaram TLS na sessão. A consulta ao catálogo confirmou os schemas
`bronze`, `silver` e `gold`, cada um com zero tabelas ou views visíveis.
Um bloqueio consultivo adquirido por `DB_URL` impediu a aquisição da mesma
chave por outra sessão após o commit. A primeira sessão liberou o bloqueio.
A aplicação do DDL e a gravação e leitura de um lote controlado permanecem
pendentes na tarefa 3.4.

### DDL e integração remota em 07/12/2026

Após autorização, `python -m src.ingestao --criar-schema` concluiu com
`Schema Bronze aplicado.` no mesmo Supabase. O DDL criou as tabelas
`bronze.execucao` e `bronze.lote`.

Com `BRONZE_REQUIRE_TLS=1` e a conexão direta de `DB_URL`, executei
`test_bronze_postgres.PostgresTest.test_lock_survives_commit_with_controlled_read_write`.
O teste passou. O cliente confirmou TLS na sessão. Uma sessão gravou e aceitou
um lote controlado de IPCA 202610 com resposta HTTP simulada. Uma segunda
sessão leu o lote aceito e teve a tentativa de bloqueio do mesmo ID rejeitada
após o commit da primeira. A gravação, a leitura e o bloqueio foram exercitados
no PostgreSQL remoto real. O lote de teste foi mantido como evidência.

## Validação com dados reais

### Isolamento das evidências de integração

No Supabase, o lote simulado de IPCA continuou armazenado sob o ID `1` na
execução `0bff93e5-a45f-4aa5-a285-42162e5b6bc8`. O corpo foi preservado, com
SHA-256 `19b6e30e436556a716fddd2dfd289305c6b2976764c6fc459befccbc3add6895`
após a classificação. A execução está marcada como `simulada` e o lote ficou
fora de `bronze.lote_oficial`. Uma tentativa de retomada pelo caminho oficial
foi rejeitada.

Execuções legadas ficam como `nao_classificada` por padrão. O histórico usado
pelo incremental consulta as views oficiais e a retomada exige a mesma
origem. O teste controlado remoto agora grava com origem `simulada`. O
contrato de leitura para a futura Silver é usar `bronze.execucao_oficial` e
`bronze.lote_oficial`, selecionar lotes aptos conforme seu estado e conceder
ao papel leitor acesso apenas às views. A validação atual deixou a Silver
sem implementação e sem provisionar seu papel.

### Carga reduzida no Supabase

| Execução | Estado | Tempo | Requisições | Aceitos | Pendentes | Falhas |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `97c96102-eaf0-4f65-8d8b-77ba1241ba1a` | aceita | 39,353 s | 15 | 15 | 0 | 0 |

Dois lotes de cadastro trouxeram a UF e os 223 municípios. Seis lotes
trouxeram metadados e períodos dos três agregados IBGE. Os sete lotes de
dados continham população, PIB, VAB total e VAB industrial de 2021 para
Campina Grande e João Pessoa, IPCA de outubro de 2026 para o Brasil e
meta Selic e dólar compra no intervalo de 01 a 31/10/2026. As 15 requisições
receberam HTTP 200. Para cada rota e conjunto de parâmetros, o SHA-256 dos
bytes recebidos coincidiu com o do corpo recuperado e o PostgreSQL confirmou
a igualdade entre o JSON do corpo e o JSONB armazenado. Os validadores
confirmaram catálogo, variável, unidade, território, categoria e período ou
janela. A conexão com o destino usou TLS.

### Carga inicial de 2018 a 2026 no Supabase

Comando inicial `python -m src.ingestao --modo inicial --ano-inicio 2018 --ano-fim 2026`.
A execução `90be6dd4-8662-4147-83c1-002facc1b4a1` terminou o primeiro ciclo
em 260,741 s, com 111 requisições HTTP 200, 99 lotes aceitos e 12 pendentes
por divergência de unidade. O IBGE retornou campo `unidade` vazio no VAB
total (498) e industrial (517) de 2022 e 2023. Cada resposta continha a
variável esperada e o literal `...` para todos os territórios retornados.
O JSONB coincidia com o corpo dos 12 lotes. O catálogo 5938 confirmou a
unidade Mil Reais.

Ajustei o validador para aceitar unidade vazia exclusivamente nas duas
variáveis de VAB quando todo valor retornado for `...`. Variável, categoria,
território e período continuam validados, e uma resposta com valor numérico
e unidade vazia continua pendente. A suíte pós-ajuste passou com 26 testes
locais, sendo 18 unitários e 8 integrações com PostgreSQL real.

A retomada com `python -m src.ingestao --retomar 90be6dd4-8662-4147-83c1-002facc1b4a1`
concluiu no mesmo ID, com código de saída 0. As 12 novas tentativas
resolveram as pendências e os demais lotes foram reaproveitados. Ao final,
os 111 corpos persistidos estavam associados a HTTP 200, com equivalência
entre o corpo e o JSONB para todos. A conferência releu os 111 lotes e
validou catálogo, metadados, parâmetros, território e janelas. A execução
constava como `aceita`, com `pendencias=[]`.

| Estado | Tempo desde o início | Requisições acumuladas | Aceitos | Pendentes | Falhas entre pendentes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primeiro ciclo | 4 min 20,741 s | 111 | 99 | 12 | 12 |
| Após retomada | 7 min 27,451 s | 123 | 111 | 0 | 0 |

O tempo final é a diferença entre `finalizada_em` e `iniciada_em` e inclui
o diagnóstico e a pausa entre os ciclos. A contagem de requisições
corresponde à soma de `tentativas`. As falhas de validação do primeiro
ciclo foram mantidas no registro acima. A tabela guarda o estado e a
evidência HTTP mais recentes de cada requisição.

| Indicador | Origem | Períodos efetivamente coletados | Cobertura observada |
| --- | --- | --- | --- |
| População estimada | IBGE 6579/9324 | 2018–2021 e 2024–2026 | 223 valores numéricos por ano |
| PIB a preços correntes | IBGE 5938/37 | 2018–2023 | 223 valores numéricos por ano |
| VAB total | IBGE 5938/498 | 2018–2023 | 223 valores numéricos por ano até 2021. Em 2022 e 2023, 223 marcadores `...` por ano |
| VAB industrial | IBGE 5938/517 | 2018–2023 | 223 valores numéricos por ano até 2021. Em 2022 e 2023, 223 marcadores `...` por ano |
| IPCA geral | IBGE 7060/63 | Nov/2024 a out/2026 | 24 meses consecutivos para o Brasil |
| Meta Selic | BCB SGS 432 | 01–31/10/2025 e 01–31/10/2026 | 31 observações em cada janela |
| Dólar compra | BCB SGS 10813 | 01–31/10/2025 e 01–31/10/2026 | 23 cotações de 01 a 31/10/2025 e 21 de 01 a 30/10/2026 |

**Cobertura do ranking.** Os 223 códigos do cadastro da Paraíba tiveram
valores numéricos nas quatro referências exigidas. Isso inclui as duas
unidades de referência simuladas do projeto, cujas observações têm origem
oficial.

| Referência | Ano | Municípios válidos | Campina Grande (2504009) | João Pessoa (2507507) |
| --- | --- | ---: | --- | --- |
| População mais recente | 2026 | 223 | presente | presente |
| População base | 2021 | 223 | presente | presente |
| VAB total | 2021 | 223 | presente | presente |
| VAB industrial | 2021 | 223 | presente | presente |

O PIB mais recente é de 2023. O último ano com PIB e população para os
223 municípios foi 2021. O catálogo de IPCA ainda não incluía novembro
de 2026 na execução, de modo que o mês comum foi outubro de 2026. A
cobertura do câmbio descreve as observações retornadas pelo SGS. A
completude frente ao calendário de sessões segue pendente de exploração.

As quatro consultas de conferência abaixo foram executadas no Supabase.
Retornaram três execuções, 126 lotes oficiais, um lote simulado excluído
da view e quatro linhas de cobertura com 223 municípios válidos cada.
A change permanecia aberta para validação humana nessa etapa.

### Consultas de conferência no SQL Editor do Supabase

**Execuções, duração e classificação dos lotes**

```sql
SELECT e.id, e.origem, e.modo, e.status, e.iniciada_em, e.finalizada_em,
       e.finalizada_em - e.iniciada_em AS duracao,
       e.referencias - 'ano_comum_pib_populacao' AS referencias,
       coalesce(sum(l.tentativas), 0) AS requisicoes,
       count(l.id) FILTER (WHERE l.status = 'aceito') AS aceitos,
       count(l.id) FILTER (WHERE l.status <> 'aceito') AS pendentes,
       count(l.id) FILTER (WHERE l.status = 'pendente' AND l.erro IS NOT NULL)
           AS falhas_entre_pendentes
FROM bronze.execucao e
LEFT JOIN bronze.lote l ON l.execucao_id = e.id
WHERE e.id IN ('0bff93e5-a45f-4aa5-a285-42162e5b6bc8',
               '97c96102-eaf0-4f65-8d8b-77ba1241ba1a',
               '90be6dd4-8662-4147-83c1-002facc1b4a1')
GROUP BY e.id
ORDER BY e.iniciada_em;
```

**Requisições, metadados e correspondência do corpo com o JSON armazenado**

```sql
SELECT l.execucao_id, l.id, l.fonte, l.rota, l.parametros, l.status,
       l.http_status, l.coletado_em, l.tentativas, l.erro,
       octet_length(l.corpo) AS bytes, md5(l.corpo) AS md5_corpo,
       CASE WHEN l.rota LIKE '%/metadados' THEN l.resposta END AS metadados,
       CASE WHEN l.resposta IS NOT NULL
            THEN l.corpo::jsonb = l.resposta END AS corpo_confere_com_json
FROM bronze.lote_oficial l
WHERE l.execucao_id IN ('97c96102-eaf0-4f65-8d8b-77ba1241ba1a',
                        '90be6dd4-8662-4147-83c1-002facc1b4a1')
ORDER BY l.execucao_id, l.id;
```

**Evidência simulada preservada e ausente da view oficial**

```sql
SELECT e.id, e.origem, l.id AS lote, octet_length(l.corpo) AS bytes,
       EXISTS (SELECT 1 FROM bronze.lote_oficial o WHERE o.id = l.id)
           AS visivel_no_acervo_oficial
FROM bronze.execucao e
JOIN bronze.lote l ON l.execucao_id = e.id
WHERE e.id = '0bff93e5-a45f-4aa5-a285-42162e5b6bc8';
```

**Cobertura do ranking e presença das unidades de referência**

```sql
WITH alvo AS (
    SELECT id, referencias FROM bronze.execucao_oficial
    WHERE id = '90be6dd4-8662-4147-83c1-002facc1b4a1'
),
esperadas AS (
    SELECT a.id, v.variavel, v.ano
    FROM alvo a
    CROSS JOIN LATERAL (VALUES
        ('9324', a.referencias->>'populacao'),
        ('9324', a.referencias->>'populacao_base'),
        ('498', a.referencias->>'abertura_industrial'),
        ('517', a.referencias->>'abertura_industrial')
    ) AS v(variavel, ano)
),
dados AS (
    SELECT e.variavel, e.ano, s->'localidade'->>'id' AS municipio,
           s->'serie'->>e.ano AS literal
    FROM esperadas e
    JOIN bronze.lote_oficial l ON l.execucao_id = e.id
    CROSS JOIN LATERAL jsonb_array_elements(
        CASE WHEN jsonb_typeof(l.resposta) = 'array' THEN l.resposta ELSE '[]' END) v
    CROSS JOIN LATERAL jsonb_array_elements(v->'resultados') r
    CROSS JOIN LATERAL jsonb_array_elements(r->'series') s
    WHERE l.fonte = 'IBGE' AND l.status = 'aceito' AND l.http_status = 200
      AND l.rota LIKE '%/periodos/' || e.ano || '/variaveis/' || e.variavel
      AND s->'localidade'->'nivel'->>'id' = 'N6'
)
SELECT variavel, ano, count(DISTINCT municipio) AS retornados,
       count(DISTINCT municipio) FILTER (WHERE literal ~ '^[0-9]+([.][0-9]+)?$') AS validos,
       bool_or(municipio = '2504009' AND literal ~ '^[0-9]+([.][0-9]+)?$') AS campina_grande,
       bool_or(municipio = '2507507' AND literal ~ '^[0-9]+([.][0-9]+)?$') AS joao_pessoa
FROM dados
GROUP BY variavel, ano
ORDER BY variavel, ano;
```

## Verificação final após aprovação humana

A revisão confirmou as 11 tarefas e os quatro artefatos do OpenSpec. O
contrato de leitura oficial foi incorporado ao [contrato de dados](data_contracts.md).
A matriz de aderência por cenário está no
[registro de encerramento](../prompts/023-validar-e-arquivar-bronze.md).

### Complemento do histórico mensal no Supabase

A carga inicial cobriu outubro de 2025 e outubro de 2026 para a comparação
anual. Para abastecer a evolução mensal pedida no enunciado, completei as
lacunas do mesmo intervalo de 24 meses disponível no IPCA, de novembro de
2024 a outubro de 2026. Usei a CLI existente, com
`python -m src.ingestao --modo revisao --serie CODIGO --data-inicio AAAA-MM-DD --data-fim AAAA-MM-DD`.
As janelas abaixo excluem os dois meses já coletados na carga inicial.

| Série | Janela | Execução | Observações |
| --- | --- | --- | ---: |
| 432 Selic | 01/11/2024–30/09/2025 | `c4be8c5e-8976-4944-be7b-2fa0ed1b78f8` | 334 |
| 432 Selic | 01/11/2025–30/09/2026 | `5e37cce2-7d7a-44bb-90fd-6eb40e759d1c` | 334 |
| 10813 dólar compra | 01/11/2024–30/09/2025 | `fa7b5b12-b47b-47b8-a1ff-b2755849d160` | 228 |
| 10813 dólar compra | 01/11/2025–30/09/2026 | `666b42ee-2405-422f-8e41-a31103e724d6` | 228 |

As quatro execuções foram aceitas com uma requisição e um lote cada. A
leitura conjunta com a carga inicial confirmou 24 meses em cada série,
730 observações diárias de Selic e 500 de dólar compra, sem duplicatas na
chave série e data nesse conjunto. As oito respostas do SGS conferem com
seus corpos persistidos e parâmetros de data. A eventual sobreposição da
carga reduzida permanece como evidência de validação em uma execução
separada. A cobertura mensal futura depende da ingestão de janelas
adicionais pela CLI conforme os novos meses forem publicados. O
incremental continua dedicado às referências de comparação do SPEC.

### Limitações operacionais

- **Câmbio.** Há observações em todos os 24 meses verificados. A completude
  em relação às sessões esperadas continua sem validação por um calendário
  oficial aplicável.
- **Permissões de leitura.** As views filtram pela origem oficial. O teste
  remoto usou as credenciais existentes e não homologou um papel restrito
  da Silver. Antes de operar a Silver, será obrigatório verificar que
  seu papel lê as views e que as tabelas brutas estão inacessíveis.
- **Evidências HTTP.** O contador acumula tentativas. Para um lote ainda
  pendente, a última resposta HTTP substitui os campos de evidência da
  resposta anterior. Falha sem resposta preserva esses campos. O corpo
  original permanece em `corpo` ou `corpo_bytes` e o lote aceito é
  preservado pela aplicação. O modelo não oferece trilha individual de
  cada tentativa nem captura todos os cabeçalhos HTTP.
