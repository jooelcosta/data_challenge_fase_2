## Prompt original

A implementação da camada bronze foi revisada e está aprovada para a etapa de validação com dados reais.



Antes de encerrar a change implement-bronze:

1. Verifique se os lotes simulados utilizados nos testes de integração remota estão identificados e não podem ser reutilizados como dados oficiais pela carga incremental ou pela futura camada silver. Preserve as evidências existentes.
2. Execute uma carga reduzida com dados reais das APIs do IBGE e do Banco Central, utilizando o Supabase como destino.
3. Valide a persistência das respostas originais, os metadados, os status das execuções e a correspondência entre as requisições e os dados armazenados.
4. Caso a carga reduzida seja aprovada, execute a carga inicial completa conforme os períodos e indicadores definidos no SPEC.
5. Verifique a cobertura dos 223 municípios da Paraíba nos períodos necessários ao ranking, incluindo as duas unidades simuladas.
6. Apresente um resumo contendo:
   - ID das execuções.
   - Indicadores coletados.
   - Períodos coletados.
   - Quantidade de requisições.
   - Quantidade de lotes aceitos, pendentes e com falhas.
   - Cobertura territorial.
   - Tempo de execução.
   - Limitações encontradas.
   - Consultas SQL para conferência manual no Supabase.

Atualize o documento de validação da bronze com os resultados reais.



Não implemente a camada silver, não altere o PRD, não exponha credenciais e não arquive a change antes da validação humana.



Registre integralmente os prompts e as respostas na pasta prompts/.

## Resposta da IA

A carga reduzida e a carga inicial completa com dados reais foram aceitas no Supabase. Os **223 municípios da Paraíba** têm valores válidos nas quatro referências do ranking, incluindo Campina Grande e João Pessoa.

| Execução | ID | Requisições | Aceitos | Pendentes | Falhas abertas | Tempo |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Reduzida | `97c96102-eaf0-4f65-8d8b-77ba1241ba1a` | 15 | 15 | 0 | 0 | 39,4 s |
| Inicial 2018–2026 | `90be6dd4-8662-4147-83c1-002facc1b4a1` | 123 | 111 | 0 | 0 | 7 min 27 s |

A inicial coletou população de 2018–2021 e 2024–2026, PIB e VAB de 2018–2023, IPCA de nov/2024 a out/2026 e Selic e dólar compra de outubro de 2025 e 2026. Para o ranking, confirmou população de 2026 e 2021 e os dois VABs de 2021.

A retomada resolveu 12 falhas de validação do VAB no mesmo ID. O IBGE retornou unidade vazia e marcadores `...` em 2022 e 2023. O ajuste aceita esse formato apenas para as duas séries de VAB quando todos os valores retornados são `...`. Novembro de 2026 ainda não constava no catálogo do IPCA, e a completude do câmbio frente ao calendário de sessões segue sem validação.

Conferi os 126 lotes oficiais, incluindo a correspondência do corpo com o JSON armazenado e a identidade das requisições. Na reduzida, conferi também o SHA-256 dos bytes recebidos. O lote simulado foi preservado e excluído do histórico oficial, da retomada oficial e das views de leitura da futura Silver.

A change permanece aberta para validação humana. [Resultados e consultas SQL executadas](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/validacao_bronze.md)

## Ajustes necessários — revisão humana

- Ajustes solicitados:
- Motivo dos ajustes:
- Resultado após os ajustes:
- Status da revisão: Pendente.
