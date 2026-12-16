# Radar de Expansão — Restaurante do Trabalhador (PB)

Projeto de dados que recomenda municípios da Paraíba para a próxima unidade de uma rede fictícia de restaurantes populares. O radar cruza dados oficiais do IBGE e do Banco Central, calcula um ranking explicável e apresenta separadamente um sinal sobre o momento econômico.

> Cliente, ticket médio e unidades atuais são premissas simuladas do Data Challenge Xperiun — Fase 2. O ranking apoia a priorização de municípios; a escolha do imóvel e a validação da demanda no distrito industrial exigem pesquisa de campo.

## Dashboard

**Acesse o dashboard Streamlit:** link público pendente de publicação no Streamlit Community Cloud.

![Tela de abertura do dashboard](docs/img/painel_abertura.png)

A captura mostra a interface local validada. O painel ainda precisa ser publicado para substituir este aviso por um link público, conforme o [guia do dashboard](docs/guia_dashboard.md#pendências-e-próximos-passos).

## Cliente e problema

O cliente fictício é uma rede paraibana de restaurantes populares voltada a trabalhadores de polos industriais. A decisão de expansão era feita por experiência, sem uma comparação consistente das cidades. O Radar cruza dados oficiais para priorizar municípios e contextualizar se o cenário econômico favorece a abertura. O recorte e as regras de negócio estão detalhados no [PRD](prd.md).

## O que o projeto entrega

- **Top 10 municipal:** score de 0 a 100, posição e nota de cada critério; destaque para o Top 3 e explicação dos fatores mais relevantes.
- **Ranking explicável:** participação industrial (30%), tamanho da indústria (20%), população (20%), crescimento populacional (15%) e semelhança com as unidades simuladas (15%).
- **Filtros de elegibilidade:** municípios da Paraíba com população igual ou superior a 30 mil habitantes, excluindo João Pessoa e Campina Grande, definidas como unidades atuais simuladas.
- **Robustez:** 32 cenários com variação de ±20% dos pesos e validação retroativa das duas cidades de referência.
- **Indicadores municipais:** população, PIB, PIB per capita e crescimento, com os respectivos períodos de referência. PIB per capita é informativo e não compõe o score.
- **Contexto econômico nacional:** Selic, IPCA e dólar, com sinal separado do ranking para apoiar a decisão de quando expandir.
- **Atualização automatizada:** workflow n8n versionado para execução semanal do pipeline.

O recorte é fixo na Paraíba conforme o PRD. O painel não oferece filtros de estado e região, pois cada um teria apenas uma opção.

## Resultado validado

A publicação Gold documentada em `docs/validacao_gold.md` classificou 17 municípios elegíveis. Santa Rita, Cabedelo e Conde ocuparam as três primeiras posições. Nos 32 cenários de sensibilidade, os dez municípios permaneceram no Top 10. Na validação retroativa, João Pessoa ficou em 1º e Campina Grande em 2º, entre 19 municípios.

A atualização validada usou população de 2026, crescimento entre 2021 e 2026, VAB industrial de 2021 e PIB de 2023. O sinal econômico comparou outubro de 2026 com outubro de 2025 e foi favorável para expandir (3 de 3 indicadores). Esses valores descrevem a publicação documentada, não uma garantia de que a base permanece atualizada.

## Como funciona

```mermaid
flowchart LR
    IBGE[IBGE] --> B[Bronze: respostas originais e lotes]
    BCB[Banco Central] --> B
    B --> S[Silver: dados validados e organizados]
    S --> G[Gold: ranking, indicadores e sinal]
    G --> D[Dashboard Streamlit: leitura]
    N[n8n: agenda semanal] -. dispara .-> B
```

- **Bronze:** coleta e preserva respostas oficiais e proveniência dos lotes, com execução incremental, revisão e retomada.
- **Silver:** normaliza unidades e organiza dimensões, observações e evidências.
- **Gold:** publica indicadores, ranking, testes de robustez, validação retroativa e sinal econômico, com linhagem e publicação transacional.
- **Streamlit:** consulta as tabelas Gold por uma identidade de leitura (`radar_app`).
- **n8n:** workflow de atualização está em `n8n/n8n_radar_de_expansao_atualizacao_semanal.json`.

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| `src/ingestao/` | Coletor e CLI da camada Bronze |
| `src/transformacao/` | DDL e publicação Silver/Gold, regras de ranking e contexto macroeconômico |
| `src/app/` | Aplicação Streamlit e consultas de leitura |
| `tests/` | Testes de ingestão, transformações, publicação e painel |
| `config/unidades_simuladas.json` | Municípios de referência simulados |
| `n8n/` | Workflow semanal exportado e evidência de execução |
| `docs/` | Requisitos, decisões, contratos, guias e relatórios de validação |
| `openspec/` | Especificações e histórico das mudanças implementadas |
| `prompts/` | Registro das solicitações e respostas do projeto |

## Requisitos

- Python 3.12
- PostgreSQL compatível com os scripts SQL do projeto (validação registrada com PostgreSQL 17.9)
- Dependências Python listadas em `requirements.txt`
- Acesso de rede às APIs do IBGE e do Banco Central durante a ingestão

## Configuração local

Execute os comandos a partir da raiz deste repositório:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Configure as URLs PostgreSQL necessárias no `.env`. `DB_URL` é usada pela Bronze e pela criação do schema; `SILVER_DB_URL` é usada pela publicação Silver/Gold; `DB_READ_URL` é usada pelo Streamlit. Mantenha credenciais fora do controle de versão. Para Supabase, use TLS e uma conexão compatível com as operações transacionais e de bloqueio descritas em `docs/infrastructure.md`.

## Executar o pipeline

Aplique o schema Bronze com a identidade autorizada:

```sh
python -m src.ingestao --criar-schema
```

Carga inicial (exemplo cobrindo 2018–2026), incremental e retomada:

```sh
python -m src.ingestao --modo inicial --ano-inicio 2018 --ano-fim 2026
python -m src.ingestao --modo incremental
python -m src.ingestao --retomar ID_DA_EXECUCAO
```

Publique Bronze aceita na Silver e Gold. Passe uma ou mais execuções oficiais com `--execucao`; `--gold` publica Silver e Gold conjuntamente:

```sh
python -m src.transformacao --execucao UUID_BRONZE --gold
```

Para revisar períodos e séries específicos, veja os exemplos de CLI no README técnico em `docs/gold_operacao.md` e a referência completa do modelo em `spec.md`.

## Executar o dashboard

Com `DB_READ_URL` configurada para um papel com acesso somente de leitura à Gold:

```sh
python -m streamlit run src/app/app.py
```

A aplicação abre localmente em `http://localhost:8501`. Instruções de configuração do papel de leitura e publicação estão em `docs/infrastructure.md` e no guia do painel em `docs/guia_dashboard.md`.

## Testes

Com dependências instaladas, execute:

```sh
python -m unittest discover -s tests -v
```

Os testes que dependem de PostgreSQL exigem bancos descartáveis e variáveis de ambiente próprias conforme `docs/test_strategy.md`. A validação Gold registrada reporta 46 testes aprovados em PostgreSQL 17.9; a validação Silver registra 35 testes. Consulte os relatórios para ambiente, escopo e limitações de cada execução.

## Como usei IA neste projeto

A IA foi usada como parceira ao longo do planejamento, exploração, implementação e revisão. O processo foi conduzido com PRD, SPEC e regras do agente para orientar o trabalho; as decisões e os prompts estão versionados em `docs/decisions.md` e `prompts/`. As entregas foram conferidas com testes, validações de dados e revisão humana documentadas em `docs/validacao_*.md`. A IA apoiou a execução, mas requisitos, escolhas de negócio e resultados foram revisados pelo responsável pelo projeto.

## Documentação

- [PRD e regras de negócio](prd.md)
- [Especificação técnica](spec.md)
- [Decisões e pendências](docs/decisions.md)
- [Guia do dashboard](docs/guia_dashboard.md)
- [Validação da Bronze](docs/validacao_bronze.md)
- [Validação da Silver](docs/validacao_silver.md)
- [Homologação da Gold](docs/validacao_gold.md)
- [Contratos de dados](docs/data_contracts.md)
- [Linhagem de dados](docs/data_lineage.md)
- [Infraestrutura e publicação](docs/infrastructure.md)
- [Apresentação executiva](docs/apresentacao_radar_expansao.pdf)

## Status dos entregáveis do desafio

- **Repositório e documentação:** código, PRD, SPEC, instruções do agente, prompts, dependências e `.env.example` estão versionados.
- **Lakehouse:** Bronze, Silver e Gold foram implementadas e validadas no PostgreSQL/Supabase; consulte os relatórios de validação.
- **Automação:** workflow n8n exportado e captura de execução bem-sucedida estão em `n8n/`.
- **Dashboard:** aplicação e captura estão no repositório; a publicação pública no Streamlit Cloud e o link ainda estão pendentes.
- **Apresentação:** apresentação executiva disponível em `docs/apresentacao_radar_expansao.pdf`.

O enunciado também pede commits frequentes e descritivos. Isso é avaliado pelo histórico do Git, não pode ser comprovado apenas pelo conteúdo deste README.

## Escopo e limitações

O projeto indica municípios para investigação. Não seleciona terrenos, não verifica individualmente empresas ou refeitórios, e não substitui estudo de viabilidade financeira ou visitas aos distritos. PIB e VAB municipais são publicados com defasagem. O relatório Gold registra que a completude do câmbio em relação às sessões esperadas de negociação ainda não foi validada. A operação publicada deve exibir a data e as referências da última publicação válida.
