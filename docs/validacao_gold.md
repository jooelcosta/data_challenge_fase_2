# Homologação da Gold

10/12/2026 · Supabase existente · publicação ativa `6ab7428f-aa96-48c1-a91b-79c5b953f7a1`

**Resultado.** Publicação técnica concluída. Os 32 cenários preservaram os dez municípios do Top 10. As duas unidades simuladas ficaram no terço superior. O sinal econômico foi favorável para expandir.

## Aprovação humana

Em 10/12/2026, a validação humana foi concluída por auditoria independente dos CSVs exportados da Silver e da Gold. Foram recalculados e aprovados a elegibilidade, a normalização min-max, as notas dos critérios, os scores, a ordenação do ranking, os 32 cenários de sensibilidade, a validação retroativa, os indicadores municipais, as agregações macroeconômicas e o sinal econômico.

## Testes e confronto com os requisitos

- `python -m unittest discover -s tests -v` executou **46 testes**, todos aprovados e sem skips, em quatro bancos descartáveis PostgreSQL 17.9. O transporte das integrações Bronze foi controlado. O teste Gold verificou rollback entre escrita e promoção, preservação da última versão válida, idempotência, concorrência, precedência de execução antiga, revisão com ausência e reprodução em banco separado.
- `openspec validate implement-gold --strict` passou. As 18 tarefas estão concluídas. As quatro especificações Gold foram integradas às especificações principais. O OpenSpec validou as seis especificações do projeto e arquivou a [change](../openspec/changes/archive/2026-12-10-implement-gold/).
- A revisão do PRD, SPEC, AGENTS, contratos e deltas confirmou o piso inclusivo de 30 mil, a exclusão das duas unidades, os cinco pesos aprovados e o sinal econômico fora do score. Os seis grãos foram confrontados com as chaves do DDL e o SQL de conferência retornou zero duplicatas.
- A regressão da Bronze confirma que lote histórico aceito só é reutilizado quando a execução oficial também está aceita. Os metadados Silver usam os lotes Bronze existentes, incluindo períodos publicados, janelas e os lotes de cadastro. A publicação tem UUID próprio e permissões específicas. A reexecução com os mesmos insumos preservou a publicação ativa.
- A primeira tentativa oficial expôs uma falha de tipo em critérios não constantes: o min-max dividia uma fração por `Decimal`. Antes da repetição, o Supabase mostrou zero publicações Gold, zero evidências Silver novas e os mesmos 5.575 fatos municipais e 1.254 nacionais. A normalização passou a converter os operandos antes da subtração e da divisão. Uma regressão com dados decimais não constantes passou antes da nova publicação.
- Uma conferência independente em Python padrão leu os CSVs e recompôs a elegibilidade, a normalização, as cinco notas e o score de todos os classificados, os 32 cenários, o retroativo e a série e o sinal macro. As comparações usaram frações e os valores originais exportados da Silver, sem importar o código de transformação.

## Contagens e referências

| Tabela | Linhas |
| --- | --- |
| `gold.contexto_macro` | 24 |
| `gold.indicadores_municipio` | 223 |
| `gold.painel_municipal_anual` | 2007 |
| `gold.publicacao` | 1 |
| `gold.ranking_expansao` | 223 |
| `gold.sinal_economico` | 1 |
| `gold.tentativa` | 2 |
| `gold.validacao_ranking` | 33 |
| `silver.cadastro_evidencia` | 1 |
| `silver.calendario` | 737 |
| `silver.dependencia_evidencia` | 8 |
| `silver.evidencia` | 115 |
| `silver.indicador` | 4 |
| `silver.municipio` | 223 |
| `silver.observacao` | 5575 |
| `silver.observacao_macro` | 1254 |
| `silver.regiao` | 1 |
| `silver.uf` | 1 |

As contagens do ranking, sinal e validação correspondem à versão ativa. A tabela `gold.ativa` tem uma linha. O CSV de publicação contém o manifesto ativo. A população do ranking usa **2026** e o crescimento usa **2021–2026**. O VAB usa **2021**. O PIB corrente usa **2023**. O PIB per capita corrente usa **2021**, último ano comum com população positiva e PIB no município. O painel cobre **2018–2026**. A série macro cobre **2024-11 a 2026-10**.

## Elegibilidade e Top 10

| Situação | Municípios |
| --- | --- |
| Classificados | 17 |
| abaixo_do_piso | 204 |
| unidade_atual | 2 |

**Municípios elegíveis em ordem:** Santa Rita, Cabedelo, Conde, Queimadas, Guarabira, Patos, Pedras de Fogo, Sousa, Mamanguape, Cajazeiras, Catolé do Rocha, Bayeux, São Bento, Sapé, Pombal, Esperança, Monteiro.

A lista nominal de todos os municípios avaliados e seus motivos está em [gold_ranking_expansao.csv](validacao_gold_csv/gold_ranking_expansao.csv).

Pesos aprovados, aplicados em todas as linhas: participação industrial **30%**, VAB industrial **20%**, população **20%**, crescimento **15%** e semelhança **15%**. Os valores exibidos estão arredondados. A ordenação usa o score exato.

| Pos. | Município | IBGE | Indústria (%) | VAB indústria (R$) | VAB total (R$) | População | Crescimento (%) | Nota participação | Nota VAB | Nota população | Nota crescimento | Nota semelhança | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Santa Rita | 2513703 | 25,4987 | 567.741.000,00 | 2.226.546.000,00 | 162.488 | 17,6656 | 100,0000 | 100,0000 | 100,0000 | 92,8488 | 88,8378 | 97,2530 |
| 2 | Cabedelo | 2503209 | 21,7925 | 541.835.000,00 | 2.486.336.000,00 | 71.364 | 2,2803 | 81,8358 | 95,1794 | 30,9886 | 48,4768 | 77,0702 | 68,6164 |
| 3 | Conde | 2504603 | 25,3143 | 241.363.000,00 | 953.466.000,00 | 30.446 | 20,1452 | 99,0960 | 39,2680 | 0,0000 | 100,0000 | 47,0930 | 59,6463 |
| 4 | Queimadas | 2512507 | 20,7393 | 112.383.000,00 | 541.884.000,00 | 51.156 | 15,2474 | 76,6741 | 15,2676 | 15,6844 | 85,8744 | 50,7989 | 49,6936 |
| 5 | Guarabira | 2506301 | 14,4131 | 214.143.000,00 | 1.485.753.000,00 | 60.265 | 1,4750 | 45,6694 | 34,2029 | 22,5830 | 46,1545 | 54,6281 | 40,1754 |
| 6 | Patos | 2510808 | 9,8476 | 173.028.000,00 | 1.757.064.000,00 | 108.416 | -0,3218 | 23,2938 | 26,5523 | 59,0494 | 40,9725 | 54,9426 | 38,4957 |
| 7 | Pedras de Fogo | 2511202 | 16,0070 | 96.753.000,00 | 604.441.000,00 | 31.549 | 10,2842 | 53,4812 | 12,3592 | 0,8353 | 71,5605 | 51,2263 | 37,1013 |
| 8 | Sousa | 2516201 | 13,0778 | 148.524.000,00 | 1.135.695.000,00 | 70.247 | 0,3572 | 39,1252 | 21,9926 | 30,1427 | 42,9306 | 51,0234 | 36,2577 |
| 9 | Mamanguape | 2508901 | 14,8955 | 107.584.000,00 | 722.258.000,00 | 47.200 | 3,9991 | 48,0337 | 14,3746 | 12,6884 | 53,4341 | 49,6084 | 35,2791 |
| 10 | Cajazeiras | 2503704 | 10,9165 | 117.305.000,00 | 1.074.563.000,00 | 66.976 | 7,0314 | 28,5328 | 16,1835 | 27,6654 | 62,1795 | 51,1159 | 34,3239 |

## Sensibilidade

Cada linha altera independentemente os cinco pesos em ±20% e normaliza a soma para 100%. O Top 10 e os pesos precisos estão no [CSV dos cenários](validacao_gold_csv/gold_validacao_ranking.csv). A ordem dos pesos na tabela é participação, VAB, população, crescimento e semelhança.

| Cenário | Pesos efetivos (%) | Interseção com Top 10 | Resultado |
| --- | --- | --- | --- |
| sens_12_12_12_12_12 | 30,00 / 20,00 / 20,00 / 15,00 / 15,00 | 10 | sucesso |
| sens_12_12_12_12_8 | 31,58 / 21,05 / 21,05 / 15,79 / 10,53 | 10 | sucesso |
| sens_12_12_12_8_12 | 31,58 / 21,05 / 21,05 / 10,53 / 15,79 | 10 | sucesso |
| sens_12_12_12_8_8 | 33,33 / 22,22 / 22,22 / 11,11 / 11,11 | 10 | sucesso |
| sens_12_12_8_12_12 | 32,14 / 21,43 / 14,29 / 16,07 / 16,07 | 10 | sucesso |
| sens_12_12_8_12_8 | 33,96 / 22,64 / 15,09 / 16,98 / 11,32 | 10 | sucesso |
| sens_12_12_8_8_12 | 33,96 / 22,64 / 15,09 / 11,32 / 16,98 | 10 | sucesso |
| sens_12_12_8_8_8 | 36,00 / 24,00 / 16,00 / 12,00 / 12,00 | 10 | sucesso |
| sens_12_8_12_12_12 | 32,14 / 14,29 / 21,43 / 16,07 / 16,07 | 10 | sucesso |
| sens_12_8_12_12_8 | 33,96 / 15,09 / 22,64 / 16,98 / 11,32 | 10 | sucesso |
| sens_12_8_12_8_12 | 33,96 / 15,09 / 22,64 / 11,32 / 16,98 | 10 | sucesso |
| sens_12_8_12_8_8 | 36,00 / 16,00 / 24,00 / 12,00 / 12,00 | 10 | sucesso |
| sens_12_8_8_12_12 | 34,62 / 15,38 / 15,38 / 17,31 / 17,31 | 10 | sucesso |
| sens_12_8_8_12_8 | 36,73 / 16,33 / 16,33 / 18,37 / 12,24 | 10 | sucesso |
| sens_12_8_8_8_12 | 36,73 / 16,33 / 16,33 / 12,24 / 18,37 | 10 | sucesso |
| sens_12_8_8_8_8 | 39,13 / 17,39 / 17,39 / 13,04 / 13,04 | 10 | sucesso |
| sens_8_12_12_12_12 | 22,22 / 22,22 / 22,22 / 16,67 / 16,67 | 10 | sucesso |
| sens_8_12_12_12_8 | 23,53 / 23,53 / 23,53 / 17,65 / 11,76 | 10 | sucesso |
| sens_8_12_12_8_12 | 23,53 / 23,53 / 23,53 / 11,76 / 17,65 | 10 | sucesso |
| sens_8_12_12_8_8 | 25,00 / 25,00 / 25,00 / 12,50 / 12,50 | 10 | sucesso |
| sens_8_12_8_12_12 | 24,00 / 24,00 / 16,00 / 18,00 / 18,00 | 10 | sucesso |
| sens_8_12_8_12_8 | 25,53 / 25,53 / 17,02 / 19,15 / 12,77 | 10 | sucesso |
| sens_8_12_8_8_12 | 25,53 / 25,53 / 17,02 / 12,77 / 19,15 | 10 | sucesso |
| sens_8_12_8_8_8 | 27,27 / 27,27 / 18,18 / 13,64 / 13,64 | 10 | sucesso |
| sens_8_8_12_12_12 | 24,00 / 16,00 / 24,00 / 18,00 / 18,00 | 10 | sucesso |
| sens_8_8_12_12_8 | 25,53 / 17,02 / 25,53 / 19,15 / 12,77 | 10 | sucesso |
| sens_8_8_12_8_12 | 25,53 / 17,02 / 25,53 / 12,77 / 19,15 | 10 | sucesso |
| sens_8_8_12_8_8 | 27,27 / 18,18 / 27,27 / 13,64 / 13,64 | 10 | sucesso |
| sens_8_8_8_12_12 | 26,09 / 17,39 / 17,39 / 19,57 / 19,57 | 10 | sucesso |
| sens_8_8_8_12_8 | 27,91 / 18,60 / 18,60 / 20,93 / 13,95 | 10 | sucesso |
| sens_8_8_8_8_12 | 27,91 / 18,60 / 18,60 / 13,95 / 20,93 | 10 | sucesso |
| sens_8_8_8_8_8 | 30,00 / 20,00 / 20,00 / 15,00 / 15,00 | 10 | sucesso |

**Pior interseção: 10 de 10.**

## Validação retroativa

Universo de **19** municípios, com limite na posição **7**. A escala foi recalibrada com as unidades presentes e cada uma foi comparada com a outra. Resultado **sucesso**.

| Unidade simulada | Código | Posição | No terço superior |
| --- | --- | --- | --- |
| João Pessoa | 2507507 | 1 | Sim |
| Campina Grande | 2504009 | 2 | Sim |

## Sinal econômico

**favorável para expandir**, com **3 indicadores favoráveis**, comparando **2026-10** com **2025-10**.

| Indicador | Anterior | Atual | Variação | Unidade da variação | Tendência |
| --- | --- | --- | --- | --- | --- |
| Meta Selic (% a.a.) | 15,0000 | 13,7500 | -1,2500 | p.p. | favoravel |
| IPCA composto de 12 meses (%) | 4,6808 | 4,6284 | -0,0525 | p.p. | favoravel |
| Dólar compra (R$/US$) | 5,3849 | 5,1288 | -0,2561 | R$/US$ | favoravel |

## Rastreabilidade e idempotência

- Carga Silver promotora `98cf74e6-9316-436f-a355-63507813fc98`. Hash efetivo Gold `377cfb7e7704fc4d51ed3e364593a2f03e8f35c9fc28e64cdb5412240f35e61c`.
- Tentativa de publicação `64febf6b-927c-46cd-9561-fdb4822983ae` e reexecução `8acced8e-333e-4176-bf6d-4b15f1adb7b4`. A segunda gravou a carga Silver `65883ad0-dcdc-4a3e-a494-c560d64df69b` e retornou `sem_novidade` com o mesmo UUID Gold.
- O manifesto rastreia **115** lotes, sem lote efetivo sem metadados. Guarda hashes de corpos, dependências, dimensões, chaves e configuração. [CSV do manifesto](validacao_gold_csv/gold_publicacao.csv) · [CSV de tentativas](validacao_gold_csv/gold_tentativa.csv)
- O papel publicador recebeu SQLSTATE `42501` ao tentar ler cada tabela bruta Bronze. O leitor Gold tem leitura do apontador e ranking e carece de acesso às tabelas verificadas da Bronze e Silver.
- Os [CSVs](validacao_gold_csv/) foram extraídos em uma única transação somente leitura, com snapshot repetível. Usam UTF-8 e separador vírgula, com os campos estruturados em JSON. Valores ausentes são representados por campos vazios. A conferência independente lê as observações Silver, o cadastro e o manifesto da configuração, e compara com os CSVs Gold.

## Consultas SQL para validação humana

Execute [gold_validacao.sql](gold_validacao.sql) com uma conexão de auditoria. O script consulta as seis saídas, a publicação ativa, as tentativas, a cobertura, a classificação, a sensibilidade e o retroativo em uma transação de leitura.

```sql
SELECT p.id, p.carga_silver_id, p.hash_insumos, p.manifesto->'referencias'
FROM gold.ativa a JOIN gold.publicacao p ON p.id = a.execucao_id;

SELECT estado, execucao_id, carga_silver_id, registrada_em
FROM gold.tentativa ORDER BY registrada_em DESC LIMIT 2;
```

## Falhas, limitações e pendências

- A falha de tipo da primeira tentativa ocorreu antes da promoção e foi revertida. A exceção de tipo escapou do tratador original e, por isso, a primeira tentativa não consta na tabela operacional. O tratador corrigido registra falhas desse tipo. A versão corrigida publicou e foi reexecutada sem novidade.
- A cobertura por sessões esperadas do calendário cambial segue pendente. As médias usam a cobertura das janelas oficiais armazenadas e as cotações observadas, sem imputação.
- O retroativo avalia unidades simuladas. O critério de aceite usa o terço superior, mesmo quando os resultados observados ficam abaixo dessa meta.
