# Proposal

## Why

A Bronze validada preserva os retornos oficiais, incluindo marcadores de ausência, mas ainda falta o modelo consultável com as chaves, unidades e referências que o Radar exige. A Silver transforma esses lotes em dimensões e fatos rastreáveis para os futuros indicadores municipais e nacionais.

## What Changes

- Ler execuções oficiais aceitas no PostgreSQL e homologar o papel da Silver com leitura limitada às duas views oficiais da Bronze.
- Carregar região, UF, municípios da Paraíba, calendário e catálogo de indicadores. Normalizar população, PIB, VAB total, VAB industrial, IPCA, meta Selic e dólar compra na granularidade original.
- Preservar o literal, o estado e o lote de origem de cada observação, incluindo ausências confirmadas, e registrar a versão do normalizador.
- Oferecer uma CLI para carga por IDs Bronze, com validação, diagnóstico por lote e atualização atômica e reprocessável da Silver.

## Capabilities

### New Capabilities

- `modelo-estrela-silver` — normalização e carga auditável das dimensões e fatos oficiais do Radar.

### Modified Capabilities

## Impact

A implementação acrescentará transformação e CLI em `src/transformacao/`, DDL e permissões PostgreSQL, testes e evidências de validação. A change cobre a publicação da Silver. Agregações mensais, ranking, sinal econômico, Gold, painel e agendamento pertencem a etapas posteriores.
