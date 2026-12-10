# ingestao-bronze Specification

## Purpose

Coletar os insumos oficiais do Radar de Expansão e preservar cada lote aceito com proveniência suficiente para auditoria e reprocessamento.

## Requirements

### Requirement: Execução local da ingestão

A ingestão SHALL oferecer uma CLI para carga inicial, incremental, revisão explícita e retomada por ID, com conexão PostgreSQL configurada por `DB_URL`. A CLI SHALL informar o ID e o estado da execução e retornar código diferente de zero em caso de falha ou pendência obrigatória.

#### Scenario: Configuração de conexão ausente

- **WHEN** a CLI é executada sem `DB_URL`
- **THEN** ela encerra com erro de configuração antes de consultar as fontes, sem imprimir credenciais

#### Scenario: Conexão PostgreSQL local e gerenciada

- **WHEN** a CLI recebe `DB_URL` para PostgreSQL local ou Supabase por conexão direta ou Session Pooler, com TLS no Supabase
- **THEN** usa o mesmo esquema bronze e mantém a URL e as credenciais fora dos logs e do repositório

### Requirement: Coleta municipal oficial

A ingestão SHALL consultar UFs e municípios da Paraíba no IBGE Localidades e coletar, para o cadastro oficial da UF 25, população `6579/9324`, PIB `5938/37`, VAB total `5938/498` e VAB industrial `5938/517`, usando N6 e verificando variável, unidade e nível territorial contra os metadados do agregado.

#### Scenario: Seleção das variáveis econômicas

- **WHEN** o coletor planeja as requisições de VAB
- **THEN** solicita 498 para o total e 517 para indústria, em mil reais na origem

### Requirement: Coleta nacional oficial

A ingestão SHALL coletar IPCA geral mensal `7060/63` para `N1[1]` com `315[7169]`, meta Selic diária SGS 432 e dólar compra diário SGS 10813. Para o SGS, SHALL enviar `formato=json` e limites de data no formato `DD/MM/AAAA` em janelas de até dez anos.

#### Scenario: Identidade da resposta do IPCA

- **WHEN** a resposta do IPCA traz outra categoria, território, variável ou mês
- **THEN** a resposta fica armazenada e o lote fica pendente com diagnóstico

### Requirement: Descoberta das referências

A ingestão SHALL redescobrir períodos publicados no IBGE e verificar cobertura por série. A carga inicial SHALL incluir os períodos publicados no intervalo configurado e as referências adicionais necessárias ao ranking e à comparação nacional, preservando a granularidade de origem.

#### Scenario: PIB publicado sem abertura setorial

- **WHEN** o agregado 5938 lista 2022 e 2023 e ambas as séries de VAB retornam ausências setoriais
- **THEN** a carga preserva os marcadores, coleta o PIB publicado e verifica os anos anteriores para identificar o último ano com os dois VABs para a Paraíba

#### Scenario: Ano-base populacional indisponível

- **WHEN** o catálogo passa a publicar um novo período de população sem o ano exato de cinco anos antes
- **THEN** a ingestão coleta os períodos aplicáveis e registra a indisponibilidade da referência exata sem substituí-la

#### Scenario: Janela nacional para os meses comparados

- **WHEN** a carga planeja os insumos para um mês fechado e o mesmo mês do ano anterior
- **THEN** busca 24 meses consecutivos de IPCA, as janelas integrais de cotações dos meses comparados e as observações para localizar a última meta Selic até o fim de cada mês, incluindo a anterior à janela quando necessária

#### Scenario: Referência nacional mais recente sem cobertura

- **WHEN** há evidência válida da fonte de que faltam insumos para o mês fechado candidato ou para sua comparação
- **THEN** a carga registra a lacuna e verifica referências anteriores para encontrar o último mês comum com cobertura suficiente
- **AND** uma falha de transporte ou resposta inválida mantém a verificação pendente

### Requirement: Divisão dos lotes

A ingestão SHALL ordenar os códigos N6 por UF e agrupar as chamadas municipais por agregado, variável e ano, com limite inicial de 100 municípios. SHALL executar uma chamada por vez com intervalo inicial de um segundo. Os lotes nacionais SHALL ser identificados por fonte, série e janela.

#### Scenario: Cadastro estadual com 223 municípios

- **WHEN** uma variável municipal é consultada para um ano com 223 códigos no cadastro
- **THEN** o planejamento padrão gera lotes de 100, 100 e 23 códigos, sem sobreposição

### Requirement: Preservação e proveniência

A ingestão SHALL registrar execuções e requisições em `bronze.execucao` e `bronze.lote`. Cada lote SHALL conter fonte, rota, parâmetros, chave canônica e estado, com tentativas, status HTTP, instante de coleta, corpo original, JSON integral quando válido e diagnóstico conforme o resultado. Respostas deverão permanecer sem transformação.

#### Scenario: Marcadores e zeros publicados

- **WHEN** a fonte retorna `"0"`, `"-"` e `"..."` no mesmo lote
- **THEN** o texto original e o JSON integral preservam os três literais. O zero indica valor publicado e os marcadores indicam ausência na origem

#### Scenario: Corpo inválido ou ausência de resposta

- **WHEN** a fonte retorna corpo inválido, ou ocorre falha de transporte
- **THEN** o lote fica pendente com a causa e preserva o corpo e o status HTTP quando recebidos

#### Scenario: Tentativas sucessivas no mesmo lote

- **WHEN** um lote ainda pendente recebe outra resposta HTTP
- **THEN** guarda o corpo e os metadados dessa resposta, mantém a contagem acumulada de tentativas e congela o registro após o aceite

### Requirement: Validação da cobertura do lote

A ingestão SHALL conferir formato, identidade, período e território antes de aceitar o lote. Códigos omitidos nos resultados municipais SHALL passar por checagem individual. Chaves com valores conflitantes, respostas inválidas e falhas de transporte SHALL impedir o aceite até resolução.

#### Scenario: Município não retornado no lote estadual

- **WHEN** um código esperado não aparece na resposta em lote
- **THEN** a carga persiste a checagem individual e só classifica a ausência como confirmada quando houver evidência válida da fonte

### Requirement: Recuperação de falhas

A ingestão SHALL respeitar `Retry-After` em HTTP 429 quando disponível e usar espera exponencial com jitter em timeout ou 5xx, com até cinco tentativas por ciclo. SHALL dividir lotes municipais em filhos persistidos quando houver limitação de volume ou URL, ou timeout persistente sensível ao volume.

#### Scenario: Falha persistente em um único município

- **WHEN** um lote reduzido a um município ainda falha após as tentativas aplicáveis
- **THEN** a ingestão registra a falha e deixa o lote disponível para retomada

#### Scenario: Erro de parâmetro

- **WHEN** a fonte rejeita um parâmetro da requisição
- **THEN** a ingestão registra o diagnóstico e encerra as tentativas automáticas desse lote

### Requirement: Retomada e revisão rastreáveis

A retomada SHALL reutilizar o ID da execução e processar apenas o trabalho pendente ou com falha, sem duplicar ou sobrescrever lotes aceitos. O modo incremental SHALL carregar períodos publicados sem carga completa e reler os dois últimos períodos publicados de cada série municipal e a janela nacional necessária. Revisões SHALL gravar os resultados em uma nova execução.

#### Scenario: Retomada após sucesso parcial

- **WHEN** uma execução é retomada após aceitar um lote e falhar em outro
- **THEN** reutiliza o primeiro lote e reprocessa o segundo sem duplicar a chave canônica na execução

#### Scenario: Revisão de um período antigo

- **WHEN** o operador solicita nova leitura de um período municipal, mês de IPCA ou janela do SGS já aceitos
- **THEN** a ingestão grava a nova coleta em outro ID de execução e mantém o lote aceito anterior acessível


### Requirement: Contrato oficial de leitura para Silver

A Silver SHALL consumir execuções e lotes exclusivamente pelas views
`bronze.execucao_oficial` e `bronze.lote_oficial`. A publicação SHALL usar
execuções e lotes aceitos e preservar a proveniência. O papel leitor SHALL
ter `USAGE` no schema `bronze` e `SELECT` nas views e SHALL permanecer sem
acesso às tabelas brutas da Bronze.

#### Scenario: Evidência de integração simulada preservada

- **WHEN** uma execução é simulada ou sua origem está sem classificação
- **THEN** sua evidência permanece auditável nas tabelas brutas e fica fora das views oficiais, do histórico incremental e da retomada oficial
