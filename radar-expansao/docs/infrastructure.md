# Infraestrutura e plano de operação

## Evidência local e arquitetura candidata

A inspeção local encontrou Python 3.12.16 no ambiente virtual, requests 2.34.2 e Streamlit 1.68.0. `.venv/bin/python -m pip check` passou. O manifesto versionado contém apenas Streamlit. A CLI, o workflow e o banco de integração ainda precisam de ambiente de validação. `psql`, `postgres`, `docker` e `n8n` não apareceram no PATH durante a inspeção. OpenSpec retornou um projeto inicializado sem changes ativas.

| Componente | Plano técnico | Evidência ainda necessária |
|---|---|---|
| Execução | Python 3.12 em host autorizado, com diretório de trabalho explícito, acesso HTTPS às APIs e conexão TLS ao PostgreSQL | Confirmar host disponível, resolução DNS, versão instalada, permissões e tempo total de carga |
| Persistência | PostgreSQL com bronze, silver e gold no mesmo banco. Supabase é o candidato indicado pelo desafio. Usar conexão direta quando alcançável e pooler de sessão no cenário IPv4 | Verificar TLS, autenticação, transações, bloqueio de publicação, permissões e capacidade. [Supabase, conexão ao PostgreSQL](https://supabase.com/docs/guides/database/connecting-to-postgres) |
| Automação | n8n com Schedule Trigger semanal no fuso America/Sao_Paulo e nó SSH para invocar a CLI | Verificar conectividade do n8n ao host e como o nó expõe o código de saída. Publicar o workflow apenas após revisão e autorização. [Agendamento](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/) · [SSH](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.ssh/) |
| Dashboard | GitHub como origem, Streamlit Community Cloud, conta PostgreSQL de leitura limitada à gold, conexão entregue como segredo | Verificar build limpo, acesso público anônimo, conectividade TLS e permissões efetivas. [Deploy](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Segredos](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management) |

## Sequência de automação e publicação

1. Executar manualmente a carga inicial no ambiente autorizado e registrar ID, duração, volumes, cobertura e publicação.
2. Agendar a execução semanal. A CLI compara períodos publicados com a cobertura salva por série e território, executa a janela de revisões e devolve ID e estado. Fixar o dia e horário no momento da configuração do ambiente.
3. Verificar no workflow três caminhos. Dados novos publicam nova versão, ausência de mudanças encerra com sucesso identificável e falha preserva a publicação válida anterior. Uma tentativa de retomada usa o ID registrado e confirma a precedência antes de publicar.
4. Verificar conexão da aplicação com leitura da gold e rejeição de escrita e leitura da bronze/silver. Acessar o link deslogado e comparar a versão exibida à versão publicada.
5. Exportar workflow sem segredos, capturar uma execução bem-sucedida e atualizar README com link público, prints e instruções conforme o desafio.

## Riscos para a prova de ambiente

O host precisa permanecer disponível no horário agendado. As redes precisam permitir SSH e PostgreSQL conforme a topologia autorizada. Medir tamanho do corpo bruto, taxa de revisões, consumo de conexões e duração antes de validar a capacidade. Validar recuperação dos lotes bronze em caso de falha. A disponibilidade e os limites do ambiente real ficam pendentes da escolha de recursos autorizados.
