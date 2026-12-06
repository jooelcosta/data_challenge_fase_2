# Exploração das APIs

Sondagens em 02/12/2026. João Pessoa (2507507) e Campina Grande (2504009) constam na seção Paraíba do [cadastro oficial de códigos do IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php). Os códigos foram fixados antes da execução do ranking.

| Série | Consulta prevista e unidade | Evidência e limite |
|---|---|---|
| Cadastro municipal | Localidades v1, `/estados/25/municipios`, códigos IBGE de sete dígitos | Os dois códigos foram confirmados no cadastro publicado. A rota retornou HTTP 200, 223 registros e os dois pares de nome e código. [Documentação](https://servicodados.ibge.gov.br/api/docs/localidades) |
| População | Agregados v3, `6579/9324`, N6, anual, pessoas | Tabela identificada no plano oficial e no enunciado. O catálogo retornou 22 anos de 2001 a 2026, com lacunas. A amostra de 2019, 2021, 2024, 2025 e 2026 retornou 223 valores numéricos em cada ano. As estimativas incorporam mudanças territoriais e metodológicas. [IBGE, estimativas](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html) |
| PIB e VAB | `5938/37` para PIB, N6, anual, mil reais correntes. VAB total e industrial no mesmo agregado, 498 para VAB total e 517 para VAB industrial | O IBGE confirma a ausência de abertura setorial em 2022–2023. A publicação oferece abertura histórica até 2021. O catálogo lista 2002–2023. Na PB, o PIB retornou 223 valores em cada ano de 2021–2023. Os dois VABs retornaram 223 valores em 2021 e zero valores numéricos em 2022–2023. [IBGE, PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?c=1500701&t=series-historicas) |
| IPCA | `7060/63`, N1 Brasil, mês AAAAMM, variação em %. classificação 315 e categoria 7169 para índice geral | A consulta nacional retornou 24 meses numéricos consecutivos (nov/2024 a out/2026) para 63 e para 2265 (acumulado oficial em 12 meses). A composição de taxas mensais publicadas pode diferir do acumulado oficial por arredondamento. [API de agregados](https://servicodados.ibge.gov.br/api/docs/agregados?versao=3) |
| Meta Selic | SGS 432, diária, % a.a. | Catálogo oficial confirma a série diária e a janela máxima de dez anos em consultas por datas. Retornou 31 registros em out/2025 e 61 entre out e nov/2026, com as datas extremas esperadas. [BCB, SGS 432](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom) |
| Dólar | SGS 10813, diária, compra, R$/US$ no recorte atual | Catálogo oficial confirma compra e unidade moeda corrente por dólar. Retornou 23 cotações em out/2025 e 40 na janela de out a nov/2026. [BCB, SGS 10813](https://dadosabertos.bcb.gov.br/en_AU/dataset/10813-taxa-de-cambio---livre---dolar-americano-compra) |

## Execução e cobertura

A execução final de `.venv/bin/python exploration/probe.py` encerrou com código zero. As 15 consultas HTTP retornaram 200 e o script produziu um resumo adicional de interseção. O [log final](../exploration/api_probe.jsonl) registra URLs, contagens e SHA-256 dos corpos recebidos. O [log da primeira tentativa](../exploration/api_probe_sandbox.jsonl) registra a restrição DNS do sandbox e o [log preliminar HTTP](../exploration/api_probe_initial.jsonl) guarda a leitura inicial dos metadados. Os logs são resumos e hashes, sem cópia integral dos corpos.

- Chaves municipais cruzadas entre população 2026 e 2021 e VAB total e industrial 2021. Resultado de 223 perfis completos, incluindo as duas referências, e 17 candidatos pontuáveis após piso populacional e exclusão das referências. A sondagem não calculou notas ou posições.
- Outubro de 2026 é o último mês disponível de IPCA no catálogo consultado. Os 24 meses de IPCA permitem montar os acumulados de outubro de 2026 e de outubro de 2025. As duas janelas SGS incluem os meses de comparação. O número esperado de sessões cambiais por mês ainda não foi validado.
- Os metadados mostraram que 514 é uma participação da agropecuária em porcentagem. A sondagem final usou 517, confirmado como VAB industrial em mil reais.

## Política derivada

O recorte inicial observado suporta população atual 2026, base 2021 e VAB 2021. Descobrir referências dinamicamente em cargas futuras. Se o ano exato da base de cinco anos não estiver disponível, declarar crescimento indisponível em vez de misturar períodos ou substituir o ano. Exibir os anos usados e a idade dos dados. Para a cotação, agregar os dias válidos de uma janela de mês fechado consultada com sucesso. Expor quantidade e datas extremas por mês e manter falhas de transporte pendentes. O resultado observado não prova completude em relação a um calendário oficial de negociação.
