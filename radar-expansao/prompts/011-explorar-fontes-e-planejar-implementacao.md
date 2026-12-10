## Prompt original

Autorizo a utilização dos seguintes municípios como unidades simuladas da rede:

- João Pessoa — código IBGE 2507507.
- Campina Grande — código IBGE 2504009.

Valide os códigos no cadastro oficial do IBGE e registre essa decisão no docs/decisions.md, no SPEC.md e na configuração do projeto, quando aplicável.



Essas unidades são premissas simuladas, definidas antes da execução do ranking.



Com esse bloqueio resolvido, prossiga autonomamente com as seguintes atividades:

1. Exploração das APIs do IBGE e Banco Central.
2. Validação dos endpoints, variáveis, períodos, unidades de medida e cobertura.
3. Exploração da infraestrutura necessária para execução, armazenamento, automação e publicação.
4. Detalhamento dos contratos de dados.
5. Definição da linhagem entre bronze, silver e gold.
6. Preparação de cenários de teste com dados sintéticos e resultados esperados calculados independentemente.
7. Planejamento da automação e publicação.
8. Resolução das decisões técnicas pendentes com base nas evidências coletadas.

Registre os resultados em:

- docs/api_exploration.md
- docs/infrastructure.md
- docs/data_contracts.md
- docs/data_lineage.md
- docs/test_strategy.md
- docs/decisions.md



Está autorizada a criação e execução de scripts exploratórios na pasta exploration/, mas não a implementação do pipeline de produção, contratação de serviços ou criação de recursos externos sem autorização.



Não invente resultados de exploração, testes ou validações.



Não interrompa atividades independentes por pendências que afetem apenas uma parte do projeto.



Ao finalizar, apresente um relatório consolidado contendo:

- Atividades executadas.
- Evidências coletadas.
- Decisões técnicas tomadas.
- Arquivos criados e alterados.
- Riscos identificados.
- Pendências remanescentes.
- Recomendações para as primeiras changes do OpenSpec.

Aguarde a revisão humana antes de iniciar a implementação de produção.

## Resposta da IA

Validei **João Pessoa (2507507)** e **Campina Grande (2504009)** no cadastro oficial do IBGE e na resposta da API de Localidades. Registrei as duas como unidades simuladas, definidas antes do ranking. O bloqueio de identificação das unidades foi resolvido. [Cadastro oficial do IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php) · [Configuração](config/unidades_simuladas.json)

## Evidências e decisões

- **APIs.** Após a restrição inicial de DNS do sandbox, a sondagem final obteve **15 respostas HTTP 200**. Foram verificados os códigos, unidades, períodos e a cobertura do recorte consultado. O cruzamento de população 2026 e 2021 com VAB 2021 encontrou **223 perfis completos**, incluindo as duas referências, e **17 candidatos** após aplicar o piso populacional e excluir as unidades simuladas. Esse resultado verifica cobertura para pontuação. [Exploração das APIs](docs/api_exploration.md) · [Log HTTP](exploration/api_probe.jsonl)
- **Séries e períodos.** O SPEC fixa `5938/498` para VAB total e `5938/517` para VAB industrial. Ambos tiveram cobertura em 2021, enquanto 2022 e 2023 retornaram apenas valores não numéricos para essas duas variáveis. A janela demográfica de cinco anos foi confirmada no recorte inicial. Se o ano-base exato faltar em uma carga futura, o crescimento ficará indisponível. O IPCA teve 24 meses consecutivos na amostra, e as séries SGS 432 e 10813 retornaram observações nas janelas consultadas. [SPEC](spec.md) · [Decisões](docs/decisions.md)
- **Contratos e linhagem.** Detalhei chaves, tipos, nulabilidade e estados da bronze, silver e gold. Cada publicação terá um manifesto ligando a configuração efetiva e os insumos aos lotes bronze. O apontador da versão válida será atualizado na mesma transação das saídas. [Contratos](docs/data_contracts.md) · [Linhagem](docs/data_lineage.md)
- **Testes e infraestrutura.** As seis verificações sintéticas passaram, incluindo score calculado por contribuição, 32 cenários de sensibilidade e limite do terço superior. A primeira execução detectou um erro na soma esperada do score, corrigido para **51,875**. Documentei a operação com PostgreSQL hospedado, n8n via SSH e Streamlit Community Cloud. A conectividade e a execução no ambiente hospedado ainda precisam ser verificadas. [Estratégia de testes](docs/test_strategy.md) · [Resultado dos testes](exploration/synthetic_results.txt) · [Infraestrutura](docs/infrastructure.md)

## Riscos e pendências

O VAB setorial de 2021 limita a atualidade da leitura industrial. A cobertura cambial observada ainda precisa ser confrontada com um calendário oficial de sessões. A execução hospedada depende de ambiente autorizado e de provas de conectividade, permissões, capacidade e propagação de falhas. Os testes de integração e o ranking final ficam para a etapa de implementação.

## Arquivos e próximas changes

Atualizei o `spec.md` e o `docs/decisions.md`. Criei os cinco relatórios técnicos vinculados acima, a configuração `config/unidades_simuladas.json`, os scripts e logs em `exploration/` e o [registro do pedido](prompts/011-explorar-fontes-e-planejar-implementacao.md).

A sequência recomendada para o OpenSpec é **`ingestao-bronze-fontes-oficiais` → `modelo-estrela-silver` → `gold-ranking-e-contexto` → `automacao-e-dashboard`**. Cada change tem seu recorte no registro de decisões. [Changes recomendadas](docs/decisions.md#primeiras-changes-recomendadas)

`git diff --check` passou e os hashes do PRD e do enunciado permaneceram idênticos. A etapa ficou restrita à exploração e ao planejamento. Aguardo a revisão humana antes de iniciar a implementação de produção.

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
