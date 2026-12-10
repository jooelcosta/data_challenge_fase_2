# Tarefas — implement-gold

A implementação local foi aprovada. Executar histórico Bronze e metadados Silver primeiro, depois cálculos e cenários, DDL, integração e validação. Os identificadores remetem aos requisitos e cenários nos deltas desta change. A implantação e o aceite técnico no Supabase foram executados após autorização. O [relatório de homologação](../../../../docs/validacao_gold.md) registra as evidências. A auditoria humana independente dos CSVs foi aprovada em 10/12/2026.

## 0. Pré-requisitos

- [x] 0.1 Exigir que o histórico Bronze selecione lotes de execuções oficiais aceitas e cobrir com regressão.
- [x] 0.2 Registrar e disponibilizar as evidências aptas necessárias. Verificar carga histórica pela CLI Silver, distinção entre janela cambial integral, parcial e vazia, períodos publicados, lotes de cadastro e rastreio dos fatos herdados. CM1, PG1, PG3.

## 1. Indicadores municipais

- [x] 1.1 Montar a entrada municipal a partir das dimensões e fatos aptos Silver. Verificar por teste o recorte ativo da PB, a preservação do histórico inativo, os códigos textuais, as unidades já normalizadas e a distinção entre zero, ausência de origem e falta de cobertura. IM1–IM2, PG1.
- [x] 1.2 Construir o painel anual e a visão corrente com referências independentes de PIB e PIB per capita. Verificar R$ 6.000 por pessoa no exemplo de R$ 240 milhões e 40 mil habitantes, além de pares de anos incompatíveis, população nula e população zero. IM1–IM2, PRD §4.
- [x] 1.3 Selecionar dinamicamente as referências de população e indústria e calcular crescimento e participação. Testar base exata T − 5, crescimento de 25%, denominador positivo, ausência, participação de 0% e 25%, e participação acima de 100% com chave diagnosticada. Documentar a cobertura e a linhagem por medida. IM2–IM3, RE1, D03–D04.

## 2. Ranking de expansão

- [x] 2.1 Avaliar todos os municípios do recorte e registrar exclusões. Verificar piso inclusivo de 30 mil, unidades configuradas excluídas, critérios incompletos diagnosticados e falha com perfil de referência ausente ou menos de dez pontuáveis. RE1, PRD §5.
- [x] 2.2 Calcular min-max e semelhança, preservando extremos e referências. Testar valor constante em 50, limites aplicados aos perfis de referência, referência abaixo do piso e semelhança de 87,5 com oráculo independente. RE2, D09.
- [x] 2.3 Aplicar pesos e ordenação com precisão preservada. Verificar score de 51,875, desempates sucessivos, diferença de scores ocultada pelo arredondamento e Top 3/Top 10 com valores brutos, contribuições, notas, pesos, posição e referência. RE3, PRD §§4–5.

## 3. Contexto macroeconômico

- [x] 3.1 Construir calendário mensal em America/Sao_Paulo e agregar Selic, dólar e IPCA. Testar mês aberto, meta Selic anterior à janela, média cambial de 5,5 para 5 e 6, datas extremas, lacuna e janela parcial. Documentar cobertura observada e limitação de sessões esperadas. CM1, D07–D08, enunciado etapa 5.
- [x] 3.2 Compor o IPCA móvel e selecionar o último par anual completo. Testar acumulado de 3,02%, taxa negativa válida, ausência em uma das janelas, fallback para par mais antigo com cobertura e insuficiência quando inexiste par válido. CM2, D07.
- [x] 3.3 Registrar variações, tendências e sinal. Testar igualdade neutra, os três rótulos do PRD, ausência de insumo e invariância do ranking sob mudança apenas macro. CM3, PRD §5, D06.

## 4. Validação e publicação

- [x] 4.1 Aplicar os 32 cenários de sensibilidade e registrar pesos, interseção e pior resultado. Conferir por oráculo independente os 32 cenários com pesos somando 100% e sobreposição 10 no caso estável, além do caso em que o mínimo de seis falha no aceite. RE4, PRD §7, D10.
- [x] 4.2 Executar o retroativo com as unidades simuladas, reescalonar o universo e excluir a autorreferência. Conferir com onze classificados que posições (2,4) passam e (2,5) falham. Testar caso inconclusivo por piso ou cobertura e preservar pesos e critérios. RE5, PRD §7, D11.
- [x] 4.4 Criar DDL reaplicável para as seis saídas, manifesto, tentativas e apontador. Conferir chaves, tipos, FKs, nulabilidade, posição única e leitura consistente da versão ativa em PostgreSQL. PG1–PG3, SPEC e contratos.
- [x] 4.5 Integrar a publicação conjunta à CLI existente conforme a decisão de transação e permissões. Verificar compatibilidade da chamada Silver, reutilização da precedência e do bloqueio, acesso Gold à Silver, saída diferente de zero em falhas e ausência de credenciais nos diagnósticos. PG1–PG2.
- [x] 4.6 Testar integração com PostgreSQL e a suíte `unittest` existente. Conferir primeira carga, reexecução sem novidade, revisão com ausência, reprodução via Silver isolada, tentativa obsoleta, concorrência e falha entre a escrita e a promoção, preservando a publicação anterior. PG2–PG3, D12.
- [x] 4.7 Preparar consultas SQL de leitura para o aceite humano no Supabase, com conferência de versão ativa e tentativa, cobertura dos indicadores, Top 3/10 e exclusões, série mensal e sinal, 32 cenários e retroativo, manifesto e unicidade.
- [x] 4.8 Após autorização específica, aplicar DDL e publicar no Supabase, executar as consultas e registrar valores e IDs observados. PG1–PG3, RE4–RE5, PRD §7.
