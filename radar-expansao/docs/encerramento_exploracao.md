# Encerramento da exploração inicial

**06/12/2026.** A exploração inicial foi encerrada com autorização do usuário. O [parecer original](validacao_exploracao.md) foi preservado como registro dos problemas encontrados na primeira revisão. O PRD também foi preservado. Ambos mantiveram os mesmos hashes antes e depois das correções.

## Correções e evidências

- O [notebook](../exploration/conferencia_dados.ipynb) passou a consultar VAB total pela variável 498 do agregado 5938. A consulta retornou HTTP 200 e confirmou 100 pares válidos de VAB total e industrial em cinco municípios, de 2002 a 2021. O resumo apresentou dez valores ausentes por série em 2022–2023. As participações recalculadas ficaram entre 9,32% e 45,53%.
- A consulta do IPCA geral, 7060/63 para o Brasil, passou a enviar `classificacao=315[7169]`. A URL salva confirma o parâmetro, com HTTP 200 e 24 meses distintos, de nov/2024 a out/2026, sem valores ausentes.
- A célula residual que avaliava `S` foi removida. A janela móvel das consultas ao Banco Central usa a data de São Paulo. A execução completa foi feita em kernel novo, com consultas às APIs oficiais e 37 células de código executadas em sequência, sem outputs de erro. Os resultados e gráficos foram salvos no próprio notebook. O ambiente temporário de execução não exigiu editar dependências do projeto.
- O [SPEC](../SPEC.md) passou a descrever nove horas diárias de atendimento, distribuídas em três janelas de três horas. Também explicita a identidade das séries, a faixa válida da participação industrial, a referência própria do PIB per capita, a validação da categoria do IPCA, o mês fechado e o tratamento da cobertura cambial. A tabela temporal registra as lacunas, os recortes comprovados e as regras de tratamento por indicador.

A reexecução municipal manteve a amostra de cinco cidades. A evidência estadual continua sendo a sondagem separada citada no parecer original. A completude por calendário cambial, a estabilidade do Top 10 e a validação retroativa permanecem verificações das etapas seguintes.

## Prontidão para OpenSpec

A primeira change pode começar pelo contrato de coleta oficial e pela ingestão bronze. A consulta ao OpenSpec confirmou a raiz do projeto e zero changes ativas. O escopo desta etapa foi a correção da exploração e da especificação técnica.
