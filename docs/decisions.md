# Registro de decisões do Radar de Expansão

Classificação e atualização em 02/12/2026. As referências superiores são o [enunciado](challange.md), para requisitos acadêmicos, e o [PRD](../prd.md), para regras de negócio. O [SPEC](../spec.md) detalha sua aplicação. Esta revisão não identificou conflito direto entre as duas fontes superiores.

| ID | Assunto e origem no SPEC | Classificação | Encaminhamento e justificativa |
|---|---|---|---|
| D01 | Ticket, turnos, critérios e pesos | Resolvida pelo PRD | Aplicar as definições das seções 2 e 5, preservando o caráter simulado. Aplicar também o piso de 30 mil, a exclusão das unidades atuais do ranking de expansão e as metas da seção 7. |
| D02 | Identidade das unidades atuais | Premissa complementar resolvida | João Pessoa (2507507) e Campina Grande (2504009), autorizadas em 02/12/2026 antes da execução do ranking. Os códigos constam no cadastro oficial da PB e em [configuração versionada](../config/unidades_simuladas.json). |
| D03 | Crescimento e escolha do ano industrial | Decisão técnica apoiada por exploração | Usar cinco anos com referência comum. A carga inicial tem base 2021 e população 2026. Se o ano-base exato faltar, marcar crescimento indisponível. |
| D04 | VAB, ano-base e cobertura industrial | Exploração concluída no recorte inicial | Usar 498 e 517, em mil reais na origem. As respostas confirmaram cobertura em 2021. Em cada carga futura, verificar a cobertura conjunta e conservar a mesma referência industrial para os candidatos. |
| D05 | Universo das ordenações | Decisão técnica | Ordenar as análises sobre o mesmo conjunto pontuável do ranking e identificar esse recorte. A tabela de indicadores preserva os dados dos demais municípios. Isso mantém as comparações consistentes com a base já servida pelo ranking. |
| D06 | Regra consolidada do sinal | Resolvida pelo PRD | Aplicar os rótulos e a contagem de indicadores favoráveis da seção 5. O sinal permanece fora do score. |
| D07 | Séries e agregações do sinal | Decisão técnica | Usar SGS 10813 para o câmbio e a média mensal das cotações. Usar a última meta Selic até o fim do mês e compor 12 variações mensais consecutivas da série obrigatória 7060/63 para operacionalizar a comparação da inflação. Essas escolhas aproveitam as séries obrigatórias e preservam a regra consolidada do PRD. |
| D08 | Cobertura do sinal | Dependente de exploração | Verificar calendários, completude das cotações, meses fechados e janela de coleta das duas referências. Até validar, usar a política do SPEC para insumo insuficiente e evitar estimar observações ausentes. |
| D09 | Normalização, semelhança e desempate | Decisão técnica | Manter o método já descrito no SPEC. Ele operacionaliza as notas de 0 a 100 e explicita casos de critério constante, limites de escala e empate. Versionar o método por publicação para garantir reprodução. |
| D10 | Sensibilidade | Decisão técnica | Manter 32 combinações extremas com as notas e o conjunto elegível fixos. Registrar o pior resultado e o cumprimento da meta do PRD. Resultado abaixo da meta é falha desse aceite e deve ficar visível. A execução técnica pode registrar os dados e o diagnóstico. |
| D11 | Protocolo retroativo | Decisão técnica | Reaplicar o piso do PRD e remover apenas a exclusão por unidade atual. Recalcular a escala no universo do cenário e excluir a própria referência da nota de semelhança da unidade avaliada. Registrar sucesso, falha ou inconclusivo. Se o piso ou a cobertura impedirem o teste, registrar o motivo e preservar a meta do terço superior. |
| D12 | Tipos da gold, linhagem e precedência | Decisão técnica | Detalhar tipos e nulabilidade a partir dos grãos já documentados. Preservar as referências de lotes usados por publicação e aplicar a precedência sob bloqueio para tornar cargas reproduzíveis e impedir regressão por retomada. Trata-se de detalhamento técnico que pode prosseguir. |
| D13 | n8n, host da CLI e banco publicado | Dependente de exploração | Validar SSH, conectividade com o banco hospedado, credenciais e propagação de falhas da CLI. A confirmação do ambiente condiciona a publicação real. Planejamento e validação local podem avançar. |
| D14 | Filtros de UF e região no painel (enunciado, Etapa 7) | Decisão humana, divergência registrada | Em 13/12/2026 o usuário decidiu retirar os filtros: o PRD (seção 6) limita esta versão à Paraíba, e os filtros teriam uma única opção cada. O título do painel passa a destacar "Paraíba". **Divergência:** o enunciado pede "filtros por estado e região"; na avaliação, explicar que o recorte é fixo por escopo do PRD. Para reverter, os campos `uf` e `regiao` continuam na gold. |
| D15 | Identidade visual | Decisão humana | Logo do Restaurante do Trabalhador e paleta preto, verde e azul vivos com prioridade para tons escuros, para o painel e os slides (definida em 13/12/2026 com laranja e amarelo e trocada a pedido do usuário). [Identidade visual](identidade_visual.md) |

## Trabalho que pode avançar

- Explorar os catálogos IBGE e BCB, guardar evidências de endpoints e amostras oficiais e medir cobertura por território e período.
- Detalhar bronze, modelo estrela, saídas gold, linhagem e contratos de carga, com testes planejados de nulos, falhas, revisões, retomada e precedência.
- Preparar cenários de teste de ranking, sensibilidade e validação retroativa com referências sintéticas identificadas.
- Planejar o workflow n8n, a prova de conectividade e o aceite do dashboard publicado.

D02 foi resolvida nesta etapa. A execução de produção ainda depende da revisão humana solicitada e a publicação real depende de ambiente autorizado.


## Evidências e encaminhamentos da exploração

- **D03–D04.** Para a carga inicial observada, usar população 2026, base 2021 e VAB 2021. O cruzamento confirmou 223 perfis completos e 17 candidatos após os filtros. Manter a janela de cinco anos como regra técnica e marcar crescimento indisponível se a base exata faltar. Metadados oficiais confirmam VAB total 498 e industrial 517, ambos em mil reais. O código 514 da primeira sondagem corresponde à participação da agropecuária no total nacional da atividade e fica descartado. O contrato usa 498 e 517.
- **D07–D08.** Fixar 7060/63 com categoria de índice geral no contexto e conservar a composição no sinal. A variável oficial 2265 serve para conferir divergências por arredondamento. A sondagem confirmou 24 meses de IPCA e a disponibilidade de observações SGS nas janelas consultadas. Para câmbio, calcular a média dos dias válidos de uma janela fechada consultada com sucesso e guardar quantidade e datas válidas. A verificação de sessões esperadas depende de calendário oficial aplicável.
- **D12.** Adotar manifesto imutável por publicação com versão de transformação, configuração e chaves de observação ligadas aos lotes bronze. Atualizar o apontador da publicação na mesma transação das saídas. [Contratos](data_contracts.md) · [Linhagem](data_lineage.md)
- **D13.** Manter PostgreSQL hospedado, n8n via SSH e Streamlit Community Cloud como desenho candidato. As provas de conectividade, capacidade e propagação de falhas aguardam ambiente autorizado. [Infraestrutura](infrastructure.md)

## Primeiras changes recomendadas

1. `ingestao-bronze-fontes-oficiais`. Catalogar séries, descobrir períodos, coletar por lote e preservar as respostas, com retomada verificável.
2. `modelo-estrela-silver`. Validar unidades, referências, dimensões, nulos e chaves naturais usando lotes bronze.
3. `gold-ranking-e-contexto`. Publicar indicadores, ranking e contexto mensal com manifesto, cenários sintéticos e testes de revisão.
4. `automacao-e-dashboard`. Agendar e verificar o n8n, acesso restrito à gold e publicação do Streamlit após disponibilização do ambiente autorizado.
