## Prompt original

tenho um projeto que será usado como referencia para montar esse. Preciso que clone ele em um lugar estrategico para que o agente consiga visualizar, mapear e preencher o documento spec.md seguindo a instrução a seguir:

**spec.md (Especificação Técnica):** como você vai construir.

- Diagrama da arquitetura (bronze → silver → gold → Streamlit).
- Quais endpoints e parâmetros de cada API você vai usar.
- Modelo das tabelas em cada camada (colunas, tipos, relacionamentos).
- Regras de transformação de bronze para silver e de silver para gold.
- Como vai lidar com o limite da API do IBGE (divisão das chamadas).
- Como vai funcionar a carga de dados novos.
- Stack utilizada e como rodar o projeto.

link do projeto: [https://github.com/jooelcosta/data_challenge_fase_1.git](https://github.com/jooelcosta/data_challenge_fase_1.git)

seu objetivo é clonar o repositório dentro desse projeto para servir como referencia, mapear a estrutura e tecnologia utilizadas no projeto clonado e preencher o documento spec.md seguindo as premissas informadas

## Resposta da IA

Clonei a fase 1 em [referencias/data_challenge_fase_1](/Users/mac/www/data_challenge_fase_2/radar-expansao/referencias/data_challenge_fase_1), no commit 92bb922, e configurei o .gitignore para manter o clone fora do versionamento do projeto principal.

Preenchi o [spec.md](/Users/mac/www/data_challenge_fase_2/radar-expansao/spec.md) com o mapeamento da referência, o diagrama bronze → silver → gold → Streamlit, os endpoints do IBGE, os modelos de tabelas, as regras de transformação, a divisão das chamadas em lotes, a carga incremental e os comandos de execução.

Como o prd.md está vazio, assumi população estimada e PIB municipal como indicadores iniciais. Confirmei os códigos e as unidades nos metadados oficiais do IBGE. O pipeline e a automação n8n estão especificados para implementação futura.

Também salvei o [prompt deste pedido](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/003-mapear-referencia-e-escrever-spec.md).

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
