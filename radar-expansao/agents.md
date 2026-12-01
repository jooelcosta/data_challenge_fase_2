# Instruções para o agente

## Registro de prompts

Para cada nova mensagem do usuário sobre este projeto, crie um arquivo Markdown em `radar-expansao/prompts/` como parte do atendimento, inclusive para perguntas e instruções complementares. Se já estiver na pasta `radar-expansao/`, use `prompts/`.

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
