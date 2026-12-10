## Prompt original

Revise todos os artefatos da change implement-bronze, verificando a aderência ao PRD.md, SPEC.md, AGENTS.md e aos resultados da exploração dos dados.



Confirme que:

- Todos os indicadores obrigatórios estão contemplados.
- Os códigos das APIs correspondem aos indicadores validados.
- A implementação é compatível com o PostgreSQL gerenciado pelo Supabase.
- As respostas originais das APIs serão preservadas.
- Existe tratamento de erros, processamento em lotes e possibilidade de retomada.
- As credenciais não serão versionadas.
- As tarefas estão limitadas ao escopo da camada bronze.
- Os testes previstos são suficientes para validar as funcionalidades essenciais.

Execute a validação estrutural do OpenSpec para esta change.



Corrija eventuais inconsistências nos artefatos da proposta, sem alterar o PRD e sem iniciar a implementação.

## Resposta da IA

Revisei os quatro artefatos da change `implement-bronze` contra o PRD, o SPEC, o AGENTS e os resultados da exploração. `openspec validate implement-bronze --strict` passou, com **4 de 4 artefatos completos**.

- **Indicadores.** Conferi o cadastro da Paraíba (UF 25), população `6579/9324`, PIB `5938/37`, VAB total `5938/498`, VAB industrial `5938/517`, IPCA geral `7060/63` com Brasil `N1[1]` e categoria `315[7169]`, meta Selic SGS `432` e dólar compra SGS `10813`. [Especificação](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/specs/ingestao-bronze/spec.md)
- **Persistência e recuperação.** Explicitei a preservação do corpo original e do JSON integral quando válido, a distinção entre ausência confirmada e falha e a revisão de períodos municipais e nacionais. O plano mantém lotes determinísticos, tentativas com espera, divisão de lotes e retomada por ID. Cada lote guarda a resposta HTTP mais recente até o aceite, quando o registro se torna imutável. [Design técnico](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/design.md)
- **PostgreSQL e credenciais.** O plano usa o mesmo DDL para PostgreSQL local e Supabase, via `DB_URL`, com TLS e conexão direta ou Session Pooler no Supabase. Confirmei que o Git ignora `.env` e acrescentei verificações para evitar exposição de credenciais em exemplos e logs. [Design técnico](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/design.md)
- **Escopo e testes.** As tarefas se limitam à bronze e cobrem contratos das APIs, fidelidade das respostas, lacunas de cobertura, falhas, retomada e concorrência. Incluí uma verificação futura do DDL e do bloqueio entre transações em um Supabase de teste autorizado. [Tarefas](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/tasks.md)

A validação executada foi estrutural. Os testes funcionais e a verificação no Supabase ficam para a implementação, que aguarda revisão. Registrei o prompt no [histórico do projeto](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/016-revisar-artefatos-implement-bronze.md).

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
