PROMPT:
como consigo deixar essa logo maior ?

RESPOSTA ENTREGUE PELA IA:
O `st.logo` do Streamlit 1.68 aceita a altura em pixels, além de "small" (20 px), "medium" (24 px) e "large" (32 px). Troquei `size="large"` por `size=56` e adicionei `icon_size=40` para o ícone com a barra recolhida, em `src/app/app.py`. No print, a logo passou de cerca de 32 px para cerca de 44 px de altura, porque o Streamlit limita o tamanho à largura do cabeçalho da barra lateral (a logo é larga, 300×64). Para crescer mais, a alternativa é uma versão empilhada da logo (ícone em cima e nome embaixo). Testes do painel: OK.

AJUSTES REALIZADOS:
