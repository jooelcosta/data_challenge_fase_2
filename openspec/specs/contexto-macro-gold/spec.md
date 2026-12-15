# contexto-macro-gold Specification

## Purpose

Servir a evolução histórica mensal e o sinal nacional de momento econômico para apoiar a decisão de expansão.

## Requirements

### Requirement: CM1 Série mensal nacional

A Gold SHALL publicar uma linha por mês fechado de referência no intervalo disponível, identificado pelo primeiro dia, com meta Selic SGS 432 em % a.a., média do dólar compra SGS 10813 em R$/US$ e IPCA geral IBGE 7060/63 em %. Cada indicador SHALL expor série, unidade, cobertura, estado e proveniência.

#### Scenario: Fechamento e meta vigente

- **WHEN** o calendário de America/Sao_Paulo ainda está no mês corrente e a última meta válida de um mês fechado foi divulgada antes do mês
- **THEN** o mês corrente fica fora da seleção e a Selic do mês fechado usa a última meta conhecida até o seu fim, com data de origem

#### Scenario: Cotações sobre a janela integral

- **WHEN** a consulta oficial cobre todo o mês fechado e há duas cotações válidas de 5 e 6
- **THEN** o câmbio mensal é 5,5, a contagem é dois e as datas extremas observadas ficam disponíveis
- **AND** dias sem cotação ficam sem imputação e a cobertura de sessões esperadas permanece sem validação enquanto faltar calendário aplicável

#### Scenario: Janela parcial ou lacuna mensal

- **WHEN** a janela consultada cobre apenas parte do mês ou falta evidência de cotação no mês
- **THEN** a cobertura é registrada e a taxa mensal fica indisponível para o sinal

### Requirement: CM2 IPCA composto e seleção temporal

A Gold SHALL calcular o IPCA acumulado pela composição de 12 taxas mensais consecutivas, incluindo o mês de referência. O sinal SHALL selecionar o último mês comum fechado que tenha insumos válidos para os três indicadores nele e no mesmo mês do ano anterior.

#### Scenario: Composição e ausência de taxa

- **WHEN** as 12 taxas são dez zeros, 1% e 2%
- **THEN** o acumulado é 3,02%
- **AND** uma taxa ausente na janela deixa o acumulado indisponível

#### Scenario: Calendários distintos

- **WHEN** a última referência disponível difere entre séries
- **THEN** o sinal informa essas referências e o último par anual completo
- **AND** se nenhum par satisfizer os requisitos, publica o estado “dados insuficientes” com os motivos

### Requirement: CM3 Classificação econômica independente

O sinal SHALL registrar valores dos meses comparados, variações (p.p. para Selic e IPCA e R$/US$ para câmbio) e classificação de cada indicador. Queda SHALL ser favorável, igualdade neutra e alta desfavorável. A contagem de favoráveis SHALL determinar o sinal sem alimentar o ranking municipal.

#### Scenario: Regra do PRD seção 5

- **WHEN** há dois ou três, um ou zero indicadores favoráveis entre as três comparações válidas
- **THEN** o sinal é, respectivamente, “favorável para expandir”, “cautela” ou “esperar”
- **AND** mudanças apenas nas séries macro não mudam as notas, os pesos, os scores ou as posições do ranking
