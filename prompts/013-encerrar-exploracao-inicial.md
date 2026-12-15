## Prompt original

Com base no documento docs/validacao_exploracao.md, autorizo o encerramento da etapa de exploração inicial dos dados.



Realize os seguintes ajustes:

1. Corrija a variável do VAB total no notebook, substituindo 513 por 498.
2. Corrija a consulta do IPCA, explicitando a classificação 315 e a categoria 7169.
3. Corrija o NameError identificado na última célula.
4. Execute novamente o notebook e salve os resultados.
5. Atualize o SPEC.md conforme as recomendações do relatório de validação.
6. Corrija a descrição do horário de funcionamento do restaurante conforme o PRD.
7. Documente as limitações temporais dos indicadores e as respectivas regras de tratamento.
8. Preserve o relatório original de validação como evidência do processo e registre as correções realizadas.

Não altere o PRD.md.



Não implemente funcionalidades de produção nem frameworks de validação automatizada.



Registre integralmente o prompt e a resposta na pasta prompts/.



Ao finalizar, apresente um resumo das alterações e confirme se podemos iniciar a implementação com OpenSpec.

## Resposta da IA

**A exploração inicial está encerrada. Podemos iniciar a primeira change do OpenSpec** pelo contrato de coleta das fontes oficiais e pela ingestão bronze.

- Corrigi o VAB total para **5938/498**, explicitei o índice geral do IPCA com **315[7169]** e removi a célula que causava o `NameError`. As 37 células de código foram executadas sem erros, com os resultados salvos. A execução confirmou **100 pares válidos de VAB de 2002 a 2021** nos cinco municípios da amostra e **24 meses de IPCA** sem valores ausentes. [Notebook executado](/Users/mac/www/data_challenge_fase_2/radar-expansao/exploration/conferencia_dados.ipynb)
- Atualizei o horário para **nove horas diárias**, em três janelas de três horas, e documentei as limitações temporais e as regras de tratamento dos indicadores. [SPEC atualizado](/Users/mac/www/data_challenge_fase_2/radar-expansao/SPEC.md)
- Preservei o PRD e o parecer original integralmente. As correções e a evidência da nova execução estão no [registro de encerramento](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/encerramento_exploracao.md). O prompt e a resposta estão arquivados em [prompts](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/013-encerrar-exploracao-inicial.md).

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
