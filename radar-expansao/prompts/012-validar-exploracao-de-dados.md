## Prompt original

Atue como revisor técnico da etapa de exploração de dados do projeto Radar de Expansão.



Leia o PRD.md, SPEC.md, AGENTS.md e o notebook de exploração localizado na pasta exploration/.



Analise o código e os outputs efetivamente registrados no notebook.



O objetivo é verificar se os dados explorados são suficientes para atender aos requisitos de negócio definidos no PRD e iniciar a implementação do projeto com OpenSpec.



Para cada indicador, valide:

- Correspondência entre o indicador consultado e o requisito de negócio.
- Código do agregado, variável ou série.
- Unidade de medida.
- Granularidade.
- Estrutura da resposta da API.
- Disponibilidade histórica.
- Cobertura territorial.
- Valores ausentes, duplicados ou inconsistentes.
- Necessidade de conversões ou transformações futuras.

Valide especificamente:

1. Se o histórico populacional permite calcular o crescimento previsto no PRD.
2. Se existem períodos em comum entre VAB total e VAB industrial.
3. Qual é o último ano com dados industriais válidos.
4. Se as duas unidades simuladas possuem os indicadores necessários para o cálculo de semelhança.
5. Se as séries macroeconômicas possuem histórico suficiente para calcular o sinal econômico.
6. Se os dados disponíveis permitem atender a todos os critérios do ranking.
7. Se existem divergências entre os resultados encontrados e as definições do SPEC.

Diferencie conclusões comprovadas pelos outputs do notebook de hipóteses ou informações ainda não verificadas.



Não considere a cobertura da amostra de municípios como comprovação da cobertura de toda a Paraíba.



Caso uma conclusão dependa de informações adicionais, execute apenas as consultas exploratórias necessárias, registrando os resultados.



Apresente uma tabela consolidada contendo:

- Indicador.
- Fonte.
- Unidade de medida.
- Primeiro período válido.
- Último período válido.
- Cobertura observada.
- Problemas identificados.
- Transformações necessárias.
- Status: aprovado, aprovado com ressalvas, reprovado ou não verificado.

Ao final, informe:

- Se podemos encerrar a exploração dos dados.
- Se existem bloqueios reais para a implementação.
- Quais ajustes são necessários no SPEC.
- Se podemos iniciar a primeira change do OpenSpec.

Registre o resultado em docs/validacao_exploracao.md.



Não altere o PRD, o SPEC ou o notebook nesta etapa. Não implemente funcionalidades, frameworks de validação ou testes automatizados.



Registre integralmente este prompt e sua resposta na pasta prompts/.

## Resposta da IA

**A exploração inicial pode ser encerrada e a primeira change do OpenSpec pode começar.** Os dados sustentam os cinco critérios do ranking e o sinal econômico nacional. A sondagem estadual registrou 223 perfis completos e 17 candidatos pontuáveis após os filtros. A estabilidade do Top 10 e a posição retroativa das duas unidades ainda precisam ser demonstradas com o ranking implementado.

O erro crítico está no notebook. Ele usou o VAB agropecuário (513) como denominador da participação industrial. A consulta complementar ao VAB total (498) confirmou a sobreposição com o VAB industrial de 2002 a 2021 nas cinco cidades da amostra. A sondagem estadual confirma 2021 como o último ano industrial válido. João Pessoa e Campina Grande têm os insumos para semelhança, e o histórico macroeconômico permite comparar outubro de 2026 com outubro de 2025.

O [parecer técnico](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/validacao_exploracao.md) reúne a tabela consolidada, a consulta complementar e os ajustes propostos para o SPEC, incluindo o horário de operação conforme o PRD e a validação explícita das séries. O prompt e a resposta estão no [registro da revisão](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/012-validar-exploracao-de-dados.md).

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
