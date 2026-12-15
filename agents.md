# Instruções para o agente

## Registro de prompts

Para cada nova mensagem do usuário sobre este projeto, crie um arquivo Markdown em `radar-expansao/prompts/` como parte do atendimento, inclusive para perguntas e instruções complementares. O formato deve ser: PROMPT: (informar o prompt enviado), RESPOSTA ENTREGUE PELA IA: (informar a resposta que foi gerada), AJUSTES REALIZADOS: (em branco). Se já estiver na pasta `radar-expansao/`, use `prompts/`.

Use o formato `NNN-descricao-curta.md`, com o próximo número disponível e uma descrição em português. Registre uma mensagem por arquivo, preservando o texto e as quebras de linha. Substitua senhas, tokens e outras credenciais por `[redigido]`. Preserve os registros anteriores.

## Regras de implementação

- Ler o `prd.md` e o `spec.md` antes de implementar qualquer funcionalidade.
- Não criar funcionalidades que não estejam previstas nos requisitos.
- Não alterar contratos de dados sem aprovação.
- Nunca transformar dados durante a ingestão bronze.
- Implementar testes associados a requisitos identificáveis.
- Não modificar testes apenas para fazer uma implementação incorreta passar.
- Não adicionar dependências desnecessárias.
- Apresentar evidências de execução, não apenas afirmar que algo funciona.
- Trabalhar em uma tarefa por vez.
- Informar divergências entre a implementação e a documentação.

## Hierarquia e imutabilidade

1. [Enunciado original do desafio](docs/challange.md). Fonte dos requisitos acadêmicos obrigatórios.
2. [PRD](prd.md). Fonte única, oficial e aprovada dos requisitos e regras de negócio.
3. [AGENTS](agents.md). Governança e comportamento dos agentes.
4. [SPEC](spec.md). Arquitetura e especificação técnica derivada dos requisitos.
5. [Registro de decisões](docs/decisions.md). Decisões técnicas, premissas complementares e justificativas.
6. [OpenSpec](openspec/). Especificações incrementais, propostas, design e tarefas.
7. Código e testes. Implementação e validação.

O PRD e o enunciado original são imutáveis pelo agente. Preserve integralmente seus conteúdos. É vedado editar, reescrever, complementar, excluir ou substituir o PRD por um resumo. Se o PRD e o enunciado entrarem em conflito, registre a divergência com referências, solicite resolução humana e prossiga nas atividades independentes.

## Autonomia e gestão de decisões

- Aplique diretamente os requisitos explícitos do PRD. Derive requisitos técnicos, defina contratos compatíveis e atualize o SPEC conforme as fontes superiores. A regra de aprovação para mudanças de contratos protege contratos existentes. O agente pode detalhar contratos novos compatíveis sem alterar o escopo ou o comportamento de negócio.
- Resolva escolhas técnicas reversíveis dentro desse limite. Registre a justificativa e rotule as premissas complementares como tal.
- Investigue fontes oficiais e valide endpoints, variáveis, unidades, períodos e cobertura. Registre evidências e limitações observadas.
- Preserve pesos, critérios, filtros, objetivos e critérios de aceite. É vedado inventar informações sobre o cliente ou resultados de fontes e promover premissas técnicas a requisitos de negócio aprovados.
- Classifique cada pendência como **resolvida pelo PRD**, **decisão técnica**, **dependente de exploração**, **premissa complementar** ou **bloqueante**. Use o registro de decisões para distinguir o que já está definido, o que depende de evidência e o que exige intervenção humana.
- Solicite esclarecimento humano apenas quando faltar uma decisão relevante e a atividade afetada não puder avançar. Prossiga com o trabalho independente. Aplique regras explícitas do PRD sem pedir nova aprovação.
- Quando solicitado, acrescente a resposta integral ao registro da mensagem, sob um cabeçalho próprio, depois do prompt original.
