# indicadores-municipais-gold Specification

## Purpose

Disponibilizar indicadores municipais históricos e correntes com unidades, referência temporal e proveniência das observações.

## Requirements

### Requirement: IM1 Histórico anual e PIB per capita

O painel anual SHALL reunir, por código IBGE e ano com observação, população em pessoas, PIB e VAB em reais correntes e PIB per capita em reais por pessoa. O PIB per capita SHALL usar PIB e população estimada positiva do mesmo município e ano.

#### Scenario: Mesmo ano e valores normalizados

- **WHEN** a Silver contém PIB de R$ 240 milhões e população de 40 mil no mesmo município e ano
- **THEN** o PIB per capita desse par é R$ 6 mil por pessoa e registra a origem de ambas as medidas

#### Scenario: Medidas com referências diferentes

- **WHEN** o PIB corrente é de 2023 e o último par com população positiva é de 2021
- **THEN** o painel anual preserva os valores nos respectivos anos e a visão corrente identifica PIB em 2023 e PIB per capita em 2021

### Requirement: IM2 Indicadores correntes e recorte

A Gold SHALL disponibilizar uma linha por município ativo da PB, mesmo sem perfil pontuável, com população, PIB, PIB per capita e crescimento, nome, UF e região. Cada medida SHALL expor unidade, estado, referências e linhagem. O histórico SHALL preservar códigos históricos existentes.

#### Scenario: Crescimento com janela exata

- **WHEN** o ano publicado mais recente é T, com 40 mil pessoas, e T − 5 registra 32 mil
- **THEN** o crescimento é 25% com as duas referências
- **AND** a ausência ou o valor zero na base torna o crescimento indisponível, mesmo se houver população em T − 4

#### Scenario: Ausência e zero

- **WHEN** uma medida bruta tem zero observado e outra tem ausência confirmada ou falta de cobertura
- **THEN** o zero permanece numérico e a medida ausente fica nula com diagnóstico correspondente

### Requirement: IM3 Indicadores industriais comparáveis

A participação industrial SHALL ser 100 vezes o VAB industrial dividido pelo VAB total do mesmo município e ano, com denominador positivo. A Gold SHALL disponibilizar os VABs de origem, ano, participação e estado correspondente nas saídas históricas ou de avaliação segundo seus grãos.

#### Scenario: VAB zero ou participação inconsistente

- **WHEN** o VAB total é 80 e o industrial é 0, 20 ou 81 na mesma unidade
- **THEN** os dois primeiros casos produzem 0% e 25%
- **AND** o terceiro registra inconsistência na chave municipal e anual e impede o uso no ranking
