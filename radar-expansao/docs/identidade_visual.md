# Identidade visual — Restaurante do Trabalhador

Padrão de cores e logo do painel e da apresentação executiva (decisão [D15](decisions.md)). Use estes valores nos slides para que tudo pareça um só produto.

## Logo

Uma engrenagem em azul vivo, que representa os polos industriais, envolve um prato quente verde vivo servido ao trabalhador.

| Arquivo | Quando usar |
|---|---|
| [logo.svg](../src/app/assets/logo.svg) | Fundo escuro. É a logo do canto superior esquerdo do painel |
| [logo_fundo_claro.svg](../src/app/assets/logo_fundo_claro.svg) | Fundo claro: slides brancos, documentos, impressão |
| [logo_icone.svg](../src/app/assets/logo_icone.svg) | Só o símbolo: aba do navegador, barra lateral recolhida, capa dos slides |

A logo e a paleta também estão no canvas do Claude Design: <https://claude.ai/artifact/BKjMj1crAjzsoiwF7GCvbz>.

A apresentação executiva (6 slides) já segue este padrão: <https://claude.ai/artifact/MmrvmSqP31Tsei4bSgzKEw>. Nos slides, os cards de destaque usam o degradê `#1238C8` → `#006B2E` (azul vivo escuro para verde escuro), e os demais cards um degradê sutil `#18202E` → `#101712` sobre o fundo preto.

## Cores da interface

| Cor | Hex | Uso |
|---|---|---|
| Preto | `#0B0B0B` | Fundo do painel e dos slides |
| Grafite | `#1A1A1A` | Cards, barra lateral e tabelas |
| Branco quente | `#F5F5F5` | Texto principal |
| Azul vivo | `#3D7EFF` | Destaque: botões, abas, links e gráficos de uma série só (Selic, IPCA, dólar, histórico) |
| Verde vivo | `#00D45A` | Prato da logo e realces |

## Cores dos gráficos (sempre nesta ordem)

Verde e azul vivos, com prioridade para tons escuros, e cinza escuro. A ordem segue os critérios do ranking: a mesma cor representa sempre o mesmo critério, em qualquer gráfico ou slide.

| Ordem | Critério | Peso | Fundo escuro | Fundo claro |
|---|---|---|---|---|
| 1 | Peso da indústria | 30% | `#00A83E` verde vivo | `#007E33` |
| 2 | Tamanho da indústria | 20% | `#2F5BFF` azul vivo | `#2F5BFF` |
| 3 | Tamanho do mercado | 20% | `#00D45A` verde aceso | `#00A83E` |
| 4 | Crescimento | 15% | `#0078E8` azul médio | `#0050B3` |
| 5 | Semelhança | 15% | `#5E5E5E` cinza escuro | `#4A4A4A` |

Por que há um verde mais aceso no meio: no fundo preto, cor escura demais some. Toda cor precisa de pelo menos 3:1 de contraste com o fundo, e cores vizinhas precisam se distinguir, inclusive para quem tem daltonismo. Só com tons escuros, o verde e o azul ficariam parecidos para quem não enxerga bem o vermelho e o verde; o verde aceso na 3ª posição resolve isso. Verificação em OKLab: contraste de 3,0 a 9,9 com o fundo; diferença entre vizinhos de 21,6 a 44,8 em visão normal e no mínimo 10,1 com daltonismo simulado (mínimos: 3:1, 15 e 8). A versão para fundo claro também passa, com contraste de 3,2 a 8,9.

Os gráficos de uma série só usam azul, e não verde, porque no painel o verde também é a cor do semáforo "favorável".

## Cores de status (não usar nos gráficos)

O sinal econômico mantém verde, amarelo e vermelho do próprio Streamlit (favorável, cautela, esperar), sempre com ícone e texto. Essas cores indicam estado e não representam critérios.

## Onde está configurado

- Tema do painel: [.streamlit/config.toml](../.streamlit/config.toml). No deploy do Streamlit Community Cloud, conferir se o tema foi aplicado; se o painel abrir com as cores padrão, copiar a pasta `.streamlit/` para a raiz do repositório.
- Cores dos gráficos e logo: `PALETA` e `st.logo` em [src/app/app.py](../src/app/app.py).
