# Guia do painel — explicado para quem nunca viu um dashboard

Este guia explica o painel do **Radar de Expansão** do zero, sem termos técnicos, para que qualquer pessoa entenda o que aparece na tela e consiga explicar para outra. Em cada parte há um quadro **"Pedido × Entregue"**, que compara o que o [PRD](../prd.md) (o documento com os pedidos do cliente) solicitou com o que o painel mostra.

Os números são da atualização de 10/12/2026.

![Tela de abertura do painel](img/painel_abertura.png)

---

## 1. A história em 1 minuto

**Quem é o cliente?** Uma rede de **restaurantes populares de comida caseira**, o *Restaurante do Trabalhador*. Ela abre unidades **ao lado de distritos industriais** e serve café da manhã, almoço e jantar para quem trabalha nas fábricas. Hoje tem 2 unidades na Paraíba, em João Pessoa e Campina Grande (unidades simuladas para o desafio).

**Qual é o problema?** O dono sempre escolheu onde abrir "no olho": *"onde tem fábrica, tem cliente"*. A Paraíba tem **223 cidades**, e ele não tinha como comparar todas de forma justa.

**O que o painel responde?** Duas perguntas:

1. **Onde abrir?** Uma lista com as 10 melhores cidades, e as 3 primeiras em destaque.
2. **É hora de abrir?** Um sinal que diz se a economia do país está ajudando ou atrapalhando.

> **Pedido × Entregue**
> PRD, seção 7: *"o diretor de expansão, ao abrir o dashboard, entende em 30 segundos quais cidades priorizar e por quê."*
> ✅ A primeira tela já mostra o sinal da economia e as 3 cidades recomendadas, cada uma com o motivo em uma frase. Falta cronometrar com uma pessoa de verdade (ver seção 11).

---

## 2. Dicionário rápido

| Palavra | O que significa, em português simples |
|---|---|
| **Score** | A "nota final" da cidade, de 0 a 100. Quanto maior, mais a cidade combina com o restaurante |
| **Nota de um critério** | A nota da cidade em um assunto só (por exemplo, "tamanho da indústria"), também de 0 a 100 |
| **Peso** | Quanto cada assunto vale na nota final. Funciona como numa escola em que matemática vale mais que educação física |
| **VAB industrial** | Quanto dinheiro as fábricas da cidade produzem num ano. É o "tamanho da indústria" |
| **Peso da indústria (% do VAB)** | De tudo o que a cidade produz, quanto vem das fábricas. Mostra se a cidade "vive" da indústria |
| **PIB** | Tudo o que a cidade produz num ano, somando fábricas, comércio, serviços e agricultura |
| **PIB per capita** | O PIB dividido pelo número de moradores. Dá uma ideia de renda média |
| **Selic** | A taxa de juros básica do país. Juros altos deixam o empréstimo para abrir a loja mais caro |
| **IPCA** | A inflação oficial. Se sobe rápido, arroz, feijão e carne ficam mais caros |
| **Dólar** | Cotação da moeda americana. Se sobe, equipamentos de cozinha importados ficam mais caros |
| **IBGE e Banco Central** | Os órgãos do governo que publicam esses dados. O painel usa só dados oficiais |
| **Publicação** | Uma "fotografia" dos dados num dia. O painel sempre mostra a fotografia mais recente que deu certo |

---

## 3. De onde vêm os números (a cozinha por trás do painel)

Como o cliente é um restaurante, pense numa cozinha:

| Etapa | Na cozinha | No projeto |
|---|---|---|
| 1. Compra | Os ingredientes chegam do fornecedor | O sistema busca os dados no IBGE e no Banco Central |
| 2. Despensa (**bronze**) | Tudo é guardado do jeito que chegou, com nota fiscal | Os dados ficam guardados exatamente como vieram, para poder conferir depois |
| 3. Preparo (**silver**) | Lavar, cortar, separar e descartar o que veio estragado | Os dados são limpos, organizados e conferidos |
| 4. Prato pronto (**gold**) | O prato montado, pronto para servir | O ranking, o sinal da economia e os indicadores já calculados |
| 5. Garçom (**painel**) | Leva o prato até a mesa | O painel só **lê** o prato pronto. Ele não mexe na cozinha |

Dois cuidados importantes:

- **O painel só tem permissão de leitura.** Mesmo que alguém tente, ele não consegue alterar nem apagar nada no banco de dados.
- **Se uma atualização falhar, nada quebra.** O painel continua mostrando a última versão boa, como um restaurante que mantém o prato do dia anterior se a entrega de hoje atrasar.

> **Pedido × Entregue**
> PRD, seção 6: *"uso apenas de dados oficiais do IBGE e do Banco Central, atualizados automaticamente."*
> ✅ Só IBGE e Banco Central. A atualização automática semanal, pelo n8n, ainda está sendo montada (ver seção 11).

---

## 4. Passeio pela tela, de cima para baixo

### 4.1 Canto superior esquerdo: logo e "Atualização"

- **Logo do Restaurante do Trabalhador:** uma engrenagem em azul vivo, que representa a indústria, com um prato quente verde vivo dentro.
- **Publicação ativa e data:** de quando são os números que você está vendo.
- **Última tentativa:** o que aconteceu na última vez que o sistema tentou atualizar:
  - ✅ **publicou dados**: chegaram dados novos;
  - ⏸️ **sem dados novos**: o sistema olhou e não havia novidade (é a situação atual);
  - ⚠️ **falhou**: deu erro, e a versão anterior continua valendo.

Não há filtro de estado ou região: o estudo inteiro é sobre a **Paraíba**, por isso ela aparece no título.

> **Pedido × Entregue**
> Spec: *"o painel expõe a última publicação válida e o status da atualização."* ✅
> Enunciado do desafio: *"filtros por estado e região."* ⚠️ Os filtros foram retirados de propósito, porque o PRD limita esta versão à Paraíba e eles teriam uma opção só cada. A decisão está registrada como [D14](decisions.md). Vale explicar isso na apresentação.

### 4.2 Faixa colorida: "Momento econômico"

É a primeira coisa abaixo do título. Funciona como um **semáforo**:

| Cor | O que diz | Quando aparece |
|---|---|---|
| 🟢 Verde | **Favorável para expandir** | 2 ou 3 dos indicadores estão ajudando |
| 🟡 Amarelo | **Cautela** | Só 1 indicador ajuda |
| 🔴 Vermelho | **Esperar** | Nenhum ajuda |

Hoje está **🟢 verde, 3 de 3**: comparando outubro de 2026 com outubro de 2025, os juros caíram, a inflação desacelerou e o dólar caiu.

**Atenção:** o semáforo vale para o Brasil inteiro. Ele **não muda a ordem das cidades**. O ranking responde "onde?" e o semáforo responde "quando?".

> **Pedido × Entregue**
> PRD, seção 5: *"2 ou 3 indicadores favoráveis = favorável para expandir; 1 = cautela; nenhum = esperar."* ✅ A regra é exatamente essa.
> PRD, pergunta 9: *"é hora de abrir ou de esperar?"* ✅ Respondida na primeira tela.

### 4.3 Os 3 cartões: "Top 3 recomendados"

Cada cartão mostra:

1. **A posição e a cidade**;
2. **O score**, de 0 a 100;
3. **"Por quê"**: os dois assuntos em que a cidade mais ganhou pontos;
4. em letra menor, **os números reais** da cidade.

| | Cidade | Score | Por quê, em linguagem simples |
|---|---|---|---|
| 🥇 | **Santa Rita** | 97,3 | É a cidade onde a indústria pesa mais na economia e a que tem a maior indústria entre as candidatas |
| 🥈 | **Cabedelo** | 68,6 | A indústria pesa muito na economia e é grande, quase do tamanho da de Santa Rita |
| 🥉 | **Conde** | 59,6 | A indústria pesa muito na economia, e é a cidade que **mais cresce** em moradores |

Embaixo dos cartões há um lembrete: *o ranking indica onde olhar; a visita ao distrito industrial confirma.* Uma fábrica grande pode ter refeitório próprio, e isso só se descobre indo lá.

> **Pedido × Entregue**
> PRD, pergunta 9: *"quais 3 municípios são os melhores candidatos?"* ✅
> Spec: *"abrir com o Top 3 e os critérios que mais contribuíram para cada posição."* ✅
> PRD, riscos: *"indústrias grandes com refeitório próprio reduzem a demanda; confirmar em visita."* ✅ Avisado na tela.

---

## 5. Aba "Top 10 e robustez"

### 5.1 O gráfico de barras coloridas

Cada barra é uma cidade, e **o comprimento total é o score**. A barra é dividida em 5 pedaços coloridos, um para cada assunto avaliado. **Quanto maior o pedaço, mais pontos a cidade ganhou naquele assunto.**

| Cor | Assunto | Vale até |
|---|---|---|
| 🟩 Verde vivo | Peso da indústria | 30 pontos |
| 🔵 Azul vivo | Tamanho da indústria | 20 pontos |
| 🟢 Verde aceso | Tamanho do mercado (moradores) | 20 pontos |
| 🟦 Azul médio | Crescimento da cidade | 15 pontos |
| ⬛ Cinza escuro | Semelhança com as unidades atuais | 15 pontos |

**Exemplo de leitura:** em Conde, o pedaço verde aceso (moradores) praticamente não aparece. Conde tem a indústria forte e cresce rápido, mas é **a menor** das candidatas, com 30 mil habitantes. Por isso fica em 3º, e não em 2º.

Passe o mouse sobre um pedaço para ver a nota, o peso e os pontos.

### 5.2 A tabela "Notas e valores brutos"

Mostra as mesmas cidades em números: o score, as **5 notas** e os **valores reais** (quanto da economia é indústria, quanto a indústria produz, quantos moradores, quanto cresceu).

- **"Ordenar por":** reorganiza a lista por assunto. Por exemplo, "qual cidade mais cresceu?" (resposta: Conde, +20,1% em 5 anos).
- **"Mostrar todos os 17 classificados":** mostra além do Top 10.

> **Pedido × Entregue**
> PRD, pergunta 1: *"quais 10 municípios têm o maior score?"* ✅ Gráfico e tabela.
> PRD, perguntas 2 a 5 (peso da indústria, maior indústria, quem mais cresceu, quem mais se parece com as unidades atuais): ✅ uma opção de "Ordenar por" para cada.
> PRD, seção 7: *"cidades do Top 10 com a nota de cada critério visível: 100%."* ✅ As 5 notas aparecem para todas.

### 5.3 "Robustez do ranking": dá para confiar?

Os pesos (30%, 20%...) foram uma escolha. E se o dono achar que a indústria deveria valer um pouco menos? O painel faz **dois testes de confiança**:

**Teste 1: mexer nos pesos.** É como mudar o peso das matérias de uma prova e ver se os melhores alunos continuam os melhores. O sistema testou **32 combinações**, aumentando ou diminuindo cada peso em 20%.
- **Meta do PRD:** pelo menos 7 das 10 cidades continuam no Top 10.
- **Resultado:** em **todas as 32**, as **10 cidades continuaram**. O ranking é muito estável.

**Teste 2: o método reconhece o que já deu certo?** O sistema coloca de volta no ranking as duas cidades onde o restaurante já funciona e vê onde elas ficam.
- **Meta do PRD:** ficar no terço de cima.
- **Resultado:** **João Pessoa ficou em 1º e Campina Grande em 2º**, de 19 cidades. O método aponta exatamente o tipo de cidade onde o negócio já funciona.

> **Pedido × Entregue**
> PRD, pergunta 10 e seção 7: *"≥ 7 das 10 cidades permanecem no Top 10 com ±20% nos pesos."* ✅ 10 de 10 no pior caso.
> PRD, seção 7: *"as 2 cidades atuais, se incluídas, ficam no terço superior."* ✅ 1º e 2º.

### 5.4 "Cobertura e municípios fora do ranking"

Explica por que só 17 das 223 cidades disputam o ranking:

| Situação | Cidades | Por quê |
|---|---|---|
| Têm menos de 30 mil moradores | 204 | Movimento insuficiente para manter café, almoço e jantar |
| Já têm o restaurante | 2 (João Pessoa e Campina Grande) | Abrir outra unidade ali roubaria clientes da que já existe |
| **Disputam o ranking** | **17** | |

> **Pedido × Entregue**
> PRD, seção 5: *"população ≥ 30 mil"* e *"exclui os municípios onde a rede já opera."* ✅ Os dois filtros aplicados e explicados na tela.

---

## 6. Aba "Indicadores municipais"

Uma tabela com **todas as 223 cidades** da Paraíba, inclusive as que não entraram no ranking. Para cada uma: moradores, PIB, PIB per capita e crescimento, **cada número com o ano ao lado**. Use a caixa de busca para achar uma cidade pelo nome.

Por que mostrar o ano? O IBGE demora cerca de **2 anos** para publicar o PIB das cidades. Quem lê precisa saber se o número é recente ou antigo.

O **PIB per capita** aparece só como informação e **não entra no score**: o prato é popular, e o cliente é o trabalhador, não o morador de renda alta.

> **Pedido × Entregue**
> Enunciado: *"os indicadores de cada município (população, PIB, PIB per capita)."* ✅
> PRD, seção 5: *"o PIB per capita aparece no dashboard como informação, mas não entra no score."* ✅
> PRD, riscos: *"mostrar o ano de referência de cada dado no dashboard."* ✅

---

## 7. Aba "Cenário econômico"

Aqui está o "porquê" do semáforo da seção 4.2. São três quadros, um por indicador:

| Indicador | Hoje (out/2026) | Em 12 meses | O que isso significa para o restaurante |
|---|---|---|---|
| **Juros (Selic)** | 13,75% ao ano | caiu 1,25 ponto | ✅ Pegar empréstimo para abrir a loja ficou mais barato |
| **Inflação (IPCA, 12 meses)** | 4,63% | caiu 0,05 ponto | ✅ Menos pressão no preço do arroz, feijão e carne |
| **Dólar** | R$ 5,13 | caiu R$ 0,26 | ✅ Fogão, chapa e geladeira industrial importados ficam mais baratos |

Aqui, **cair é bom**. Por isso a seta para baixo aparece em verde.

Abaixo há **três gráficos** com os últimos 24 meses:

- **Selic:** em forma de escada, porque os juros só mudam nas reuniões do Banco Central;
- **IPCA:** uma barra por mês, com a inflação daquele mês;
- **Dólar:** a média de cada mês.

O botão **"Ver a tabela mensal"** mostra os mesmos números em tabela.

> **Pedido × Entregue**
> Enunciado: *"o contexto macroeconômico (Selic, câmbio, IPCA ao longo do tempo)."* ✅
> PRD, perguntas 6, 7 e 8: *"a Selic subiu ou caiu? O IPCA está acelerando? O dólar subiu?"* ✅ Cada uma respondida com valor, variação e leitura para o restaurante.

---

## 8. Aba "Histórico"

Escolha uma **cidade** e um **assunto** (moradores, PIB, PIB per capita, tamanho da indústria ou peso da indústria) para ver a evolução ano a ano. A régua "Anos" aproxima um período.

Serve para responder perguntas como *"Santa Rita está crescendo ou foi um ano bom?"*.

> **Pedido × Entregue**
> Spec: *"série histórica, mantendo o filtro de ano no histórico."* ✅

---

## 9. Aba "Como o ranking é calculado"

É a "receita" do ranking, para o dono confiar no resultado. Em 4 passos:

1. **Começa com as 223 cidades** da Paraíba.
2. **Tira** as que têm menos de 30 mil moradores e as que já têm restaurante. Sobram 17.
3. **Dá uma nota de 0 a 100 em cada assunto**, comparando as 17 entre si: a melhor ganha 100, a pior ganha 0 e as outras ficam no meio, proporcionalmente.
4. **Faz a média ponderada**: cada nota é multiplicada pelo seu peso e tudo é somado.

**Por que esses pesos?** O PRD dá **50% para a indústria** (é onde o modelo de negócio nasceu), **35% para o tamanho e o crescimento da cidade** (clientes fora das fábricas também) e **15% para a semelhança** com as cidades onde já deu certo.

**A conta de Santa Rita, passo a passo:**

| Assunto | Nota | × Peso | = Pontos |
|---|---|---|---|
| Peso da indústria | 100 | × 30% | 30,0 |
| Tamanho da indústria | 100 | × 20% | 20,0 |
| Tamanho do mercado | 100 | × 20% | 20,0 |
| Crescimento | 92,8 | × 15% | 13,9 |
| Semelhança | 88,8 | × 15% | 13,3 |
| **Score** | | | **97,3** |

Santa Rita tirou a nota máxima em três dos cinco assuntos. Por isso está tão à frente.

A aba também lista as **limitações**, com honestidade:

- o dado mais recente da indústria por cidade é de **2021**;
- o **Distrito Industrial Metropolitano** é novo e ainda não aparece nos dados oficiais, então fica como **oportunidade a acompanhar**;
- o cliente e as unidades atuais são simulados para o desafio.

> **Pedido × Entregue**
> Enunciado: *"uma explicação simples de como o ranking foi calculado."* ✅
> PRD, seção 5: critérios, pesos, filtros e notas de 0 a 100. ✅ Iguais ao PRD.
> PRD, riscos: *"distritos novos: sinalizar no dashboard como oportunidade a acompanhar."* ✅ Aparece nesta aba.

---

## 10. Perguntas que alguém leigo costuma fazer

**"Por que João Pessoa e Campina Grande não aparecem no ranking?"**
Porque o restaurante **já está lá**. Abrir outra unidade na mesma cidade roubaria clientes da que já existe. Elas só aparecem no teste de confiança, onde ficaram em 1º e 2º.

**"Santa Rita com 97 quer dizer 97% de chance de dar certo?"**
Não. O score **compara** as cidades entre si. Diz que Santa Rita é a que mais combina com o perfil do restaurante entre as 17 candidatas, não uma probabilidade de sucesso.

**"O sinal verde quer dizer que é para abrir amanhã?"**
Quer dizer que a economia está **ajudando**: juros, inflação e dólar caíram. A decisão final ainda depende da visita ao distrito industrial e da conta financeira, que estão fora deste projeto.

**"Por que usar dado da indústria de 2021?"**
Porque é o mais recente que o IBGE publicou **com a separação por setor**. Os anos de 2022 e 2023 saíram sem essa separação. O painel mostra o ano para ninguém se enganar.

**"E se os dados mudarem?"**
O painel busca a versão mais recente a cada 10 minutos. Quando a atualização automática estiver ligada, os números se renovam sozinhos.

---

## 11. Quadro final: o que foi pedido e o que foi entregue

### Perguntas de negócio do PRD (seção 4)

| # | Pergunta | Onde está no painel | Status |
|---|---|---|---|
| 1 | Quais 10 cidades têm o maior score? | Aba Top 10: gráfico e tabela | ✅ |
| 2 | Onde a indústria pesa mais na economia? | Tabela, ordenar por "Peso da indústria" | ✅ |
| 3 | Onde está a maior indústria? | Tabela, ordenar por "Tamanho da indústria" | ✅ |
| 4 | Quem mais cresceu em moradores? | Tabela, ordenar por "Crescimento" | ✅ |
| 5 | Quem mais se parece com as cidades atuais? | Tabela, ordenar por "Semelhança" | ✅ |
| 6 | A Selic subiu ou caiu? | Aba Cenário econômico | ✅ |
| 7 | O IPCA está acelerando? | Aba Cenário econômico | ✅ |
| 8 | O dólar subiu? | Aba Cenário econômico | ✅ |
| 9 | Quais as 3 melhores e é hora de abrir? | Primeira tela: semáforo e 3 cartões | ✅ |
| 10 | O Top 10 aguenta mudar os pesos em ±20%? | Aba Top 10, "Robustez" | ✅ |

### Metas do PRD (seção 7)

| Meta | Resultado | Status |
|---|---|---|
| Identificar o Top 3 e o motivo em até 30 segundos | A primeira tela foi feita para isso | ⏳ Cronometrar com uma pessoa |
| Nota de cada critério visível para 100% do Top 10 | As 5 notas para todas as cidades | ✅ |
| Atualização semanal sem ninguém mexer | Painel pronto; automação n8n em construção | ⏳ |
| ≥ 7 das 10 cidades estáveis com ±20% nos pesos | 10 de 10 em todos os 32 testes | ✅ |
| Cidades atuais no terço superior | 1º e 2º de 19 | ✅ |
| Entrega até 20/12/2026 | Em andamento | ⏳ |

### Pedidos do enunciado do desafio (Etapa 7)

| Pedido | Status |
|---|---|
| Ranking de municípios para o cliente | ✅ |
| Filtros por estado e região | ⚠️ Retirados por decisão do projeto: o estudo é só da Paraíba ([D14](decisions.md)) |
| Indicadores de cada município (população, PIB, PIB per capita) | ✅ |
| Selic, câmbio e IPCA ao longo do tempo | ✅ |
| Explicação simples do cálculo | ✅ |
| Publicar no Streamlit Cloud com link público | ⏳ Ainda não feito |

---

## 12. Roteiro para explicar em 1 minuto

> "O Restaurante do Trabalhador quer abrir mais uma unidade na Paraíba, perto de fábricas. Pegamos dados oficiais do IBGE e do Banco Central e comparamos as 223 cidades do estado. Ficaram de fora as cidades pequenas demais e as que já têm restaurante. As 17 restantes receberam nota em cinco assuntos, sendo metade do peso para a indústria.
>
> O resultado: **Santa Rita, Cabedelo e Conde** são as melhores apostas. Santa Rita está muito à frente, porque tem a maior indústria e a indústria pesa muito na economia dela. Testamos mudar os pesos de 32 jeitos diferentes, e as 10 primeiras continuaram as mesmas.
>
> E o momento é bom: juros, inflação e dólar caíram no último ano, então o semáforo está verde. O próximo passo é visitar os distritos industriais dessas cidades para confirmar o movimento."

---

## Para quem vai mexer no painel

- Rodar: dentro de `radar-expansao/`, ativar o venv (`.\.venv\Scripts\Activate.ps1`) e executar `python -m streamlit run src/app/app.py`.
- Código: [src/app/app.py](../src/app/app.py) (tela) e [src/app/dados.py](../src/app/dados.py) (leitura da gold).
- Testes: `python -m unittest tests.test_app`.
- Cores e logo: [identidade_visual.md](identidade_visual.md).
