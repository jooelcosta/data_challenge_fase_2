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
