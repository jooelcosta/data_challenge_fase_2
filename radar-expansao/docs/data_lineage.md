# Linhagem entre as camadas

| Saída | Dependências e transformação | Evidência de reprodução |
|---|---|---|
| Dimensões silver | Localidades bronze → região, UF e município. Calendário derivado das referências utilizadas | IDs dos lotes de cadastro e versão da regra de calendário |
| Fatos municipais | Agregados bronze → abrir categoria e série, validar território, período e unidade, converter dinheiro para reais | Chave da observação, lote, variável, período, literal da fonte e versão do normalizador |
| Fatos nacionais | IPCA e SGS bronze → separar data, série e valor decimal | Chave da observação, lote, série, período e literal da fonte |
| Indicadores e painel | População, PIB e VAB silver → pivô anual e projeção corrente. Crescimento usa duas populações. PIB per capita usa o mesmo ano | Chaves e lotes para os períodos efetivamente usados, inclusive os denominadores |
| Ranking e validação | População, crescimento e VAB silver, catálogo e configuração das unidades → elegibilidade, notas, score e cenários | Configuração efetiva por execução, versão do método, anos, conjunto elegível, extremos, perfis de referência e referências silver/bronze |
| Contexto e sinal | Selic diária → última meta válida. Câmbio diário → média mensal. IPCA mensal → comparação do acumulado composto | Meses e janelas diárias, lote da meta carregada, datas das cotações e as 12 referências mensais de cada acumulado |

## Identidade e revisão

Cada publicação Gold tem um manifesto por execução com versão de transformação, hash e conteúdo efetivo da configuração, e mapeamento da chave de cada observação usada para seu lote bronze imutável. Isso inclui insumos herdados de execuções anteriores. A chave e o lote localizam o valor dentro do JSON, inclusive quando vários municípios vieram na mesma resposta. Para ausências confirmadas, registrar a interpretação e o lote de confirmação. Guardar os lotes das dimensões usados. Calcular e persistir o hash do corpo original quando disponível.

Na revisão, comparar as chaves e valores efetivamente alterados. Recalcular o painel para município e ano atingidos, recomputar o ranking inteiro se a elegibilidade, o perfil ou os extremos puderem mudar e refazer as agregações mensais afetadas. Uma taxa mensal de IPCA revisada afeta os acumulados das janelas que a contêm. Conservar o lote anterior. O manifesto novo aponta para os insumos revisados e o anterior continua reproduzível.

Sob bloqueio transacional, verificar a publicação-base usada pela execução. Se mudou, reconciliar periodização e versões e recomputar antes de publicar. Gravar manifesto e apontador da nova publicação na mesma transação das saídas. Em uma execução sem novidade, conservar o apontador. A suíte local reproduz uma publicação anterior após revisão de um insumo e testa rollback entre a escrita e a promoção. O [procedimento Gold](gold_operacao.md) descreve os comandos e as consultas de validação.
