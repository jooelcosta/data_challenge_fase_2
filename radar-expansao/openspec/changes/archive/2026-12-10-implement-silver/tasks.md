# Tasks

## 1. Modelo PostgreSQL e identidade operacional

- [x] 1.1 Criar o DDL das cinco dimensões, dos dois fatos e dos registros operacionais Silver. Verificar reaplicação do DDL, PKs, FKs, nulabilidade e restrições de estado no PostgreSQL.
- [x] 1.2 Provisionar e documentar o papel de serviço. Testar com o papel efetivo a leitura das views, a escrita Silver e a negação de leitura Bronze, incluindo herança e acesso por PUBLIC.

## 2. Leitura e transformação

- [x] 2.1 Implementar seleção por IDs oficiais aceitos e resolução determinística de catálogos e cadastro. Testar IDs inválidos e execuções simuladas, sem classificação, pendentes ou com dependências ausentes.
- [x] 2.2 Revalidar evidências e interpretar partições e checagens individuais. Testar pais concluídos pelos filhos, omissão confirmada, valor retornado pelo filho, conflitos e falta de evidência, conferindo o lote atribuído a cada fato.
- [x] 2.3 Transformar cadastro, calendário e fatos municipais. Testar chaves textuais, município histórico inativo, proteção contra cadastro parcial, população integral, conversão decimal, zero, marcadores e períodos sem evidência.
- [x] 2.4 Transformar IPCA e SGS no grão de origem. Testar IPCA negativo, rejeição de classificação ou território divergente, datas e limites SGS, ausência de imputação e preservação do literal.

## 3. Publicação e operação

- [x] 3.1 Implementar upserts com precedência por execução e bloqueio transacional. Verificar reexecução idempotente, revisão parcial, proteção contra carga antiga, atualização por ausência confirmada, rollback e concorrência.
- [x] 3.2 Registrar manifesto de sucesso e diagnóstico de falha na Silver. Verificar que IDs, lotes herdados e versão do normalizador permitem rastrear os insumos e que falha preserva os dados correntes e as evidências Bronze.
- [x] 3.3 Entregar e documentar a CLI. Exercitar o comando documentado com um e múltiplos IDs, configuração ausente, carga pendente e falha transacional, conferindo saída, código de retorno e sigilo de credenciais.

## 4. Aceite integrado

- [x] 4.1 Executar regressão Bronze e carga Silver em PostgreSQL de teste pela CLI e pelo papel restrito. Conferir cenário municipal e macro, FKs, proveniência, concorrência e repetição do mesmo conjunto.
- [x] 4.2 Homologar o papel e carregar a execução inicial e as quatro revisões SGS documentadas no Supabase quando houver acesso autorizado. Registrar evidências de cobertura, chaves e proveniência, incluindo os 24 meses observados, as contagens de referência SGS e a limitação de completude por sessão cambial.
