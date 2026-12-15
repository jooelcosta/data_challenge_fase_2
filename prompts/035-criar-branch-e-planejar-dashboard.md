PROMPT:

1 - vc deve antes de tudo criar uma nova branch pra não mexer nessa feat/gold
2 - criar o streamlit que acredito q ja tenha todo o planejamento (me confirme aqui antes)
3 - realize teste de execução do streamlit para ver se ta ok

RESPOSTA ENTREGUE PELA IA:

Criei a branch feat/dashboard a partir de feat/gold.

Alerta: o .env.example (versionado) recebeu URLs com senhas reais do Supabase, inclusive do usuário postgres. Ainda não foi commitado. Recomendação: mover as URLs para .env (ignorado pelo Git), restaurar o .env.example com campos vazios e, por precaução, trocar a senha se o arquivo tiver sido compartilhado.

Confirmação do planejamento: o planejamento existe e cobre o dashboard (spec.md, seções "Dashboard e critérios de aceite" e "Rastreabilidade"; enunciado, Etapa 7; contratos Gold; papel radar_gold_leitor em gold_role.sql). Lacunas encontradas:
- Não há change OpenSpec para o dashboard (o projeto seguiu propose → apply → archive nas camadas anteriores).
- radar_gold_leitor é NOLOGIN; não existe usuário de login só-leitura. O DB_READ_URL atual usa o usuário postgres, o que contraria o SPEC.
- radar_gold_leitor não lê gold.tentativa nem gold.publicacao, mas o SPEC pede exibir o status da última atualização.
- O Distrito Industrial Metropolitano não aparece nos dados; será texto fixo baseado no PRD.

Plano do app (src/app/app.py): conexão por DB_READ_URL (env, .env ou st.secrets) com leitura consistente da publicação ativa; Top 3 com sinal econômico e critérios que mais contribuíram; Top 10 com score, cinco notas, valores brutos, pesos e anos; filtros de UF e região; excluídos e cobertura; robustez (32 cenários e retroativo); indicadores municipais; contexto macro (Selic, câmbio, IPCA); histórico anual; explicação do ranking e limitações. Teste: execução headless local e teste automatizado com streamlit.testing.

Respostas do usuário: ele mesmo renomeou .env.example para .env; criar usuário só-leitura; implementar direto, sem change OpenSpec; plano confirmado.

Implementação:
- .env.example restaurado da versão do Git (campos vazios) e comentado para DB_READ_URL.
- src/transformacao/app_role.sql: usuário radar_app (LOGIN, membro de radar_gold_leitor, transações somente leitura, statement_timeout de 30 s) e leitura das colunas de estado de gold.publicacao (id, criada_em) e gold.tentativa (id, registrada_em, estado, execucao_id). Aplicado no Supabase com senha aleatória gravada só no .env. Verificado: lê as 6 tabelas Gold; nega manifesto, erro, silver, bronze, DELETE e CREATE.
- src/app/dados.py: leitura da publicação ativa em uma transação REPEATABLE READ somente leitura, normalização e regras de exibição.
- src/app/app.py: sinal econômico, Top 3 com motivos, Top 10 com composição do score, notas, valores brutos, pesos e anos, ordenações, robustez (32 cenários e retroativo), cobertura e excluídos, indicadores dos 223 municípios, cenário mensal (Selic, IPCA e dólar), histórico por município e metodologia com limitações.
- tests/test_app.py: 10 testes (regras, execução do app com os CSVs homologados, interações e leitura real no banco).
- spec.md (tabela de arquivos e .env.example) e README (seção do painel) atualizados.

Evidências: 10 de 10 testes aprovados, inclusive a leitura real no Supabase. O teste real encontrou um bug: o SQLAlchemy 2.1 usa psycopg v3 por padrão; corrigido forçando postgresql+psycopg2. Servidor headless: /_stcore/health = ok, página = 200. Execução completa com dados reais sem exceções: Santa Rita 97,3, Cabedelo 68,6, Conde 59,6; sinal favorável (3 de 3); 32 de 32 cenários, pior com 10 de 10 cidades; retroativo João Pessoa 1º e Campina Grande 2º de 19.

Divergência registrada: o ambiente local Windows usa Python 3.13 (único instalado); o SPEC adota 3.12.

AJUSTES REALIZADOS:
