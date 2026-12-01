# Radar de Expansão — Especificação técnica

O Radar de Expansão recomenda ao dono ou diretor de expansão os dez municípios da Paraíba com maior potencial para a próxima unidade de uma rede fictícia de restaurantes populares 24 horas em polos industriais. A operação atende trabalhadores dos três turnos, motoristas e prestadores de serviço. Ticket de R$ 18–28 e duas unidades atuais são premissas simuladas do [PRD](prd.md). As etapas, tabelas e comandos abaixo descrevem a implementação planejada.

O dashboard publicado deve justificar o Top 3, detalhar o Top 10 e exibir o sinal econômico nacional. O ranking orienta a priorização municipal. A escolha do imóvel, o levantamento de empresas e refeitórios, a viabilidade financeira, o cardápio, a escala de turnos, os convênios e o PAT ficam para etapas posteriores. As fontes externas são IBGE e Banco Central.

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
    BCB["Banco Central — SGS"] --> B
    IBGE["IBGE — Localidades v1 e Agregados v3"] --> B["Bronze — JSON bruto e controle de lotes"]
    B --> S["Silver — Municípios e séries municipais e nacionais"]
    S --> G["Gold — Histórico municipal, ranking e sinal econômico"]
    G --> A["Streamlit — Top 10, Top 3 e cenário econômico"]
    N["n8n — Agendamento e monitoramento"] -. dispara .-> B
```

O PostgreSQL armazena as três camadas em schemas separados. A bronze guarda o corpo da resposta em texto para permitir reprocessamento fiel. O Streamlit acessa a gold com uma conta de leitura.

## APIs e parâmetros

Todas as chamadas são `GET`, sem autenticação. Base do IBGE `https://servicodados.ibge.gov.br/api`.

| Finalidade | Rota | Parâmetros e resultado |
|---|---|---|
| Listar UFs | `/v1/localidades/estados` | Sem parâmetros. Seleciona a Paraíba (código 25). |
| Listar municípios por UF | `/v1/localidades/estados/{uf_id}/municipios` | `uf_id=25` delimita a carga aos 223 municípios da Paraíba. Usa `id` e `nome` e associa a UF da requisição. |
| Validar catálogo | `/v3/agregados/{agregado}/metadados` | `agregado=6579` para população e `5938` para PIB e VAB e `1737` para IPCA. Verifica variável, unidade e nível territorial (N6 municipal e N1 nacional). |
| Descobrir períodos | `/v3/agregados/{agregado}/periodos` | Sem parâmetros de consulta. Usa os códigos publicados para planejar a carga de cada série. |
| Coletar população | `/v3/agregados/6579/periodos/{ano}/variaveis/9324` | `ano` publicado para a série. Query `localidades=N6[municipio1,municipio2,...]`. Unidade de origem em pessoas. |
| Coletar PIB | `/v3/agregados/5938/periodos/{ano}/variaveis/37` | Mesmo formato de ano e de `localidades`. PIB a preços correntes em mil reais na origem. |

| Coletar VAB | `/v3/agregados/5938/periodos/{ano}/variaveis/{variavel}` | Selecionar pelos metadados as variáveis de VAB total e VAB industrial a preços correntes. Mesmo recorte territorial do PIB. Converter mil reais para reais. |
| Coletar IPCA | `/v3/agregados/1737/periodos/{mes}/variaveis/{variavel}` | Selecionar pelos metadados o IPCA acumulado em 12 meses (%), com `localidades=N1[1]` e mês no formato AAAAMM. |
| Coletar Selic e dólar | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados` | Séries SGS 432 (meta Selic, % a.a.) e 1 (dólar venda, R$/US$). Usar `formato=json`, `dataInicial` e `dataFinal` em DD/MM/AAAA, com janelas de até dez anos. |

Validar o mapeamento das variáveis IBGE antes de executar a carga. Descobrir o ano da indústria pela presença de VAB total e industrial, pois a existência de PIB no período é insuficiente. O IBGE publicou os resultados de 2022 e 2023 sem a abertura setorial. [Produto Interno Bruto dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?c=1500701&t=series-historicas)

Exemplo de lote de população com municípios da Paraíba:

```text
GET /api/v3/agregados/6579/periodos/2024/variaveis/9324?localidades=N6%5B2504009%2C2507507%5D
```

- [API de Localidades do IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)
- [Metadados do agregado de população 6579](https://servicodados.ibge.gov.br/api/v3/agregados/6579/metadados)
- [Metadados do agregado de PIB 5938](https://servicodados.ibge.gov.br/api/v3/agregados/5938/metadados)

- [Série histórica do IPCA no IBGE](https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-ipca.html)
- [Meta Selic no SGS](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom)
- [Dólar venda diário no SGS](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario)

### Divisão das requisições e retomada

- Formar lotes por agregado, variável, ano e UF. Dentro da UF, ordenar os códigos N6 e consultar até 100 municípios por chamada, com uma chamada por vez e intervalo inicial de um segundo. São parâmetros operacionais configuráveis do Radar. Para as séries nacionais, formar lotes por fonte, série e janela de datas ou meses.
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
| `gold.painel_municipal_anual` | Uma linha por município e ano com observação. `codigo_ibge char(7)`, `ano smallint`, `municipio text`, `uf char(2)`, `populacao bigint` opcional, `pib_brl numeric` opcional, `vab_total_brl numeric` opcional, `vab_industria_brl numeric` opcional, `pib_per_capita_brl numeric` opcional, `atualizado_em timestamptz` | PK `(codigo_ibge,ano)`, FK para município. Índice em `(ano,uf)` para filtros |
| `silver.observacao_macro` | Um valor nacional por fonte, série e data de referência. `fonte text`, `serie text`, `referencia date`, `valor numeric` opcional, `status text`, `lote_id bigint` | PK `(fonte,serie,referencia)`, FK para lote. Para IPCA, usar o primeiro dia do mês como referência. |
| `gold.ranking_municipal` | Uma linha por município avaliado e execução. Código IBGE, situação de elegibilidade e motivo quando aplicável, valores brutos, cinco notas, score, posição, anos de referência e pesos aplicados | PK `(execucao_id,codigo_ibge)`, FKs para execução e município. Notas, score e posição são opcionais. |
| `gold.sinal_economico` | Uma linha por execução. Para cada indicador, valores e meses comparados, variação e classificação. Inclui o sinal consolidado. | PK e FK `execucao_id`. Valores e variações podem estar ausentes. |
| `gold.validacao_ranking` | Uma linha por execução e cenário. Parâmetros, posições das unidades atuais quando aplicáveis e interseção do Top 10 com a base nos cenários de sensibilidade | PK `(execucao_id,cenario)`, FK para execução. |

As duas unidades atuais são identificadas por códigos IBGE distintos em configuração do projeto, com indicação explícita de que são simuladas. Validar os códigos contra o cadastro da Paraíba e registrar a configuração efetiva junto à execução para reproduzir o ranking.

## Transformações

### Bronze → silver

1. Validar HTTP, formato JSON, variável, unidade, território e período. Preservar o corpo recebido mesmo se a validação falhar. Registrar a causa no lote e manter a execução pendente até corrigir a inconsistência.
2. Atualizar as dimensões a partir de uma coleta territorial completa. Preservar códigos históricos já conhecidos e marcar como inativos os ausentes do cadastro atual. Em cargas históricas, o catálogo atual delimita a descoberta inicial de códigos. Um código histórico confirmado pode ser incluído na dimensão antes de carregar suas observações.
3. Expandir os campos de série da resposta em uma linha por município, ano e indicador. Converter população para pessoas inteiras e multiplicar PIB e VAB por 1.000 para obter reais correntes, usando aritmética decimal. Validar valores não negativos e a integridade das chaves.
4. Representar valores especiais do IBGE ou ausências confirmadas com `valor=NULL` e status de ausência, mantendo o literal de origem quando existir. Preservar zeros publicados. Deduplicar valores idênticos pela chave natural e tratar valores conflitantes no mesmo lote como erro de validação.

### Silver → gold

1. Agrupar observações por município e ano, projetar população e PIB e VAB em colunas e anexar nome do município e sigla da UF.
2. Calcular `pib_per_capita_brl = pib_brl / populacao` apenas quando as duas séries têm dados no mesmo ano e a população é maior que zero. Exibir o resultado como cálculo do Radar, com a população estimada como denominador.
3. Publicar por `INSERT ... ON CONFLICT ... DO UPDATE`. Recalcular os pares município–ano impactados pelas observações e as linhas históricas afetadas por mudanças nas dimensões. Mostrar o ano de referência de cada série no Streamlit, mantendo o filtro de ano no histórico. Comparações temporais de PIB exibem valores nominais em reais correntes.

### Ranking municipal

1. Selecionar o ano mais recente publicado para a população e o ano mais recente com abertura industrial para a Paraíba. Usar os mesmos anos para todos os municípios. Medir crescimento acumulado em cinco anos, `100 × (pop_atual / pop_base − 1)`, com `pop_base > 0`. A janela de cinco anos é uma proposta técnica a validar.
2. Aplicar os filtros do PRD. A população mínima é 30.000 e os municípios das duas unidades atuais são excluídos. Assinalar dados faltantes separadamente e omitir do ranking municípios sem os insumos de algum critério. Usar os dados das duas unidades atuais como referência de semelhança, independentemente do filtro de população. Se faltar o perfil de uma unidade ou houver menos de dez municípios pontuáveis, registrar a falha e manter o último ranking válido.
3. Calcular os critérios a seguir. A participação industrial usa VAB total como denominador e exige denominador positivo. O VAB mede produção econômica. Contagem de fábricas, emprego, refeitórios e demanda por turno exigem verificação em campo.

| Critério | Medida | Peso |
| --- | --- | --- |
| Peso da indústria | `100 × VAB industrial / VAB total`, no mesmo ano | 30% |
| Tamanho da indústria | VAB industrial em reais correntes | 20% |
| Tamanho do mercado | População estimada | 20% |
| Crescimento | Variação acumulada da população em cinco anos | 15% |
| Semelhança | Proximidade do perfil das unidades atuais nos quatro critérios anteriores | 15% |

4. Para os quatro primeiros critérios, obter os extremos entre os elegíveis com dados completos e aplicar `100 × (valor − mínimo) / (máximo − mínimo)`. Quando máximo e mínimo coincidirem, atribuir 50. Projetar os perfis das duas unidades atuais na mesma escala e limitar cada coordenada ao intervalo de 0 a 100. A nota de semelhança é 100 menos a menor distância absoluta média às duas unidades nos quatro critérios normalizados. Na validação retroativa, excluir a própria unidade do cálculo da sua semelhança.
5. Somar as cinco notas multiplicadas por seus pesos. Ordenar pelo score sem arredondamento, depois pela maior nota de peso da indústria e, por fim, pelo código IBGE crescente. Exibir o PIB per capita como informação complementar.
6. Avaliar a sensibilidade nas 32 combinações em que cada peso recebe um multiplicador de 0,8 ou 1,2. Renormalizar a soma para 100% e registrar, por cenário, quantas cidades do Top 10 original permanecem. A meta é pelo menos sete em cada cenário. Na validação retroativa, incluir as duas unidades atuais, reaplicar a metodologia e registrar se ambas alcançam posição até `ceil(total_classificado / 3)`. Informar quando o filtro populacional ou a cobertura impedir o teste. As regras de normalização, semelhança, desempate e teste são propostas técnicas.

### Sinal econômico nacional

Usar o último mês fechado com dados disponíveis nos três indicadores e compará-lo ao mesmo mês do ano anterior. Para Selic, usar a última meta publicada até o fim de cada mês. Para o dólar, usar a média das cotações diárias de venda de cada mês. Para o IPCA, comparar as taxas acumuladas em 12 meses de cada mês selecionado. Queda de cada indicador é favorável, igualdade é neutra e alta é desfavorável. Exibir os períodos, valores e variações, em pontos percentuais para Selic e IPCA e em R$/US$ para o dólar. Exigir histórico suficiente para as duas referências. Se faltar insumo, mostrar “dados insuficientes” com o motivo. Quando as fontes tiverem calendários diferentes, informar o último mês disponível de cada indicador e o mês comum usado na comparação.

- Dois ou três indicadores favoráveis → “favorável para expandir”.
- Um indicador favorável → “cautela”.
- Zero indicadores favoráveis → “esperar”.

O sinal é comum a todas as cidades e fica fora do score. Exibir a leitura de juros para crédito, IPCA geral como contexto para custos e câmbio para equipamentos importados. As janelas de comparação e agregações propostas devem ser validadas com o decisor.

## Carga inicial, atualização e reprocessamento

- **Inicial** — atualizar UF e município e consultar metadados e períodos das séries municipais da Paraíba. Incluir o histórico necessário aos cinco anos de crescimento, ao último ano com abertura industrial e à comparação do cenário nacional. Para cada série municipal, carregar os anos disponíveis no intervalo configurado e as referências adicionais exigidas pelo ranking. Para o sinal, carregar pelo menos 13 meses fechados e a última meta Selic anterior ao início da janela, caso necessária. Um ano pode ter dados de apenas uma série.
- **Incremental** — o n8n verifica as publicações uma vez por semana, com fuso `America/Sao_Paulo`. Processar períodos publicados ainda sem carga completa e consultar novamente os dois últimos períodos publicados de cada série para capturar revisões. Para o sinal, coletar novamente as observações nacionais dos últimos 13 meses fechados. Permitir reprocessar explicitamente períodos mais antigos.
- **Publicação** — marcar cada lote validado conforme chega à bronze. Quando todos os lotes obrigatórios estiverem validados, publicar os upserts de silver e gold em uma transação. Se a execução falhar, manter a gold anterior disponível, preservar os lotes já coletados e retomar pelo ID da execução. Usar um bloqueio de publicação no PostgreSQL para impedir que duas cargas concorrentes publiquem visões sobrepostas.
- **Operação** — o n8n aciona a CLI por SSH em um host com a aplicação instalada e registra ID, duração e status. O processo retorna código diferente de zero em caso de falha. O JSON exportado ficará em `n8n/`, com credenciais configuradas na instância.

## Stack e execução

Python 3.12, requests, pandas, SQLAlchemy, psycopg2, python-dotenv, PostgreSQL e Streamlit. O n8n é necessário para a execução agendada. O plano de arquivos é:

| Caminho | Responsabilidade |
|---|---|
| `src/ingestao/` | Clientes IBGE e Banco Central, planejamento de lotes, persistência bronze e CLI |
| `src/transformacao/` | DDL em `schema.sql`, validações de silver, cálculo do ranking e do sinal e publicação de gold |
| `src/app/app.py` | Consulta da gold, ranking, cenário e histórico |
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
python -m src.ingestao --modo inicial --ano-inicio 2018 --ano-fim 2026
python -m src.ingestao --modo incremental
python -m src.ingestao --retomar ID_DA_EXECUCAO
python -m streamlit run src/app/app.py
```

Os anos da CLI são ilustrativos. Os períodos efetivamente coletados seguem os catálogos e a cobertura dos indicadores.

## Dashboard e critérios de aceite

- Abrir com o Top 3 e os critérios que mais contribuíram para cada posição. O decisor deve identificar os três municípios e o motivo em até 30 segundos.
- Exibir Top 10, score de 0 a 100 e as cinco notas para todas as cidades. Incluir valores brutos, pesos, anos de referência, fonte e série histórica, com ordenação por participação industrial, VAB industrial, crescimento e semelhança. Mostrar a cobertura, os motivos de exclusão e o resultado dos testes de robustez.
- Mostrar o sinal ao lado da recomendação, com a leitura de cada indicador. Evidenciar a idade dos dados industriais e sinalizar distritos novos como oportunidades a acompanhar. A visita de campo confirma a presença de refeitórios e o movimento nos três turnos.
- Verificar atualização semanal sem intervenção, execução com cobertura parcial, retomada após falha, reexecução sem duplicatas, ausência de dados e estabilidade do ranking. Conferir que o painel expõe a última publicação válida e o status da atualização.
- Entregar até 20/12/2026 o dashboard publicado, a documentação do projeto e a apresentação executiva de até seis slides. Validar com o dono as unidades simuladas, ticket, turnos, pesos e regras antes da apresentação.

A meta de negócio após a abertura é atingir no sexto mês pelo menos 80% do faturamento médio das unidades atuais, com movimento nas três refeições. A medição é posterior ao desafio.
