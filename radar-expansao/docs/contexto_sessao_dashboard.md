# Contexto da sessão: painel Streamlit (branch `feat/dashboard`)

Resumo de trabalho para retomar o projeto em outra sessão ou ferramenta. Atualizado em 12/12/2026. Credenciais e identificadores do banco aparecem como `[redigido]`.

## Estado atual

- Branch `feat/dashboard`, criada a partir de `feat/gold`. Nada commitado ainda.
- Arquivos novos: `src/app/dados.py`, `src/transformacao/app_role.sql`, `tests/test_app.py`, `.python-version` (3.12.1), `prompts/034` a `039`, este arquivo.
- Arquivos alterados: `src/app/app.py`, `README.md`, `spec.md`, `.env.example` (só comentário; continua sem credenciais).
- Arquivo acidental na raiz do repositório: `exit` (saída de um `git branch`); pode ser apagado.
- O `.env` é ignorado pelo Git e guarda `DB_URL`, `SILVER_DB_URL` e `DB_READ_URL`. Nunca commitar.

## Ambiente

- venv em `radar-expansao/.venv`, criado com `pyenv exec python -m venv .venv` (Python 3.12.1).
- Ativar sempre de dentro de `radar-expansao/`:
  - PowerShell: `.\.venv\Scripts\Activate.ps1` (se bloquear: `Set-ExecutionPolicy -Scope Process Bypass`).
  - Git Bash: `source .venv/Scripts/activate`.
- Rodar o painel: `python -m streamlit run src/app/app.py`.
- Testes: `python -m unittest discover -s tests`. A leitura real do banco só roda com `APP_TEST_DB_URL` definido (o valor de `DB_READ_URL` **sem aspas**).

## Acesso ao banco

- PostgreSQL no Supabase via pooler (`sslmode=require`), usuários no formato `papel.[redigido]`.
- Usuário do painel: `radar_app`, membro de `radar_gold_leitor`, criado por `src/transformacao/app_role.sql`. Transações somente leitura e `statement_timeout` de 30 s.
- Verificado: lê as 6 tabelas da gold, `gold.ativa`, `publicacao(id, criada_em)` e o estado de `tentativa`. Leitura de silver, bronze, manifesto e `tentativa.erro` é negada; escrita é negada.
- SQLAlchemy 2.1 usa `psycopg` (v3) por padrão; `ler_gold` força `postgresql+psycopg2`.

## Como o painel funciona

- `dados.py` lê a publicação ativa em uma única transação `REPEATABLE READ` somente leitura e devolve `None` se não houver publicação. `url_leitura()` busca `DB_READ_URL` no ambiente, no `.env` e em `st.secrets`.
- `app.py`, com cache de 10 minutos:
  - barra lateral: filtros de região e UF, publicação ativa, status da última tentativa e fontes;
  - abertura: faixa do sinal econômico e cards do Top 3 com score e os dois critérios que mais somaram pontos, mais os anos de referência;
  - abas: "Top 10 e robustez", "Indicadores municipais", "Cenário econômico", "Histórico" e "Como o ranking é calculado".
- Identidade visual: preto, verde e azul (logo em `src/app/assets/`, tema em `.streamlit/config.toml`). Gráficos, em ordem fixa: #00A83E, #2F5BFF, #00D45A, #0078E8, #5E5E5E; destaque azul #3D7EFF. Detalhes em `docs/identidade_visual.md`.

## Regras de negócio exibidas

- Pesos: peso da indústria 30%, tamanho da indústria 20%, população 20%, crescimento 15%, semelhança 15%.
- Filtros: população ≥ 30 mil; exclui João Pessoa (2507507) e Campina Grande (2504009), unidades simuladas.
- Sinal: Selic, IPCA 12 meses e dólar em 12 meses; 2 ou 3 favoráveis = "favorável para expandir", 1 = "cautela", 0 = "esperar".
- Robustez: 32 cenários de pesos ±20% (meta ≥ 7 de 10) e validação retroativa no terço superior.

## Resultado com os dados reais (publicação `6ab7428f`)

- Sinal "favorável para expandir", 3 de 3 (10/2026 contra 10/2025). Selic 13,75 (−1,25 p.p.), IPCA 12 meses 4,63 (−0,05 p.p.), dólar R$ 5,1288 (−0,2561).
- Top 10: Santa Rita 97,25; Cabedelo 68,62; Conde 59,65; Queimadas; Guarabira; Patos; Pedras de Fogo; Sousa; Mamanguape; Cajazeiras. 17 municípios classificados.
- Sensibilidade: 32 de 32 cenários dentro da meta, pior caso 10 de 10. Retroativo: João Pessoa 1º e Campina Grande 2º de 19 (limite 7º).

## Pendências

- Commitar na `feat/dashboard` (incluindo `.python-version`), sem o `.env`.
- Publicar no Streamlit Community Cloud com `DB_READ_URL` nos segredos; provavelmente trocar `psycopg2` por `psycopg2-binary` no `requirements.txt`.
- Colocar prints do painel e o link público no README.
- Cronometrar com uma pessoa o teste dos 30 segundos (Top 3 e motivo).
- Workflow n8n, seção "Como eu usei IA" no README e os 6 slides. Prazo: 20/12/2026.
- Pontos abertos da revisão de documentação: estrutura e padrões no `agents.md`, dois formatos de registro em `prompts/`, 28 links absolutos `/Users/mac/...`, duplicatas em `docs/validacao/` e `validacao.zip`, decisões D08 e D13, versões não fixadas no `requirements.txt`, `origin/HEAD` apontando para `feat/add-spec`.
