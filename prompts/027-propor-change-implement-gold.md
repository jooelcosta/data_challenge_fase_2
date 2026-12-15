## Prompt original

/opsx:propose implement-gold

Crie a proposta OpenSpec da change implement-gold.

## Fontes de contexto

Antes de elaborar a proposta, leia:

- PRD.md, considerando-o fonte da verdade imutável para as regras de negócio.
- SPEC.md.
- AGENTS.md.
- docs/decisions.md.
- docs/data_contracts.md.
- docs/data_lineage.md.
- Os relatórios de validação da Bronze e da Silver.
- As especificações arquivadas das changes implement-bronze e implement-silver.
- O código, os modelos de dados e os contratos existentes.

## Contexto

As camadas Bronze e Silver foram implementadas. O objetivo desta change é implementar a camada Gold do Radar de Expansão, transformando os dados estruturados em informações de apoio à decisão empresarial.

## Escopo

Organize a implementação em quatro grupos de tarefas.

### Grupo 1 — Indicadores municipais

- Consumir os dados estruturados e aptos da Silver.
- Implementar os modelos históricos e consolidados previstos no SPEC.
- Calcular PIB per capita, crescimento populacional e participação industrial.
- Identificar dinamicamente os períodos de referência.
- Garantir compatibilidade temporal entre os indicadores utilizados em cada cálculo.
- Preservar a distinção entre ausência de dados e valor zero.
- Disponibilizar os anos de referência, unidades de medida e informações de rastreabilidade.

### Grupo 2 — Ranking de expansão

- Implementar os critérios de elegibilidade definidos no PRD.
- Excluir as unidades existentes simuladas do ranking de expansão.
- Aplicar os critérios de cobertura e disponibilidade de dados definidos no SPEC.
- Implementar a normalização min-max, incluindo o tratamento de valores constantes.
- Implementar o cálculo de similaridade com as unidades existentes.
- Aplicar os pesos definidos no PRD.
- Respeitar os critérios de desempate.
- Preservar a precisão durante os cálculos.
- Disponibilizar os valores originais, notas normalizadas, pesos, score final, posição e motivos de exclusão.
- Garantir que o resultado seja reproduzível e explicável.

### Grupo 3 — Contexto macroeconômico

- Consolidar as observações de Selic, IPCA e dólar em granularidade mensal.
- Calcular o IPCA acumulado em 12 meses conforme o SPEC.
- Disponibilizar a evolução mensal dos indicadores exigida pelo desafio.
- Identificar o último mês comum fechado.
- Comparar os indicadores com o mesmo mês do ano anterior.
- Implementar a classificação do cenário econômico definida no PRD.
- Tratar dados insuficientes explicitamente.
- Respeitar as limitações documentadas sobre a completude das cotações cambiais.
- Manter o sinal econômico independente do ranking municipal.

### Grupo 4 — Validação e publicação

- Implementar os 32 cenários de sensibilidade dos pesos previstos no SPEC.
- Implementar a validação retroativa das unidades existentes simuladas.
- Não modificar critérios ou pesos para forçar resultados favoráveis.
- Implementar os contratos das tabelas Gold definidos no SPEC, incluindo indicadores_municipio, ranking_expansao e contexto_macro.
- Respeitar as regras de publicação transacional, versionamento, rastreabilidade e preservação do último resultado válido.
- Garantir idempotência e integridade dos dados.
- Integrar a transformação Gold à CLI existente conforme a arquitetura aprovada.
- Preparar testes unitários e de integração essenciais.
- Utilizar exemplos sintéticos com resultados esperados calculados independentemente da implementação.
- Preparar consultas SQL para validação humana no Supabase.

## Restrições

- Não alterar o PRD.
- Não modificar regras de negócio sem autorização humana.
- Não consumir diretamente as tabelas Bronze.
- Não duplicar regras já implementadas na Silver.
- Não implementar o dashboard Streamlit.
- Não implementar a automação n8n.
- Não criar frameworks adicionais de validação.
- Priorizar simplicidade, legibilidade e reutilização do código existente.
- Não expor credenciais.
- Não inventar resultados, evidências ou aprovações.

Caso identifique alguma divergência entre o SPEC, os contratos e a implementação existente, documente a situação e proponha a resolução conforme a governança do projeto.

## Entregáveis

- proposal.md.
- design.md.
- Especificações da change.
- tasks.md com tarefas organizadas nos quatro grupos.
- Critérios de aceite vinculados às regras de negócio.
- Relação de eventuais bloqueios reais.

Execute a validação estrutural da proposta OpenSpec.



Registre o prompt e a resposta conforme o AGENTS.md.



Nesta etapa, apenas elabore a proposta. Não implemente código até a aprovação humana.

## Resposta da IA

Criei a proposta OpenSpec `implement-gold`. A validação estrutural com `openspec validate implement-gold --strict` passou e o OpenSpec confirmou os quatro artefatos completos.

- [Proposta](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-gold/proposal.md) e [design](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-gold/design.md)
- [Especificações e critérios de aceite](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-gold/specs)
- [Tarefas nos quatro grupos solicitados](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-gold/tasks.md)
- [Registro integral do prompt e da resposta](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/027-propor-change-implement-gold.md)

A revisão humana precisa decidir como integrar o commit conjunto Silver/Gold à CLI e aprovar a exposição, pela Silver, das evidências de cobertura e linhagem que o contrato atual não fornece. A publicação no Supabase depende de autorização e permissões próprias. A completude das sessões cambiais continua pendente de calendário validado.

A change Silver consta como concluída neste checkout, ainda na pasta de changes ativas. Usei o delta disponível ali. Esta etapa ficou restrita ao planejamento, com implementação pendente de aprovação humana.

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
