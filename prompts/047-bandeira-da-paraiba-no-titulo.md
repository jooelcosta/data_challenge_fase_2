PROMPT:
adicione a logo da bandeira da paraiba ao lado do nome "Paraíba" no tema

RESPOSTA ENTREGUE PELA IA:
Criado `src/app/assets/bandeira_paraiba.svg` (faixa preta no lado do mastro, campo vermelho e "NEGO" em branco). Em `src/app/app.py`, o `st.title` virou um título Markdown (`# Radar de Expansão · Paraíba`) com a bandeira embutida em base64, `alt="Bandeira da Paraíba"`, altura de 0,75em e um contorno cinza fino para a faixa preta não sumir no fundo preto. Teste `test_foco_na_paraiba_sem_filtros_e_com_logo` ajustado para o novo título e o novo arquivo. Testes: 39 OK (18 pulados por falta de PostgreSQL local). Print conferido e atualizado em `docs/img/painel_abertura.png`.

AJUSTES REALIZADOS:
