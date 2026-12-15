PROMPT:
1 - preciso que vc refaça esse guia de dashboard para torna-lo muito mais didático o entendimento, fazendo de conta que q irei explicar para alguém totalmente leigo, trazendo pontos do prd e do dashboard onde o que foi solicitado e o que foi atendido

2 - não precisa deixar na barra lateral esse filtro de região e UF pois toda a análise é focada na Paraiba mesmo e é um ponto que vc pode também destacar no título

3 - use o claude design para criar uma logo da empresa "Restaurante do Trabalhador" para colocar essa logo no canto superior esquerdo da tela. Dê prioridade as cores preto(que ja esta), laranja e amarelo em escala

4 - também Dê prioridade as cores preto(que ja esta), laranja e amarelo em escala para usar nos graficos e essas devem ser as cores padrão do dashboard e postiromente do slide

RESPOSTA ENTREGUE PELA IA:
1. `docs/guia_dashboard.md` reescrito para leigos: história do cliente, dicionário de termos, analogia da cozinha para bronze/silver/gold, passeio pela tela com quadros "Pedido × Entregue" citando PRD, spec e enunciado, a conta do score de Santa Rita, perguntas frequentes, quadro final com as 10 perguntas, as metas da seção 7 e a Etapa 7 do enunciado, e um roteiro de 1 minuto. Inclui o print `docs/img/painel_abertura.png`.
2. Filtros de UF e região removidos; título "Radar de Expansão · Paraíba". Divergência com o enunciado ("filtros por estado e região") registrada como D14 em `docs/decisions.md`; `spec.md` ajustado. Novo teste `test_foco_na_paraiba_sem_filtros_e_com_logo`.
3. Logo criada no canvas do Claude Design (https://claude.ai/artifact/BKjMj1crAjzsoiwF7GCvbz): engrenagem com prato quente, gradiente laranja e prato amarelo. Arquivos em `src/app/assets/` (logo.svg, logo_icone.svg, logo_fundo_claro.svg), exibida com `st.logo` no canto superior esquerdo e como ícone da aba.
4. Tema escuro padrão em `.streamlit/config.toml` (fundo #0B0B0B, destaque #F76707). Gráficos com a escala #F76707, #FFE066, #C2410C, #FFA94D, #8F8F8F, alternando claro e escuro para separar critérios vizinhos; validada em OKLab (vizinhos 21 a 39 em visão normal, ≥ 16,6 com daltonismo). Padrão para os slides em `docs/identidade_visual.md` (D15). Rótulos do score passaram a branco depois da conferência visual.

Testes: 39, OK (18 pulados por falta de PostgreSQL local). `.streamlit/secrets.toml` adicionado ao `.gitignore`.

AJUSTES REALIZADOS:
