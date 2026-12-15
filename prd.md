# PRD — Radar de Expansão: Restaurante do Trabalhador (PB)

29/11/2026 · Luan Rodrigues

## Resumo executivo

O Radar de Expansão vai indicar **os 10 municípios da Paraíba com maior potencial para a próxima unidade** de uma rede de restaurantes populares que funciona ao lado de distritos industriais por três horas em cada período de refeição. O ranking prioriza cidades com forte presença industrial e população trabalhadora, e vem acompanhado de um sinal sobre o momento econômico para expandir.

- **Entrega principal:** Top 10 municípios com um score de potencial (0–100) e a nota de cada critério.
- **Sinal de momento:** se juros, inflação e câmbio favorecem abrir agora ou esperar.
- **Premissa:** o cliente é fictício (Data Challenge Xperiun, Fase 2); dados internos do restaurante são simulados.

## 1. O que o cliente quer

O cliente quer saber **em qual município da Paraíba abrir a próxima unidade, perto de um polo industrial, e se este é um bom momento**, com base em dados oficiais, e não só na experiência do dono.

- Uma lista curta e justificada de cidades candidatas.
- Entender **por que** cada cidade ficou bem ou mal colocada.
- Uma leitura simples do cenário econômico: custo do crédito, preço dos alimentos e dos equipamentos.
- Um radar que se atualize sozinho e sirva para as próximas aberturas.

## 2. Quem é o cliente e qual é a vertical

O cliente é uma rede de **restaurantes populares de comida caseira e reforçada para o trabalhador**, que abre suas unidades em distritos industriais e atende por três horas em cada período de refeição. A vertical é **franquia/rede de alimentação**. A rede é atendida pela Bússola Pública com o produto Radar de Expansão.

| Atributo | Definição para o projeto (premissa a validar) |
| --- | --- |
| Modelo | Restaurante popular de comida caseira e reforçada: prato feito, self-service e marmita |
| Localização | Dentro ou ao lado de distritos e polos industriais |
| Funcionamento | 3 horas para o café da manhã, 3 horas para o almoço e 3 horas para o jantar/ceia, acompanhando os turnos das fábricas (9 horas de atendimento por dia) |
| Público-alvo | Trabalhadores da indústria de todos os turnos, motoristas e prestadores de serviço do entorno |
| Ticket médio | R$ 18–28 por refeição (simulado) |
| Formas de venda | Balcão, vale-refeição (PAT) e convênios com empresas sem refeitório próprio |
| Unidades atuais | 2, em municípios da Paraíba com distrito industrial (simulado) |
| Decisor | Dono / diretor de expansão |

## 3. Qual problema ele tem hoje

O dono sempre escolheu o local pela própria experiência (“onde tem fábrica, tem cliente”), mas não tem como comparar de forma objetiva as cidades da Paraíba para saber onde esse modelo rende mais.

- **Muitas opções:** são 223 municípios e vários distritos industriais em expansão no estado (João Pessoa, Campina Grande, Conde, Patos, Sousa, Cajazeiras, Guarabira e o novo Distrito Industrial Metropolitano).
- **Nem todo polo industrial serve:** indústria grande costuma ter refeitório próprio; o melhor mercado está onde há muitas empresas e trabalhadores que comem fora.
- **Movimento nas três refeições:** a operação depende de demanda suficiente em cada período de atendimento.
- **Momento ignorado:** juros altos encarecem a abertura, e a inflação dos alimentos aperta a margem de um prato de preço baixo.
- **Dados existem, mas nunca foram cruzados:** IBGE e Banco Central publicam o necessário, sem nenhuma organização para essa decisão.

## 4. Perguntas de negócio que o projeto vai responder

A pergunta-mãe é: **“Quais 10 municípios da Paraíba têm o maior potencial para a próxima unidade do restaurante do trabalhador?”**

**Sobre os municípios**

1. Quais 10 municípios da Paraíba têm o maior score de potencial para a nova unidade?
2. Em quais municípios a indústria tem maior peso na economia local?
3. Quais municípios têm a maior indústria em valor absoluto, ou seja, mais fábricas e trabalhadores?
4. Quais municípios mais cresceram em população nos últimos anos?
5. Quais municípios mais se parecem com as 2 cidades onde a rede já tem sucesso?

**Sobre o momento econômico**

6. A Selic subiu ou caiu nos últimos 12 meses? Está mais caro financiar a abertura?
7. O IPCA está acelerando? Isso pressiona o custo de arroz, feijão e carne e o preço do prato?
8. O dólar subiu? Isso encarece equipamentos de cozinha industrial importados?

**Decisão**

9. Quais 3 municípios são os melhores candidatos, e é hora de abrir ou de esperar?
10. O Top 10 continua estável se os pesos dos critérios mudarem ±20%?

## 5. Critérios do ranking e por quê

O score dá o maior peso à **presença industrial (50%)**, depois a **tamanho e crescimento da população (35%)**, e usa a **semelhança com as unidades atuais (15%)** para reforçar o perfil que já deu certo. Renda alta não é prioridade: o prato é popular e o cliente é o trabalhador.

**Filtros (antes do score)**

- Universo: os 223 municípios da Paraíba.
- População ≥ 30 mil habitantes: garante movimento suficiente para sustentar os três turnos.
- Exclui os municípios onde a rede já opera (evita canibalização nesta rodada).

**Critérios ponderados**

| Critério | O que mede | Fonte | Peso | Por que entra |
| --- | --- | --- | --- | --- |
| Peso da indústria | Participação da indústria na economia do município (%) | IBGE — PIB dos Municípios | 30% | Mostra se a cidade vive da indústria, que é onde o modelo nasceu e funciona |
| Tamanho da indústria | Valor gerado pela indústria (R$) | IBGE — PIB dos Municípios | 20% | Indústria maior = mais fábricas e mais trabalhadores para servir nos 3 turnos |
| Tamanho do mercado | População residente estimada | IBGE — Estimativas de população | 20% | Garante clientela também fora das fábricas: moradores, motoristas e serviços |
| Crescimento | Crescimento % da população | IBGE — Estimativas de população | 15% | Cidade crescendo atrai novas empresas e novos trabalhadores |
| Semelhança | Proximidade do perfil (indústria, população e crescimento) com as 2 cidades atuais | IBGE | 15% | Reaproveita o que já deu certo para a marca |

Cada critério vira uma nota de 0 a 100, comparando os municípios elegíveis entre si, e o score final é a soma de cada nota multiplicada pelo seu peso. O PIB per capita aparece no dashboard como informação, mas não entra no score.

**Momento econômico: sinal à parte (fora do score)**

Juros, inflação e câmbio valem igual para todo o país, então não mudam a ordem das cidades. Eles geram um sinal separado de “abrir agora ou esperar”:

| Indicador | Fonte | Leitura para o restaurante |
| --- | --- | --- |
| Selic | Banco Central | Em queda nos últimos 12 meses = financiar a abertura fica mais barato |
| IPCA (inflação) | IBGE | Desacelerando = menos pressão no custo dos alimentos e no preço do prato |
| Dólar | Banco Central | Em queda = equipamentos de cozinha industrial importados mais baratos |

Regra do sinal: 2 ou 3 indicadores favoráveis = “favorável para expandir”; 1 = “cautela”; nenhum = “esperar”. Pesos e regra são uma proposta inicial, a validar com o dono e testar com a variação de ±20% nos pesos.

## 6. Escopo: dentro e fora

O projeto entrega **a recomendação de quais cidades priorizar e quando expandir**; a escolha do terreno dentro do distrito industrial e a operação da nova unidade ficam fora.

| Dentro do escopo | Fora do escopo |
| --- | --- |
| Ranking dos municípios da Paraíba com score e nota por critério | Escolha do terreno ou imóvel dentro do distrito industrial |
| Sinal de momento econômico (juros, inflação e câmbio) | Levantamento empresa a empresa dos distritos industriais |
| Uso apenas de dados oficiais do IBGE e do Banco Central, atualizados automaticamente | Fontes privadas ou cadastros de empresas (CNPJ, Google, preço de aluguel) |
| Dashboard publicado para o diretor de expansão, com a explicação do ranking | Contratos de convênio com indústrias e credenciamento no PAT |
| Documentação do projeto e apresentação executiva de até 6 slides | Viabilidade financeira, cardápio e escala de turnos da nova unidade |
| Municípios da Paraíba | Outros estados nesta versão |

## 7. Como saber que o projeto deu certo

O projeto dá certo se o diretor de expansão, ao abrir o dashboard, entende **em 30 segundos quais cidades priorizar e por quê**, e se o radar continua atualizado sem ninguém mexer.

| Métrica | Meta |
| --- | --- |
| Tempo para o diretor identificar o Top 3 e o motivo | ≤ 30 segundos |
| Cidades do Top 10 com a nota de cada critério visível | 100% |
| Atualização dos dados sem intervenção manual | Semanal |
| Estabilidade do ranking com ±20% nos pesos | ≥ 7 das 10 cidades permanecem no Top 10 |
| Validação retroativa: as 2 cidades atuais, se incluídas, ficam bem colocadas | No terço superior do ranking |
| Entrega completa | Até 20/12/2026 |

Depois da abertura, fora do prazo do desafio, o sucesso de negócio seria a nova unidade atingir ≥ 80% do faturamento médio das unidades atuais no 6º mês, com movimento nas três refeições.

## Premissas, riscos e próximos passos

O maior risco de negócio é uma cidade industrial ter fábricas grandes com refeitório próprio, o que reduz a demanda; por isso o ranking indica onde olhar, e a visita ao distrito confirma.

**Premissas**

- Cliente, ticket e unidades atuais são simulados para o desafio.
- A unidade atende por três horas em cada período de refeição (café da manhã, almoço e jantar/ceia), totalizando nove horas por dia.
- O ranking escolhe o município; o distrito e o ponto exatos são definidos depois, em campo.

**Riscos e mitigação**

| Risco | Mitigação |
| --- | --- |
| Indústrias grandes com refeitório próprio reduzem a demanda | Confirmar em visita quantas empresas do distrito não têm refeitório |
| Pouco movimento na madrugada | Usar o histórico das unidades atuais para dimensionar os turnos |
| Emprego industrial cai em períodos de crise | Acompanhar o sinal de momento econômico antes de abrir |
| Dados oficiais com atraso (o PIB municipal sai cerca de 2 anos depois) | Mostrar o ano de referência de cada dado no dashboard |
| Distritos novos ainda não aparecem nos dados (ex.: Distrito Industrial Metropolitano) | Sinalizar no dashboard como oportunidade a acompanhar |
| Inflação dos alimentos aperta a margem de um prato barato | Acompanhar o IPCA no sinal de momento |

**Próximos passos**

1. Validar com o dono os critérios, os pesos e as premissas (ticket, turnos, unidades atuais).
2. Escrever o spec.md e o agents.md a partir deste PRD.
3. Construir o pipeline de dados e o ranking.
4. Publicar o dashboard e apresentar a recomendação.
