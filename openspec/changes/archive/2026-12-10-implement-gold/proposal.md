# Proposta — camada Gold do Radar de Expansão

## Why

A Silver disponibiliza fatos oficiais estruturados e validados. A Gold transforma esses fatos em indicadores municipais, uma recomendação de municípios explicável e um sinal nacional sobre o momento de expansão.

## What Changes

- Publicar o histórico e os indicadores correntes dos municípios paraibanos, com referências temporais, unidades, cobertura e linhagem.
- Publicar o ranking de expansão com o Top 10, as contribuições dos cinco critérios e o diagnóstico dos municípios excluídos, conforme o PRD §5.
- Publicar a evolução mensal de Selic, IPCA e câmbio e o sinal anual comparável, independente da classificação municipal.
- Registrar os 32 cenários de sensibilidade, o teste retroativo e a versão dos insumos. Integrar a publicação transacional à CLI de transformação e preparar evidências de aceite.

## Capabilities

### New Capabilities

- `indicadores-municipais-gold` — histórico anual e indicadores correntes.
- `ranking-expansao-gold` — elegibilidade, ordenação e validação do ranking.
- `contexto-macro-gold` — evolução mensal e classificação econômica nacional.
- `publicacao-gold` — contratos, versões, operação e recuperação.

### Modified Capabilities

## Impact

A implementação futura acrescentará transformação e DDL em `src/transformacao/`, testes com `unittest` e consultas de conferência para PostgreSQL/Supabase. Os fatos Silver e a configuração versionada das unidades simuladas são as entradas. O escopo desta change termina na publicação dos dados e de suas evidências, com Streamlit e n8n reservados para outra etapa.

O [design](design.md) registra os pontos de integração que exigem decisão antes da publicação e os critérios de aceite estão nos deltas e nas [tarefas](tasks.md). A implementação local foi aprovada. A implantação e a carga no Supabase aguardam autorização específica.
