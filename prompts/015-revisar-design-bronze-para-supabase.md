## Prompt original

Revise o design.md da change implement-bronze considerando que o banco de dados de produção será o PostgreSQL gerenciado pelo Supabase.



Garanta que:

- A conexão seja configurável por variável de ambiente.
- A implementação seja compatível com PostgreSQL local e Supabase.
- Os scripts de criação dos schemas e tabelas sejam portáveis.
- As conexões considerem as opções de conectividade do Supabase, incluindo Session Pooler quando necessário.
- Nenhuma credencial seja versionada.
- O código não dependa desnecessariamente do SDK do Supabase.

Caso o design atual já seja compatível, apenas explicite essa compatibilidade na documentação.



Não adicione complexidade desnecessária, não altere o PRD e não inicie a implementação.



Registre este prompt e sua resposta no histórico do projeto.

## Resposta da IA

Atualizei o [design.md](/Users/mac/www/data_challenge_fase_2/radar-expansao/openspec/changes/implement-bronze/design.md) para explicitar o uso de PostgreSQL local e Supabase em produção com o mesmo código, a mesma variável `DB_URL` e o mesmo DDL. A conexão usa SQLAlchemy e psycopg2, sem SDK do Supabase. As credenciais ficam no ambiente ou em um `.env` local ignorado pelo Git.

O design prevê conexão direta quando o endpoint estiver acessível e **Session Pooler** quando o ambiente oferecer apenas IPv4 e o endpoint direto exigir IPv6. Ambos preservam a sessão necessária para o bloqueio da execução entre transações. [Documentação oficial do Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres)

A change passou na validação estrita do OpenSpec. O [histórico do projeto](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/015-revisar-design-bronze-para-supabase.md) contém o prompt e esta resposta. A implementação segue pendente de revisão.

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
