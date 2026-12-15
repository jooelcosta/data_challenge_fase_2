# Validação da Silver

Em 10/12/2026, a suíte com PostgreSQL 17.9 passou nos 35 testes Bronze e
Silver. A validação local reaplicou o DDL e verificou chaves e restrições,
a leitura pelo papel de serviço, a negação de acesso bruto, a rejeição de
concessões indiretas via PUBLIC ou herança, o reaproveitamento de lotes
históricos, a concorrência e o rollback diante de falha de escrita.

Para repetir a suíte local, aplique os três scripts SQL indicados no README
em um banco PostgreSQL exclusivo para testes. Configure
`BRONZE_TEST_DB_URL` e `SILVER_TEST_DB_URL` com a identidade de teste que
prepara os lotes e `SILVER_TEST_READER_URL` com o papel `radar_silver`.
Execute `python -m unittest discover -s tests -v`.

## Supabase

O papel `radar_silver` autenticou diretamente com TLS e consultou
`bronze.execucao_oficial` e `bronze.lote_oficial`. A leitura de
`bronze.execucao` e `bronze.lote` foi negada com SQLSTATE `42501`.
A configuração do papel está no `.env` local ignorado pelo Git.

A carga `089f2657-1abe-4cd2-80e1-acd83bc06f4a` aceitou 115 lotes, da
execução inicial `90be6dd4-8662-4147-83c1-002facc1b4a1` e das quatro
revisões SGS descritas no [relatório da Bronze](validacao_bronze.md).
Todos os lotes referenciados pelos fatos eram oficiais e aceitos. O
cadastro contém 223 municípios, todos ativos.

| Série municipal | Anos extremos | Observações | Com valor |
| --- | --- | ---: | ---: |
| População 6579/9324 | 2018–2026 | 1.561 | 1.561 |
| PIB 5938/37 | 2018–2023 | 1.338 | 1.338 |
| VAB total 5938/498 | 2018–2023 | 1.338 | 892 |
| VAB industrial 5938/517 | 2018–2023 | 1.338 | 892 |

A população está em pessoas inteiras. PIB e VAB são publicados em reais
correntes. Cada série de VAB conserva 446 ausências de abertura setorial
com evidência Bronze.

| Série nacional | Referências distintas | Meses observados |
| --- | ---: | ---: |
| Meta Selic SGS 432 | 730 | 24 |
| Dólar compra SGS 10813 | 500 | 24 |
| IPCA IBGE 7060/63 | 24 | 24 |

As séries nacionais cobrem novembro de 2024 a outubro de 2026. A
completude cambial por sessão permanece em aberto. A Silver publica as
datas observadas e preserva a granularidade diária do SGS e mensal do IPCA.

A reaplicação dos mesmos IDs pela CLI gerou a carga
`5757443a-0937-49bb-8e7e-ad3529137d9f` com manifesto idêntico. A
conferência posterior encontrou 5.575 fatos municipais e 1.254 fatos
nacionais, todos com chaves distintas. Os 892 fatos municipais ausentes
mantiveram seu estado. Os valores observados conferiram com os literais
originais e os fatores de conversão previstos.
