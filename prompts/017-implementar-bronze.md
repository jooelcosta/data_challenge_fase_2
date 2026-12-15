## Prompt original

/opsx:apply implement-bronze

Implemente a change implement-bronze conforme os artefatos aprovados do OpenSpec.



Considere que o ambiente Supabase já existe, mas está sob responsabilidade de outro integrante do grupo.



Portanto:

- Não condicione o desenvolvimento à disponibilidade das credenciais do Supabase.
- Configure a conexão por variável de ambiente, respeitando o SPEC.
- Crie o arquivo .env.example sem credenciais reais.
- Garanta que arquivos com credenciais estejam protegidos pelo .gitignore.
- Implemente os scripts SQL necessários para criar o schema e as tabelas bronze.
- Garanta compatibilidade com PostgreSQL local e Supabase.
- Execute os testes unitários utilizando respostas simuladas das APIs quando necessário.
- Utilize PostgreSQL local para testes de integração, caso esteja disponível.
- Prepare os comandos para criação das tabelas e execução da ingestão no Supabase.
- Registre como pendentes os testes que dependam de acesso ao ambiente remoto.

Não crie outro projeto no Supabase.



Não simule resultados de testes de integração que não foram efetivamente executados.



Não altere o PRD nem implemente funcionalidades fora do escopo da bronze.



Registre os prompts, respostas e evidências de execução conforme o AGENTS.md.



Não arquive a change antes da validação humana e dos testes de integração.

## Resposta da IA

Implementei a ingestão Bronze. O OpenSpec validou a change `implement-bronze`, com **10 de 11 tarefas concluídas**. A CLI oferece criação do schema, carga inicial, incremental, revisão e retomada por ID. A conexão usa `DB_URL`, e o `.env.example` contém apenas variáveis vazias. O DDL inclui campos operacionais para retomar execuções, rastrear lotes reutilizados e preservar respostas incompatíveis com o tipo `text`. [README](/Users/mac/www/data_challenge_fase_2/radar-expansao/README.md) · [DDL](/Users/mac/www/data_challenge_fase_2/radar-expansao/src/transformacao/schema.sql)

**Validação local.** Passaram 17 testes unitários e 7 integrações em PostgreSQL 17.9 com respostas HTTP controladas. Uma revisão real de outubro de 2026 no IBGE gravou três lotes aceitos no banco local. [Evidências](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/validacao_bronze.md)

**Pendente.** A tarefa 3.4 exige aplicar o DDL e verificar TLS, gravação, leitura e exclusão mútua após commit no Supabase autorizado. A change segue aberta para essa integração e a validação humana. [Tarefas do OpenSpec](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/tasks.md)

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
