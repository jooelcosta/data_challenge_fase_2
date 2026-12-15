# Contratos de dados

Complementa o [SPEC](../spec.md). Os tipos abaixo são PostgreSQL e orientam o futuro DDL. Campos de identidade, referência e auditoria são obrigatórios. Medidas ficam nulas somente quando o estado correspondente explica a ausência.

## Bronze e silver

### Entrada obrigatória da Silver

A Silver deve ler execuções e lotes exclusivamente por
`bronze.execucao_oficial` e `bronze.lote_oficial`, respectivamente. Para
publicação, deve selecionar somente execuções e lotes aceitos e conservar
os IDs de proveniência. Em um lote dividido, os dados vêm das respostas dos
descendentes aceitos. Em uma checagem individual, conservar também a
evidência de ausência ou o retorno válido do filho.

O papel de serviço da Silver deve receber `USAGE` no schema `bronze` e
`SELECT` nas duas views oficiais. O papel deve ter acesso de leitura às
tabelas brutas bloqueado, inclusive por herança e concessões a `PUBLIC`.
O provisionamento e o teste desse papel são entregáveis da futura Silver.


| Entidade | Identidade e tipo | Invariantes |
|---|---|---|
| Execução e lote bronze | `execucao.id uuid`, `lote.id bigint`, único por execução e chave canônica | Chave deriva de fonte, rota e parâmetros normalizados. Cada lote registra fonte, parâmetros `jsonb`, HTTP e coleta `timestamptz`. A resposta integral válida fica em `jsonb` e o texto original é preservado. Uma revisão usa uma nova execução. Um lote aceito permanece imutável |
| Geografia silver | Região `char(1)`, UF `char(2)`, município `char(7)` | Chaves e FKs segundo o SPEC. Somente códigos oficiais, sem converter para números. Município conhecido continua referenciável quando inativo |
| Calendário silver | Data `date` | Chave diária. Primeiro dia do mês ou ano como chave representativa para grãos mensal e anual. Esse dia não é a data de publicação da série |
| Fato municipal silver | Série IBGE, município e ano. Valor `numeric` | População integral em pessoas. PIB e VAB em reais correntes após multiplicar por 1.000. Estado, literal de origem e FK do lote acompanham a observação |
| Fato macro silver | `(fonte text, serie text, referencia date)`. Valor `numeric` | Selic e câmbio usam data diária. IPCA usa o primeiro dia do mês. Série identifica unidade e periodicidade. Guardar lote, literal de origem e estado. Preservar valores negativos válidos, como variações mensais negativas do IPCA |

Estados de observação: `observado` exige número válido, inclusive zero. `ausente_origem` exige nulo e evidência, como marcador publicado ou confirmação de ausência. Período ainda não publicado é estado de cobertura, sem observação inventada. Resposta inválida, conflito no lote e falha de transporte são estados operacionais e impedem validar o lote. Duplicatas idênticas convergem pela chave natural. Uma ausência revisada substitui o valor corrente somente quando confirmada. Preservar a proveniência da versão anterior na publicação que a utilizou.

### Evidências auxiliares Silver

`silver.evidencia(lote_id bigint)` identifica lote Bronze oficial aceito em execução aceita. Guarda o UUID Bronze, rota, parâmetros, lote pai opcional, SHA-256 do corpo quando disponível, catálogo de períodos e, para SGS, intervalo consultado e quantidade de observações devolvidas, inclusive zero. A precedência operacional ordena os catálogos quando há revisão. `silver.cadastro_evidencia` vincula o lote municipal ao lote de UFs. `silver.dependencia_evidencia` vincula execução Bronze e rota ao lote oficial validado pelo normalizador. A CLI Silver pode repovoar essas tabelas a partir das execuções existentes.

## Gold

| Saída | Chave e campos | Regra |
|---|---|---|
| `painel_municipal_anual` | `(codigo_ibge char(7), ano smallint)`. População `bigint`, PIB, VABs e PIB per capita `numeric`, nome `text`, UF `char(2)`, atualização `timestamptz` | Medidas opcionais. PIB per capita depende de PIB e população positiva do mesmo ano |
| `indicadores_municipio` | `codigo_ibge char(7)`, nome `text`, UF `char(2)`, região `char(1)`. População `bigint`, PIB, PIB per capita e crescimento `numeric`. Anos de referência `smallint` por medida e dois anos para crescimento. Estado `text` por medida | Uma linha por município do recorte. Medidas e seus anos podem ser nulos quando indisponíveis. Para o PIB per capita, divulgar o ano comum da observação usada |
| `ranking_expansao` | `(execucao_id uuid,codigo_ibge char(7))`. População `bigint`, participação e VAB industrial e crescimento `numeric`, três anos de referência `smallint`, cinco notas e score `numeric`, posição `integer`, pesos efetivos `jsonb`, elegibilidade e motivo `text` | Uma linha por avaliado. Score, notas e posição nulos para não pontuáveis. Posição única dentro da execução entre os classificados. Ordenar valores sem arredondamento de exibição |
| `contexto_macro` | `mes date`. Selic fim de mês, câmbio médio e IPCA mensal `numeric`. Identificadores de série e estados `text`, quantidade de cotações `integer`, primeira e última datas `date` | Medidas e datas podem ser nulas. Referência mensal é o primeiro dia e a média usa cotações válidas da série especificada |
| `sinal_economico` | `execucao_id uuid`. Meses comparados `date`, valores e diferenças por indicador `numeric`, classificações, sinal consolidado e motivo `text` | Valores e meses podem ser nulos se insuficientes. Diferença de taxas em pontos percentuais e de câmbio em R$/US$ |
| `validacao_ranking` | `(execucao_id uuid,cenario text)`. Pesos e posições das unidades `jsonb`, interseção Top 10 `integer`, resultado e motivo `text` | Interseção de 0 a 10 nos cenários de sensibilidade. Posições só para retroativo aplicável |

Publicação usa uma transação para atualizar as tabelas correntes e o identificador da última versão válida. As saídas por execução retêm a história. O dashboard lê as saídas da mesma publicação sob uma visão consistente. O [registro de linhagem](data_lineage.md) detalha como reconstruir os insumos.

### Controle e representação

- `gold.publicacao(id uuid)` guarda `carga_silver_id` como FK de promoção, `hash_insumos`, horário de publicação e manifesto. O manifesto associa os lotes às cargas Silver disponíveis e registra configurações, versões, referências, calibragem, fatos, dimensões e dependências.
- `gold.ativa` contém uma única linha com FK para a publicação ativa. O `execucao_id` das tabelas de ranking, sinal e validação referencia `gold.publicacao.id`.
- `gold.tentativa(id uuid)` registra os UUIDs Bronze solicitados, estado, horário, erro sanitizado e, em caso de sucesso ou de operação sem novidade, FKs para a carga Silver e para a publicação Gold. As saídas correntes são atualizadas no mesmo commit.
- `medidas` contém unidade, ano, ano-base quando aplicável, estado e IDs de lote. `gold.contexto_macro` contém as referências e lotes das janelas cambiais, das 12 taxas de IPCA e da meta Selic vigente. `gold.sinal_economico` preserva em colunas `numeric` os valores anterior, atual e da variação de cada série, mais suas tendências e os estados de lacuna.
- Valores racionais usados na ordenação permanecem exatos durante o cálculo. Os campos numéricos persistidos usam pelo menos 60 dígitos significativos na conversão de quocientes para decimal. Os valores numéricos nos detalhes JSON são serializados como texto decimal e os insumos numéricos do manifesto como fração canônica. Os horários operacionais e os UUIDs de tentativa e carga ficam fora do hash. O último mês em que há intervalo fechado disponível representa a referência temporal servida.
