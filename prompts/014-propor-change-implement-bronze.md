## Prompt original

Crie a proposta OpenSpec da change implement-bronze.



Leia o PRD.md, SPEC.md, AGENTS.md e docs/validacao_exploracao.md antes de elaborar a proposta.



O objetivo desta change é estabelecer a estrutura inicial do projeto e implementar a camada bronze do Lakehouse.



Escopo:

- Configuração do ambiente Python.
- Dependências do projeto.
- Configuração da conexão com PostgreSQL.
- Criação da estrutura de armazenamento bronze.
- Cliente da API do IBGE.
- Cliente da API do Banco Central.
- Descoberta dos períodos disponíveis.
- Coleta dos indicadores definidos no SPEC.
- Processamento em lotes conforme o SPEC.
- Preservação das respostas originais.
- Registro dos metadados de ingestão.
- Tratamento de erros e tentativas de reprocessamento.
- Testes unitários essenciais.

Utilize os resultados da exploração como referência para os contratos das APIs.



Priorize simplicidade, legibilidade e aderência ao desafio acadêmico. Evite abstrações e dependências desnecessárias.



Não implemente silver, gold, dashboard ou n8n nesta change.



Gere os artefatos de planejamento do OpenSpec, incluindo proposta, especificações, design técnico e tarefas.



Não inicie a implementação até que eu revise a proposta.

## Resposta da IA

Criei a change OpenSpec `implement-bronze`. Os quatro artefatos de planejamento estão prontos para revisão e passaram em `openspec validate implement-bronze --strict`.

- [Proposta](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/proposal.md) — objetivo, escopo e impactos.
- [Especificação](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/specs/ingestao-bronze/spec.md) — contratos de coleta, descoberta de períodos, preservação das respostas e recuperação por lote.
- [Design técnico](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/design.md) — ambiente Python, PostgreSQL, clientes IBGE e BCB e decisões de persistência e retomada.
- [Tarefas](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/tasks.md) — implementação e testes, com critérios de verificação por tarefa.

O plano distingue períodos publicados de períodos com dados por variável, conforme a exploração mostrou para PIB e VAB em 2022 e 2023. O design propõe guardar a resposta HTTP mais recente de cada lote até o aceite, com contador acumulado de tentativas, e criar uma nova execução para cada revisão explícita.

A implementação aguarda sua revisão. Silver, gold, dashboard e n8n ficam fora do escopo da change.

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
