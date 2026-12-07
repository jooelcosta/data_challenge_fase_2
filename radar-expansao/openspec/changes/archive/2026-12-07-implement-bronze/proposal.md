# Proposta — implement-bronze

## Why

O Radar precisa de uma carga reproduzível dos dados oficiais da Paraíba e das séries nacionais que sustentam o ranking e o sinal econômico. A exploração de 06/12/2026 confirmou os contratos e a cobertura do recorte inicial, permitindo planejar a ingestão e a recuperação de falhas.

## What Changes

- Preparar o ambiente Python 3.12, as dependências de ingestão e a conexão por `DB_URL` para PostgreSQL local e Supabase em produção, com o mesmo DDL e credenciais fornecidas pelo ambiente.
- Criar o schema `bronze` com controle de execuções e lotes e preservação das respostas oficiais.
- Consultar cadastro, metadados e períodos do IBGE e coletar população, PIB, VAB total, VAB industrial, IPCA geral, meta Selic e dólar compra.
- Executar a coleta em lotes, com carga inicial, atualização manual incremental, revisão explícita e retomada por ID.
- Cobrir contratos, planejamento, integridade da persistência e recuperação com testes essenciais.

O escopo termina na ingestão bronze. Silver, gold, dashboard e n8n ficam para changes posteriores.

## Capabilities

### New Capabilities

- `ingestao-bronze` — coleta oficial, descoberta de referências, armazenamento bruto e recuperação por lote.

### Modified Capabilities

## Impact

Afeta `src/ingestao/`, o DDL bronze em `src/transformacao/schema.sql`, `requirements.txt`, `.env.example`, as instruções de execução e os testes. A operação depende de PostgreSQL e das APIs públicas do IBGE e do Banco Central.

[PRD](../../../../prd.md) · [SPEC](../../../../spec.md) · [AGENTS](../../../../agents.md) · [Validação da exploração](../../../../docs/validacao_exploracao.md)
