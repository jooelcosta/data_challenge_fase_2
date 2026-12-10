## Prompt original

A partir deste momento, considere o PRD.md a fonte única e oficial da verdade para os requisitos de negócio do projeto Radar de Expansão.



O PRD.md é um documento aprovado e imutável pelo agente. Não altere, reescreva, complemente, resuma em substituição ao original ou exclua seu conteúdo.



O enunciado original do desafio também é um documento imutável e representa os requisitos acadêmicos obrigatórios.

## Hierarquia documental

1. Enunciado do desafio: requisitos acadêmicos obrigatórios.
2. PRD.md: requisitos e regras de negócio.
3. AGENTS.md: governança e comportamento dos agentes.
4. SPEC.md: arquitetura e especificação técnica derivada dos requisitos.
5. docs/decisions.md: decisões técnicas, premissas complementares e justificativas.
6. OpenSpec: especificações incrementais, propostas, design e tarefas.
7. Código e testes: implementação e validação.

Em caso de conflito entre o PRD e o enunciado, registre a divergência e solicite resolução humana. Não altere nenhum dos dois documentos.

## Autonomia do agente

O agente está autorizado a:

- Interpretar os requisitos explícitos do PRD.
- Derivar requisitos técnicos a partir dos requisitos de negócio.
- Tomar decisões técnicas reversíveis que não alterem o escopo ou o comportamento de negócio.
- Investigar fontes oficiais de dados.
- Validar endpoints, variáveis, unidades, períodos e cobertura.
- Definir contratos de dados compatíveis com os requisitos.
- Registrar premissas técnicas justificadas.
- Atualizar o SPEC.md para refletir decisões técnicas compatíveis com o PRD.
- Prosseguir com atividades que não dependam de decisões pendentes.

O agente não está autorizado a:

- Modificar o PRD.md.
- Modificar o enunciado original do desafio.
- Alterar pesos, critérios, filtros ou objetivos de negócio.
- Redefinir critérios de aceite para acomodar a implementação.
- Inventar informações sobre o cliente ou resultados das fontes.
- Tratar premissas técnicas como requisitos de negócio aprovados.
- Bloquear todo o desenvolvimento por decisões que não sejam impeditivas.

## Tratamento das decisões pendentes

Revise as decisões pendentes existentes no SPEC.md e classifique cada uma como:

- Resolvida pelo PRD: utilizar diretamente a regra existente, sem solicitar nova aprovação.
- Decisão técnica: resolver autonomamente quando reversível e compatível com os requisitos, registrando a justificativa.
- Dependente de exploração: encaminhar para a etapa de investigação das APIs ou da infraestrutura.
- Premissa complementar: registrar separadamente, sem modificar o PRD.
- Bloqueante: solicitar esclarecimento humano somente quando não for possível avançar sem uma decisão de negócio ou arquitetural relevante.

Não solicite aprovação de informações que já estejam explicitamente definidas no PRD.

## Entregáveis desta etapa

1. Criar ou atualizar o AGENTS.md com essas regras de governança.
2. Reclassificar as decisões pendentes do SPEC.md.
3. Criar ou atualizar docs/decisions.md.
4. Identificar quais atividades podem avançar imediatamente.
5. Identificar apenas os bloqueios reais.
6. Registrar integralmente este prompt e a resposta no histórico de prompts.
7. Apresentar os arquivos modificados e as justificativas.

Não implemente funcionalidades nesta etapa.



Preserve integralmente o PRD.md e o enunciado original do desafio.

## Resposta da IA

Atualizei a governança e reclassifiquei as pendências em 13 decisões. Os hashes SHA-256 confirmaram que o PRD e o enunciado permanecem idênticos aos arquivos lidos no início desta etapa. `git diff --check` passou. A etapa ficou restrita à documentação.

- [agents.md](/Users/mac/www/data_challenge_fase_2/radar-expansao/agents.md) formaliza a hierarquia, a imutabilidade das fontes e os limites de autonomia.
- [spec.md](/Users/mac/www/data_challenge_fase_2/radar-expansao/spec.md) aplica as definições do PRD e formaliza escolhas técnicas, como as ordenações sobre os candidatos pontuáveis e o uso do SGS 10813 no sinal. A janela de cinco anos permanece uma premissa para investigação.
- [docs/decisions.md](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/decisions.md) registra as classificações, justificativas e condições para avançar.
- [Registro 010](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/010-definir-governanca-e-classificar-decisoes.md) contém o pedido integral e esta resposta.

**Pode avançar agora** a exploração das APIs e da infraestrutura, o detalhamento dos contratos e da linhagem, a preparação de cenários com dados sintéticos e o planejamento da automação e da publicação.

**Único bloqueio que exige decisão humana.** O ranking final e a validação retroativa precisam dos dois códigos IBGE das unidades simuladas. Para fechar essa etapa, indique os códigos ou autorize a seleção dos municípios.

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
