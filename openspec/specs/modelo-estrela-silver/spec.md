# modelo-estrela-silver Specification

## Purpose

Converter lotes oficiais aceitos em dimensões e fatos municipais e nacionais com unidades, referências temporais e proveniência verificáveis.

## Requirements

### Requirement: Entrada oficial e acesso restrito

A Silver SHALL ler exclusivamente `bronze.execucao_oficial` e `bronze.lote_oficial` e publicar dados de execuções `aceita` e lotes `aceito`. Seu papel SHALL ter acesso às views e SHALL estar impedido de ler tabelas brutas, inclusive por herança, troca para papel acessível ou concessões a `PUBLIC`.

#### Scenario: Seleção de execuções

- **WHEN** o operador solicita um ID simulado, sem classificação, desconhecido ou pendente
- **THEN** a carga falha sem publicar alterações na Silver

#### Scenario: Papel operacional

- **WHEN** a conexão usa o papel operacional Silver
- **THEN** as consultas às duas views são permitidas e a leitura direta de ambas as tabelas brutas é negada

### Requirement: Validação de lote e proveniência municipal

A Silver SHALL verificar HTTP, JSON, rota, parâmetros, identidade e unidade da série, território, período e catálogo aceito aplicável. Cada fato SHALL referenciar o lote que comprova seu valor ou ausência. Erros SHALL identificar a execução e o lote e bloquear a publicação, preservando a evidência Bronze.

#### Scenario: Divisão por volume

- **WHEN** um lote pai aceito foi concluído por subdivisão
- **THEN** a Silver atribui as observações aos descendentes aceitos que forneceram os dados e valida a cobertura das partições

#### Scenario: Checagem individual

- **WHEN** um lote aceito contém valores de parte dos municípios e filhos aceitos comprovam os demais
- **THEN** os valores presentes mantêm a referência ao pai e os valores ou ausências confirmadas dos municípios checados referenciam o respectivo filho

#### Scenario: Duplicatas idênticas

- **WHEN** existem duplicatas idênticas para a mesma chave na execução, com evidências válidas
- **THEN** a Silver consolida a observação com proveniência determinística

#### Scenario: Valores conflitantes

- **WHEN** evidências da mesma execução divergem para a mesma chave ou falta evidência obrigatória
- **THEN** a carga registra o diagnóstico e falha sem publicar

### Requirement: Dimensões conformadas

A Silver SHALL manter região, UF, município, calendário e indicador com as chaves e relacionamentos do SPEC. Códigos oficiais SHALL permanecer textuais. A inativação municipal SHALL ocorrer somente com base em cadastro territorial completo válido.

#### Scenario: Município ausente em cadastro atualizado

- **WHEN** um código conhecido deixa de constar de um cadastro estadual completo mais recente
- **THEN** a dimensão marca o município como inativo e os fatos históricos continuam referenciáveis

### Requirement: Normalização municipal

A Silver SHALL publicar uma observação por agregado, variável, município e ano. População SHALL representar pessoas inteiras e PIB e VAB SHALL ser convertidos de mil reais para reais correntes com precisão decimal. A referência anual SHALL ser 1º de janeiro.

#### Scenario: Zero, marcadores e períodos não publicados

- **WHEN** a origem publica `"0"`, `"-"` ou `"..."`
- **THEN** o zero é observado e os marcadores geram nulo com estado `ausente_origem`, preservando cada literal
- **AND** períodos sem evidência publicada ou ausência confirmada não geram observação

### Requirement: Normalização nacional

A Silver SHALL publicar meta Selic SGS 432 em % a.a. e dólar compra SGS 10813 em R$/US$ na data diária, e IPCA IBGE 7060/63 em % no primeiro dia do mês. Cada fato SHALL guardar valor decimal ou ausência comprovada, estado, literal e lote, com chave por fonte, série e data.

#### Scenario: IPCA geral do Brasil

- **WHEN** o retorno mensal tem N1 código 1, classificação 315 categoria 7169 e valor `"-0.20"` para o período solicitado
- **THEN** a Silver publica -0,20 como valor observado e guarda o literal recebido

#### Scenario: Janela do SGS

- **WHEN** o BCB retorna datas válidas dentro da janela solicitada com dias sem cotação
- **THEN** somente as datas retornadas geram fatos e as cotações preservam a precisão original

### Requirement: Carga atômica e reprocessável

A Silver SHALL expor uma CLI por IDs Bronze e publicar dimensões e fatos em uma transação serializada. Reaplicar os mesmos insumos SHALL produzir o mesmo estado corrente. Revisões mais recentes SHALL prevalecer por chave e ausências SHALL substituir valores apenas quando comprovadas.

#### Scenario: Reprocessamento após revisão

- **WHEN** uma execução antiga é reaplicada após a publicação de uma revisão mais recente
- **THEN** a chave revisada mantém o valor ou ausência da revisão e a carga antiga ainda pode preencher chaves inéditas

#### Scenario: Falha e rastreabilidade

- **WHEN** a validação ou a escrita falha
- **THEN** a CLI informa estado e IDs, retorna código diferente de zero e preserva a Silver corrente
- **AND** cargas bem-sucedidas registram IDs de entrada, lotes efetivamente usados e versão do normalizador
