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
