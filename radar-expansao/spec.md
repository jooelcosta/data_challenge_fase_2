# Radar de Expansão — Especificação técnica

O `prd.md` ainda está vazio. Esta especificação assume um primeiro recorte nacional por município, com população residente estimada e PIB municipal nominal como indicadores iniciais. A cobertura histórica depende dos períodos publicados para cada série. As etapas, tabelas e comandos de carga abaixo descrevem a implementação planejada.

## Referência da fase 1

A fase 1 está clonada localmente em [`referencias/data_challenge_fase_1/`](referencias/data_challenge_fase_1), no commit `92bb922`. O clone mantém seu próprio histórico e está excluído do versionamento do projeto principal. Para recriá-lo, execute na pasta `radar-expansao/`:

```sh
mkdir -p referencias
git clone https://github.com/jooelcosta/data_challenge_fase_1.git referencias/data_challenge_fase_1
git -C referencias/data_challenge_fase_1 checkout 92bb922
```

| Componente da referência | Implementação observada | Aplicação no Radar |
|---|---|---|
| `services/api.py` e `jsons/` | Cliente `requests` para a API da Câmara, coleta paginada e armazenamento de JSON bruto por recurso | Cliente IBGE com divisão por território e período e identificação determinística da requisição |
| `src/{deputados,partidos,proposicoes,votacoes,despesas}.py` | Funções bronze, silver e gold por domínio, tratamento com pandas e publicação com SQLAlchemy em PostgreSQL | Separar a ingestão e a transformação, persistir a silver e publicar o modelo municipal no PostgreSQL |
| `app.py` e `.github/workflows/incremental.yml` | CLI com intervalo de datas, execução sequencial e interrupção se um subprocesso falhar. Workflow acionado por `workflow_dispatch` | CLI de carga por ano de referência, acionável manualmente ou por n8n |
| `pyproject.toml`, `uv.lock` e `requirements.txt` | Python, pandas, requests, Loguru, python-dotenv, SQLAlchemy e psycopg2 | Preservar a base Python e adicionar Streamlit para consulta |
| `README.md` | Descreve Supabase, enriquecimento de proposições com IA e agendamento por n8n | PostgreSQL local ou Supabase. O workflow do Radar será exportado para `n8n/` |

O `app.py` da fase 1 é o orquestrador de ETL. No Radar, `src/app/app.py` é a interface Streamlit. A referência declara Python 3.12.1 em `.python-version` e usa 3.11 no GitHub Actions. O Radar adota Python 3.12 para seu ambiente local.

## Arquitetura

```mermaid
flowchart LR
    IBGE["IBGE — Localidades v1 e Agregados v3"] --> B["Bronze — JSON bruto e controle de lotes"]
    B --> S["Silver — Municípios, indicadores e observações validadas"]
    S --> G["Gold — Painel municipal por ano"]
    G --> A["Streamlit — Comparação e série histórica"]
    N["n8n — Agendamento e monitoramento"] -. dispara .-> B
```

O PostgreSQL armazena as três camadas em schemas separados. A bronze guarda o corpo da resposta em texto para permitir reprocessamento fiel. O Streamlit acessa a gold com uma conta de leitura.

## APIs e parâmetros

Todas as chamadas abaixo são `GET`, sem autenticação. Base comum `https://servicodados.ibge.gov.br/api`.

| Finalidade | Rota | Parâmetros e resultado |
|---|---|---|
| Listar UFs | `/v1/localidades/estados` | Sem parâmetros. Usa `id`, `sigla` e `nome`. |
| Listar municípios por UF | `/v1/localidades/estados/{uf_id}/municipios` | `uf_id` é o identificador retornado pela lista de estados. Usa `id` e `nome` e associa a UF da requisição. |
| Validar catálogo | `/v3/agregados/{agregado}/metadados` | `agregado=6579` para população e `5938` para PIB. Verifica variável, unidade e nível territorial N6. |
| Descobrir períodos | `/v3/agregados/{agregado}/periodos` | Sem parâmetros de consulta. Usa os códigos publicados para planejar a carga de cada série. |
| Coletar população | `/v3/agregados/6579/periodos/{ano}/variaveis/9324` | `ano` publicado para a série. Query `localidades=N6[municipio1,municipio2,...]`. Unidade de origem em pessoas. |
| Coletar PIB | `/v3/agregados/5938/periodos/{ano}/variaveis/37` | Mesmo formato de ano e de `localidades`. PIB a preços correntes em mil reais na origem. |

Exemplo de lote de população com municípios da mesma UF:

```text
GET /api/v3/agregados/6579/periodos/2024/variaveis/9324?localidades=N6%5B3550308%2C3509502%5D
```

- [API de Localidades do IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)
- [Metadados do agregado de população 6579](https://servicodados.ibge.gov.br/api/v3/agregados/6579/metadados)
- [Metadados do agregado de PIB 5938](https://servicodados.ibge.gov.br/api/v3/agregados/5938/metadados)

### Divisão das requisições e retomada

- Formar lotes por agregado, variável, ano e UF. Dentro da UF, ordenar os códigos N6 e consultar até 100 municípios por chamada, com uma chamada por vez e intervalo inicial de um segundo. São parâmetros operacionais configuráveis do Radar.
- Para `429`, respeitar `Retry-After` quando disponível. Para timeout e `5xx`, tentar novamente com espera exponencial e jitter, com até cinco tentativas no total. Se persistir um timeout sensível ao volume ou a resposta indicar excesso de dados ou comprimento de URL, dividir o lote ao meio e persistir os lotes filhos. Erros de parâmetro seguem para diagnóstico. Ao chegar a um município e ainda falhar, registrar a falha para retomada.
- Conferir os códigos devolvidos contra o lote esperado. Se um município vigente estiver ausente numa série histórica, registrar a ausência após checagem individual. Falhas de transporte ou respostas inválidas mantêm o lote pendente.
- Identificar cada lote pela requisição canônica na execução. Retomar apenas lotes pendentes ou com falha. Cada nova execução de revisão pode baixar novamente a mesma requisição.

## Modelo de dados

Tipos PostgreSQL. Colunas são obrigatórias, salvo as indicadas como opcionais. Códigos territoriais são texto para preservar a representação oficial.

| Tabela | Grão e colunas | Chaves e relacionamentos |
|---|---|---|
| `bronze.execucao` | Uma execução. `id uuid`, `modo text`, `status text`, `iniciada_em timestamptz`, `finalizada_em timestamptz` opcional | PK `id` |
| `bronze.lote` | Uma requisição planejada. `id bigint`, `execucao_id uuid`, `chave text`, `rota text`, `parametros jsonb`, `lote_pai_id bigint` opcional, `status text`, `tentativas integer`, `http_status integer` opcional, `corpo text` opcional, `coletado_em timestamptz` opcional, `erro text` opcional | PK `id`, único `(execucao_id,chave)`, FKs para execução e lote pai |
| `silver.uf` | Uma UF. `codigo_uf char(2)`, `sigla char(2)`, `nome text` | PK `codigo_uf`, sigla única |
| `silver.municipio` | Um município. `codigo_ibge char(7)`, `codigo_uf char(2)`, `nome text`, `ativo boolean` | PK `codigo_ibge`, FK para UF |
| `silver.indicador` | Uma série IBGE. `agregado_id integer`, `variavel_id integer`, `nome text`, `unidade_origem text`, `unidade_padrao text`, `fator_conversao numeric` | PK `(agregado_id,variavel_id)` |
| `silver.observacao` | Um valor por série, município e ano. `agregado_id integer`, `variavel_id integer`, `codigo_ibge char(7)`, `ano smallint`, `valor numeric` opcional, `status text`, `valor_origem text` opcional, `lote_id bigint` | PK `(agregado_id,variavel_id,codigo_ibge,ano)`, FKs para indicador, município e lote |
| `gold.painel_municipal_anual` | Uma linha por município e ano com observação. `codigo_ibge char(7)`, `ano smallint`, `municipio text`, `uf char(2)`, `populacao bigint` opcional, `pib_brl numeric` opcional, `pib_per_capita_brl numeric` opcional, `atualizado_em timestamptz` | PK `(codigo_ibge,ano)`, FK para município. Índice em `(ano,uf)` para filtros |

## Transformações

### Bronze → silver

1. Validar HTTP, formato JSON, variável, unidade, território e período. Preservar o corpo recebido mesmo se a validação falhar. Registrar a causa no lote e manter a execução pendente até corrigir a inconsistência.
2. Atualizar as dimensões a partir de uma coleta territorial completa. Preservar códigos históricos já conhecidos e marcar como inativos os ausentes do cadastro atual. Em cargas históricas, o catálogo atual delimita a descoberta inicial de códigos. Um código histórico confirmado pode ser incluído na dimensão antes de carregar suas observações.
3. Expandir os campos de série da resposta em uma linha por município, ano e indicador. Converter população para pessoas inteiras e multiplicar PIB por 1.000 para obter reais correntes, usando aritmética decimal. Validar valores não negativos e a integridade das chaves.
4. Representar valores especiais do IBGE ou ausências confirmadas com `valor=NULL` e status de ausência, mantendo o literal de origem quando existir. Preservar zeros publicados. Deduplicar valores idênticos pela chave natural e tratar valores conflitantes no mesmo lote como erro de validação.

### Silver → gold

1. Agrupar observações por município e ano, projetar população e PIB em colunas e anexar nome do município e sigla da UF.
2. Calcular `pib_per_capita_brl = pib_brl / populacao` apenas quando as duas séries têm dados no mesmo ano e a população é maior que zero. Exibir o resultado como cálculo do Radar, com a população estimada como denominador.
3. Publicar por `INSERT ... ON CONFLICT ... DO UPDATE`. Recalcular os pares município–ano impactados pelas observações e as linhas históricas afetadas por mudanças nas dimensões. Mostrar o ano de referência de cada série no Streamlit, mantendo os filtros por ano e UF. Comparações temporais de PIB exibem valores nominais em reais correntes.

## Carga inicial, atualização e reprocessamento

- **Inicial** — atualizar UF e município e consultar metadados e períodos de ambas as séries. Para cada série, carregar seus anos disponíveis dentro do intervalo configurado. Um ano pode ter dados de apenas uma série.
- **Incremental** — o n8n verifica as publicações uma vez por semana, com fuso `America/Sao_Paulo`. Processar períodos publicados ainda sem carga completa e consultar novamente os dois últimos períodos publicados de cada série para capturar revisões. Permitir reprocessar explicitamente anos mais antigos.
- **Publicação** — marcar cada lote validado conforme chega à bronze. Quando todos os lotes obrigatórios estiverem validados, publicar os upserts de silver e gold em uma transação. Se a execução falhar, manter a gold anterior disponível, preservar os lotes já coletados e retomar pelo ID da execução. Usar um bloqueio de publicação no PostgreSQL para impedir que duas cargas concorrentes publiquem visões sobrepostas.
- **Operação** — o n8n aciona a CLI por SSH em um host com a aplicação instalada e registra ID, duração e status. O processo retorna código diferente de zero em caso de falha. O JSON exportado ficará em `n8n/`, com credenciais configuradas na instância.

## Stack e execução

Python 3.12, requests, pandas, SQLAlchemy, psycopg2, python-dotenv, PostgreSQL e Streamlit. O n8n é necessário para a execução agendada. O plano de arquivos é:

| Caminho | Responsabilidade |
|---|---|
| `src/ingestao/` | Cliente IBGE, planejamento de lotes, persistência bronze e CLI |
| `src/transformacao/` | DDL em `schema.sql`, validações de silver e publicação de gold |
| `src/app/app.py` | Filtros e consulta da gold |
| `.env.example` | `DB_URL` para a carga e `DB_READ_URL` para o painel, sem credenciais reais |
| `n8n/` | Exportação JSON do workflow |

Para rodar o esqueleto atual a partir de `radar-expansao/`:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run src/app/app.py
```

Após implementar o pipeline, preencher `.env` a partir de `.env.example`, criar o banco PostgreSQL e aplicar `src/transformacao/schema.sql` com a conta de carga. Executar a CLI planejada no mesmo ambiente virtual:

```sh
python -m src.ingestao --modo inicial --ano-inicio 2021 --ano-fim 2024
python -m src.ingestao --modo incremental
python -m src.ingestao --retomar ID_DA_EXECUCAO
python -m streamlit run src/app/app.py
```

A carga inicial usa anos ilustrativos. A validação de entrega deve incluir uma carga de uma UF, um ano com cobertura parcial, uma retomada após falha e uma repetição da mesma carga para conferir a ausência de duplicatas.
