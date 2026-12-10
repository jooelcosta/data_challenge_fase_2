PROMPT:

Realize a homologação da change implement-gold.



Confronte a implementação com o prd.md, spec.md, agents.md, contratos de dados e critérios de aceite do OpenSpec.



Execute as seguintes atividades:

1. Verifique a conclusão das tarefas da change.
2. Execute a suíte completa de testes Bronze, Silver e Gold em ambiente de teste isolado.
3. Verifique a correção dos problemas apontados na revisão técnica anterior.
4. Valide a publicação transacional Silver e Gold, incluindo rollback, idempotência, concorrência e preservação da última publicação válida.
5. Caso os testes locais sejam aprovados, autorizo a aplicação do DDL da Gold e a publicação dos resultados no Supabase existente, utilizando os dados oficiais já disponíveis.
6. Execute consultas de conferência das seis tabelas Gold.
7. Apresente os resultados reais do ranking de expansão, do sinal econômico, da análise de sensibilidade e da validação retroativa.
8. Exporte os insumos da Silver e os resultados da Gold em CSV, para permitir a conferência independente dos cálculos.

Crie o relatório docs/validacao_gold.md contendo:

- Testes executados e resultados.
- Quantidade de registros por tabela.
- Períodos de referência utilizados.
- Municípios elegíveis e motivos de exclusão.
- Top 10 com valores brutos, notas individuais, pesos e score final.
- Resultado dos 32 cenários de sensibilidade.
- Posições das unidades simuladas na validação retroativa.
- Sinal econômico e valores utilizados na comparação.
- Evidências de rastreabilidade e idempotência.
- Consultas SQL para validação humana.
- Falhas, limitações e pendências.

Não altere o PRD, não modifique pesos para favorecer o ranking e não exponha credenciais.



Não crie frameworks adicionais de validação.



Registre o prompt e a resposta no histórico do projeto.



Não arquive a change antes da revisão humana.

RESPOSTA ENTREGUE PELA IA:

**Homologação técnica concluída no Supabase.** A change `implement-gold` tem **18 de 18 tarefas concluídas** e permanece aberta para revisão humana. A publicação ativa é `6ab7428f-aa96-48c1-a91b-79c5b953f7a1`.

- **Ranking:** Santa Rita lidera com **97,2530**, seguida por Cabedelo e Conde. Completam o Top 10 Queimadas, Guarabira, Patos, Pedras de Fogo, Sousa, Mamanguape e Cajazeiras. Dos 223 municípios avaliados, 17 foram classificados, 204 ficaram abaixo do piso populacional e dois abrigam unidades simuladas.
- **Sinal econômico:** **favorável para expandir**. De outubro de 2025 a outubro de 2026, a Selic passou de 15,00% para 13,75%, o IPCA composto de 12 meses passou de 4,6808% para 4,6284% e o dólar compra médio passou de R$ 5,3849 para R$ 5,1288.
- **Sensibilidade e retroativo:** os **32 cenários** mantiveram os dez municípios do Top 10. João Pessoa ficou em **1º** e Campina Grande em **2º** entre 19 municípios, ambas no terço superior.

A primeira carga oficial revelou uma incompatibilidade entre frações e decimais no cálculo do min-max. Confirmei o rollback no Supabase, corrigi a normalização e acrescentei um teste de regressão. Os **46 testes** passaram no PostgreSQL isolado, incluindo concorrência e preservação da última publicação válida. A reexecução oficial manteve o mesmo UUID Gold, e as consultas das seis saídas encontraram zero duplicatas. Os cálculos foram conferidos de forma independente a partir dos CSVs da Silver. A verificação das sessões esperadas do câmbio segue pendente.

[Relatório de homologação](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/validacao_gold.md) · [18 CSVs de conferência](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/validacao_gold_csv) · [Consultas SQL](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/gold_validacao.sql) · [Histórico da interação](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/032-homologar-change-implement-gold.md)

AJUSTES REALIZADOS:
