# Descrição do Desafio

Toda rede que cresce enfrenta a mesma pergunta: onde abrir a próxima unidade?
A farmácia que quer sair da capital. A academia que quer chegar ao interior. A franquia de alimentação que precisa escolher 5 cidades para o próximo ano.

Na maioria das empresas, essa decisão é tomada no feeling. "Aquela cidade parece estar crescendo." "Um conhecido disse que lá tem movimento." "O concorrente abriu, então deve ser bom."

Só que os dados para responder essa pergunta existem. São públicos. São gratuitos. E estão disponíveis por API:

- O IBGE publica população, PIB e indicadores de todos os 5.570 municípios do Brasil.
- O Banco Central publica juros, câmbio e inflação, atualizados diariamente.

O problema não é falta de dados e sim a falta de engenharia de dados.

Quem consegue capturar essas fontes, organizar em camadas, cruzar as informações e entregar uma resposta clara para a pergunta de negócio tem uma vantagem absurda.

Esse é o pano de fundo do seu segundo Projeto Integrador.

E aqui tem uma diferença importante em relação ao Projeto 1: vocês vão construir este projeto usando IA como parceira de desenvolvimento. Do jeito que os times de dados mais avançados já trabalham hoje. Com planejamento documentado, regras claras para a IA e um processo que qualquer pessoa consegue auditar.

## 🎙️ Antes de começar

Reserve uma hora para explorar as duas APIs. Não precisa entender tudo. Abra os links no navegador, veja o formato da resposta, teste alguns parâmetros.

- 🔗 Datacast: <https://drive.google.com/drive/folders/1Y4DkhM6jogKHOl1GLMFlKtQlohWoUsmC>

- 🔗 API do IBGE (documentação): <https://servicodados.ibge.gov.br/api/docs>

- 🔗 API do Banco Central (SGS): <https://dadosabertos.bcb.gov.br>

## O Cenário

Você continua na Bússola Pública, a consultoria de inteligência que você conheceu no Projeto 1. Depois do sucesso do pipeline legislativo, o CEO te chama de novo:

> "Temos um novo produto: o Radar de Expansão. Redes de varejo e serviços querem saber onde abrir as próximas unidades. Hoje eles decidem no achismo. Quero um sistema que puxe os dados oficiais do IBGE e do Banco Central, organize tudo, e entregue um ranking claro de municípios para cada cliente. E quero isso rodando sozinho."

Você assume e descobre o cenário:

- Os dados do IBGE vêm em JSON aninhado, com períodos e localidades misturados na mesma estrutura.
- A API do IBGE tem limite de volume por requisição. Pedir muitos anos e várias variáveis para os 5.570 municípios numa chamada só derruba a resposta.
- Valores ausentes chegam como "-" ou "..." no lugar de número.
- Cada fonte tem uma periodicidade diferente: população e PIB são anuais, juros e câmbio são diários.
- Nada está organizado. Não existe histórico, não existe modelo, não existe padrão.

É nesse ambiente que você vai operar.

## Escolha o seu cliente

Antes de qualquer código, escolha o cliente do seu Radar de Expansão. Algumas opções:

- Rede de farmácias
- Rede de academias
- Franquia de alimentação
- Rede de clínicas odontológicas
- Rede de pet shops
- Escolas de idiomas

Ou proponha outro. A escolha é livre, e mais de um squad pode escolher a mesma opção.

O cliente escolhido define a pergunta de negócio e os critérios do ranking. Uma academia talvez priorize cidades populosas com PIB per capita alto. Uma farmácia talvez priorize cidades médias que estão crescendo. Você define os critérios e justifica no `prd.md`.

## Perguntas guia

Para ajudar a nortear, aqui vão alguns exemplos de perguntas simples que esses dados já conseguem responder. São só exemplos. Use como ponto de partida e adapte para o seu cliente.

### Sobre os municípios (IBGE):

- Quais são os 10 municípios mais populosos do meu estado?
- Quais municípios mais cresceram em população nos últimos anos?
- Quais municípios têm o maior PIB per capita?
- Quais cidades médias (por exemplo, entre 100 e 500 mil habitantes) têm PIB per capita acima da média do estado?
- Qual região do Brasil concentra mais municípios com PIB per capita alto?

### Sobre o cenário econômico (Banco Central e IBGE):

- A Selic subiu ou caiu nos últimos 12 meses? Está mais caro financiar a abertura de uma nova unidade?
- A inflação (IPCA) está acelerando ou desacelerando?
- O dólar subiu? Isso encarece equipamentos ou produtos importados que o meu cliente usa?

### Juntando as duas coisas:

- Se eu tivesse que abrir 5 unidades no próximo ano, quais municípios seriam os melhores candidatos?
- O momento econômico favorece expandir agora ou esperar?

> 💡 Não precisa responder todas. Escolha as que fazem sentido para o seu cliente e coloque no `prd.md`.

## A Missão

Construir um Lakehouse com camadas bronze, silver e gold, alimentado por duas APIs públicas, construído com IA e entregue em um dashboard no Streamlit.

São oito etapas.

## Etapa 1: Planejamento com IA (antes de qualquer código)

Aqui começa o que diferencia este projeto. Antes de escrever uma linha de código, você vai criar o repositório no GitHub e escrever três documentos. Use a IA (Claude, ChatGPT, Cursor, Claude Code ou a que preferir) para ajudar a escrever, mas revise tudo. Você é o responsável pelo conteúdo.

### `prd.md` (Product Requirements Document): o que o cliente quer.

- Quem é o cliente e qual é a vertical escolhida.
- Qual problema ele tem hoje.
- Quais perguntas de negócio o projeto vai responder (ex: "Quais 10 municípios de MG têm o maior potencial para uma nova academia?").
- Quais critérios entram no ranking e por quê.
- O que está dentro e o que está fora do escopo.
- Como saber que o projeto deu certo.

### `spec.md` (Especificação Técnica): como você vai construir.

- Diagrama da arquitetura (bronze → silver → gold → Streamlit).
- Quais endpoints e parâmetros de cada API você vai usar.
- Modelo das tabelas em cada camada (colunas, tipos, relacionamentos).
- Regras de transformação de bronze para silver e de silver para gold.
- Como vai lidar com o limite da API do IBGE (divisão das chamadas).
- Como vai funcionar a carga de dados novos.
- Stack utilizada e como rodar o projeto.

### `agents.md` (Regras da casa para a IA): como a IA deve trabalhar no seu repositório.

- Estrutura de pastas do projeto e o que vai em cada uma.
- Convenções de nomes (tabelas, colunas, arquivos, funções).
- O que a IA sempre deve fazer (ex: ler o `prd.md` e o `spec.md` antes de qualquer tarefa).
- O que a IA nunca deve fazer (ex: apagar dados da bronze, colocar chaves de acesso no código, alterar o modelo sem atualizar o `spec.md`).
- Padrão de mensagens de commit.

### pasta `prompts/`: o registro do seu processo.

- Salve os principais prompts que você usou em cada etapa.
- Para cada um: o prompt, o que a IA entregou e o que você precisou ajustar.

Sugestão de estrutura do repositório:

```text
radar-expansao/
├── README.md
├── prd.md
├── spec.md
├── agents.md
├── prompts/
├── src/
│   ├── ingestao/
│   ├── transformacao/
│   └── app/          (Streamlit)
├── n8n/              (workflow exportado)
├── requirements.txt
├── .env.example
└── .gitignore
```

> 💡 Quem documenta antes de codar retrabalha menos. E quando a IA tem regras claras, ela erra muito menos. O `agents.md` não é burocracia. É o manual de instruções do seu parceiro de desenvolvimento.

## Etapa 2: Exploração das APIs

Entenda o terreno antes de construir.

### API do IBGE (servicodados.ibge.gov.br):

- Localidades (`/api/v1/localidades`): regiões, estados e municípios com seus códigos. É a base das suas dimensões.
- Agregados (`/api/v3/agregados`): os indicadores. Cada tabela tem um código, e você consulta por variável, período e localidade.

Dados mínimos obrigatórios do IBGE:

- População residente estimada por município (agregado 6579, variável 9324).
- PIB dos Municípios (agregado 5938, variável 37, valor em mil reais).
- IPCA mensal do Brasil (agregado 7060, variável 63).

Exemplo de chamada (população de todos os municípios de MG em 2024):

```text
https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2024/variaveis/9324?localidades=N6[N3[31]]
```

Atenção a duas pegadinhas reais:

- A estimativa de população não existe para todos os anos (consulte `/api/v3/agregados/6579/periodos` para ver quais estão disponíveis).
- O PIB dos Municípios sai com cerca de dois anos de atraso. O ano mais recente não vai bater com o ano da população.

### API do Banco Central (api.bcb.gov.br):

O padrão de chamada é sempre o mesmo:

```text
https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial=dd/MM/aaaa&dataFinal=dd/MM/aaaa
```

Dados mínimos obrigatórios do Banco Central:

- Meta da Selic (série 432).
- Taxa de câmbio do dólar (série 10813).

> Atenção: para essas séries diárias, as datas são obrigatórias e cada chamada aceita no máximo 10 anos de intervalo. Sem data ou com intervalo maior, a API devolve erro.

Você pode adicionar outros indicadores das duas fontes se fizerem sentido para o seu cliente.

> 💡 Teste as chamadas no navegador primeiro. Depois em Python. Entenda o formato da resposta antes de pensar em tabelas.

## Etapa 3: Camada Bronze (dado bruto)

Construa o script de ingestão em Python que:

- Faça as chamadas às duas APIs usando a biblioteca `requests`.
- Divida as chamadas grandes do IBGE em lotes (por exemplo, um ano ou um estado por vez) para não estourar o limite da API.
- Trate erros simples (`try/except`) para quando a API der timeout ou retornar erro.
- Salve a resposta exatamente como veio, sem nenhuma transformação, no schema bronze do banco.

Cada registro na bronze deve guardar:

- A resposta original (o JSON inteiro, em uma coluna do tipo `jsonb`).
- De qual fonte veio (IBGE ou BCB).
- Qual endpoint e quais parâmetros foram usados.
- A data e hora da ingestão.

### 📌 Onde hospedar seu Lakehouse:

Use o Supabase (<https://supabase.com>), PostgreSQL gerenciado com plano gratuito. Crie três schemas no mesmo banco: bronze, silver e gold.
Alternativas: Neon (<https://neon.tech>) ou Railway (<https://railway.app>).

> 💡 A bronze é o seu cofre. Se qualquer coisa der errado nas camadas de cima, você recomeça daqui sem chamar a API de novo.

## Etapa 4: Camada Silver (dado tratado)

Transforme o JSON bruto em tabelas organizadas. Aqui entra tudo o que você aprendeu de Pandas e SQL:

- "Achate" o JSON aninhado do IBGE: cada linha deve ser uma combinação de localidade + período + valor.
- Converta os tipos: datas como data, valores como número.
- Troque os valores ausentes ("-", "...") por nulo.
- Padronize os códigos de município, estado e região para que as fontes se conectem.
- Remova registros duplicados.

Organize em um modelo estrela:

- Dimensões: regiões, estados, municípios, calendário.
- Fatos: indicadores municipais (população, PIB), indicadores macroeconômicos (Selic, câmbio, IPCA).

> 💡 Na silver, o dado deixa de ser "o que a API mandou" e passa a ser "o que o negócio entende".

## Etapa 5: Camada Gold (dado pronto para consumo)

Crie as tabelas que respondem às perguntas do seu `prd.md`. Cada tabela da gold deve ter um propósito claro.

No mínimo:

- `gold.indicadores_municipio`: uma linha por município, com população, PIB, PIB per capita e crescimento da população.
- `gold.ranking_expansao`: o ranking de municípios para o seu cliente, com a nota de cada critério e a nota final. Os critérios e pesos são os que você definiu no `prd.md`.
- `gold.contexto_macro`: a evolução mensal de Selic, câmbio e IPCA, para mostrar o cenário econômico.

> 💡 Se uma tabela da gold não responde nenhuma pergunta do `prd.md`, ela não deveria estar lá.

## Etapa 6: Automação com n8n

Monte um workflow no n8n que mantenha o Radar atualizado sem ninguém mexer:

- O workflow roda em um agendamento (por exemplo, toda segunda-feira).
- Verifica se existem dados novos nas APIs, comparando com o último período já salvo no banco.
- Busca apenas o que é novo e atualiza as três camadas.

Você pode chamar seus scripts Python a partir do n8n ou fazer as chamadas direto pelo n8n. O importante é rodar do início ao fim sozinho.

> 💡 O n8n tem integração nativa com Postgres e Supabase. Você consegue consultar o último período salvo direto pelo workflow.

## Etapa 7: Dashboard no Streamlit

Construa uma aplicação Streamlit que leia as tabelas da gold e mostre:

- O ranking de municípios para o seu cliente, com filtros por estado e região.
- Os indicadores de cada município (população, PIB, PIB per capita).
- O contexto macroeconômico (Selic, câmbio, IPCA ao longo do tempo).
- Uma explicação simples de como o ranking foi calculado.

Faça o deploy gratuito no Streamlit Cloud (<https://streamlit.io/cloud>) para ter um link público.

> 💡 Pense no diretor de expansão do seu cliente abrindo esse link. Em 30 segundos ele precisa entender quais cidades priorizar e por quê.

## Etapa 8: GitHub e README

O projeto inteiro versionado, com:

- Commits frequentes e descritivos (não vale um único commit "projeto final").
- `.gitignore` correto e um `.env.example` (nunca suba chaves de acesso).
- `requirements.txt` com as bibliotecas usadas.
- README com: o problema, o cliente escolhido, a arquitetura, prints do Streamlit, link do app publicado, como rodar o projeto e uma seção "Como eu usei IA neste projeto".

## Entregáveis

- ✅ Repositório no GitHub com o código, `prd.md`, `spec.md`, `agents.md`, pasta `prompts/` e README completo.
- ✅ Banco no Supabase (ou similar) com as três camadas populadas: bronze, silver e gold.
- ✅ Workflow n8n exportado (.json) e salvo no repositório, com print de uma execução bem-sucedida.
- ✅ Dashboard Streamlit publicado, com link público no README.
- ✅ Apresentação executiva (até 6 slides) no estilo pitch:
  - O cliente e o problema dele.
  - Como o Radar de Expansão resolve.
  - A arquitetura (bronze → silver → gold).
  - O ranking final e o que ele recomenda.
  - Como a IA foi usada na construção.
  - Próximos passos.

## Avaliação

Sua entrega será medida em seis dimensões:

- **Planejamento:** O `prd.md`, o `spec.md` e o `agents.md` são claros e específicos do seu projeto?
- **Arquitetura:** As três camadas estão implementadas de forma coerente? Dá para rastrear o dado da gold até a bronze?
- **Funcionamento:** O pipeline roda do início ao fim sem quebrar, com as duas APIs?
- **Automação:** O n8n atualiza os dados sozinho?
- **Entrega de valor:** O ranking responde à pergunta do cliente? O Streamlit é claro e utilizável?
- **Uso de IA:** A pasta `prompts/` e o README mostram um processo real de construção com IA?

## ⚠️ Erros comuns que você deve evitar

- Começar pelo código. Primeiro o `prd.md`, o `spec.md` e o `agents.md`. Depois o código.
- Docs genéricos. Se o seu `prd.md` serve para qualquer projeto, ele não serve para o seu.
- Pedir tudo ao IBGE numa chamada só (todos os municípios, todos os anos, várias variáveis). A API devolve erro. Divida em lotes.
- Transformar o dado na ingestão. A bronze guarda o dado como veio. A transformação é na silver.
- Gold sem propósito. Cada tabela da gold responde a uma pergunta do `prd.md`.
- Ranking sem justificativa. Se você não explica os critérios e os pesos, o cliente não confia na recomendação.
- Copiar e colar da IA sem revisar. A IA acelera, mas a responsabilidade pelo resultado é sua.
- Deixar o n8n para a última semana. Automação é parte central do projeto.
- Subir chave de acesso no GitHub. Use `.env` e `.gitignore` sempre.

## 📂 Materiais de apoio

- 🔗 API do IBGE (documentação geral): <https://servicodados.ibge.gov.br/api/docs>
- 🔗 API de Localidades do IBGE: <https://servicodados.ibge.gov.br/api/docs/localidades>
- 🔗 API de Agregados do IBGE: <https://servicodados.ibge.gov.br/api/docs/agregados?versao=3>
- 🔗 SIDRA (para encontrar tabelas e variáveis): <https://sidra.ibge.gov.br>
- 🔗 Dados abertos do Banco Central: <https://dadosabertos.bcb.gov.br>
- 🔗 Exemplo de chamada BCB (Selic): <https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json&dataInicial=01/01/2023&dataFinal=31/12/2023>
- 🔗 PostgreSQL gratuito (recomendado): <https://supabase.com>
- 🔗 Alternativas Postgres: <https://neon.tech> | <https://railway.app>
- 🔗 Streamlit Cloud (deploy gratuito): <https://streamlit.io/cloud>

## Recado Final

No Projeto 1, vocês aprenderam a puxar dado de uma API e guardar num banco. Era o começo.

Agora o nível é outro.

Agora vocês vão planejar como um time profissional, construir com IA como parceira, organizar o dado em camadas, cruzar duas fontes oficiais e entregar uma resposta clara para uma pergunta real de negócio: onde abrir a próxima unidade.

Isso não é mais exercício de aula. É exatamente o tipo de projeto que faz um recrutador parar no seu GitHub. Porque ele mostra três coisas que o mercado procura: você sabe construir um pipeline, sabe trabalhar com IA de forma organizada e sabe transformar dado em decisão.

Encare como se a cliente existisse de verdade e o diretor de expansão estivesse esperando o seu link na sexta-feira.
Porque, no fim, vai estar mesmo.
