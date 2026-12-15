# Design

## Context

`src/transformacao/schema.sql` já define as tabelas Bronze e as views de origem oficial. As views filtram pela origem da execução e expõem também estados operacionais. O carregador precisa aplicar os filtros de aceite. O código em `src/ingestao/sources.py` já interpreta metadados, períodos e payloads. A Bronze validada inclui a carga inicial e quatro revisões complementares de SGS.

## Goals / Non-Goals

**Goals:** materializar o modelo relacional do SPEC com integridade referencial, operação recuperável e proveniência verificável para cargas iniciais e revisões parciais.

**Non-Goals:** agregação temporal, critérios de completude para o sinal econômico e publicação do produto Gold. A transação conjunta Silver e Gold prevista no SPEC fica para a integração das duas camadas.

## Decisions

### Seleção explícita e privilégio mínimo

Adicionar `python -m src.transformacao --execucao UUID`, com opção repetível e conexão configurada para o papel Silver. Seleção explícita permite combinar carga inicial, revisões e janelas históricas sem incorporar automaticamente execuções reduzidas de validação. Buscar dependências de catálogo e cadastro pelas mesmas views, na própria execução ou em evidências oficiais aceitas anteriores, com precedência estável e registro dos IDs usados. Uma revisão parcial só atualiza dimensões cadastrais quando inclui cadastro completo com evidência válida. Em uma base vazia, usar o cadastro completo associado à carga inicial para estabelecer as dimensões.

O papel de implantação cria as tabelas e FKs que apontam para a Bronze, usando `REFERENCES` quando necessário. A identidade operacional recebe leitura nas duas views e operações necessárias na Silver. Conferir permissões efetivas no PostgreSQL e Supabase com a identidade real, incluindo herança e `PUBLIC`. Usar as credenciais da ingestão para a carga ampliaria o acesso aos dados brutos.

### Interpretação dos lotes e granularidade

Reutilizar os validadores de fonte que operam sobre payload e parâmetros. Orquestrar a interpretação na Silver, pois a retomada da Bronze pode consultar fontes externas e alterar estados. Validar HTTP e JSON dos lotes que comprovam fatos e verificar as relações pai-filho. O pai concluído por divisão funciona como nó estrutural. Na checagem de omissões, usar os valores válidos do pai e os filhos individuais correspondentes. Confirmar que a árvore cobre exatamente os códigos solicitados, que as séries e períodos coincidem e que a ausência sem literal possui evidência no lote individual aceito.

Usar `Decimal` para normalizar o valor. Distinguir marcadores publicados de indisponibilidade inferida em catálogos ou janelas sem dados. Aceitar a unidade vazia em VAB somente na exceção existente para resposta integralmente marcada com `"..."`, com unidade corroborada pelo catálogo. Fixar identificadores macro textuais `IBGE/7060/63` e `BCB/432`, `BCB/10813` como pares fonte/série (`IBGE`, `7060/63` etc.). Incluir `valor_origem` no fato macro conforme o contrato de dados, que complementa a tabela resumida do SPEC. Registrar também as evidências de cadastro e calendário no manifesto da carga.

### Precedência, atomicidade e diagnóstico

Como decisão técnica, ordenar revisões por `bronze.execucao.iniciada_em` e UUID como desempate estável. Aplicar a precedência por chave, inclusive a cadastros completos no escopo da UF, e derivá-la da proveniência persistida. Dentro da execução, consolidar duplicatas idênticas com menor ID de lote e bloquear conflitos. Usar upserts e um bloqueio transacional de publicação PostgreSQL para publicar dimensões, fatos e manifesto de sucesso de forma indivisível. Gravar diagnóstico de erro em registro operacional Silver separado após rollback, identificando o lote quando disponível. O desenho evita alterações na Bronze para registrar falhas detectadas na transformação de evidências já aceitas. A CLI também deve informar falhas em que a conexão ou o registro de diagnóstico esteja indisponível.

O manifesto conserva configuração, versão do normalizador e os IDs das execuções e dos lotes usados, inclusive dependências herdadas. A reconstrução futura pode usar os lotes imutáveis. Uma substituição integral das tabelas a cada execução perderia períodos fora da janela de revisões parciais.

## Risks / Trade-offs

- Uma execução oficial de validação pode se sobrepor à carga inicial. A seleção explícita separa validações reduzidas dos insumos escolhidos para publicação.
- O contrato macro preserva as datas existentes. Os dados verificados cobrem 24 meses, com completude por sessão cambial ainda em aberto.
- Um cadastro parcial pode parecer uma redução real do universo. Inativação exige uma atualização cadastral completa validada e não usa lotes municipais de indicadores.
- Concessões de plataforma podem ampliar acesso efetivo. Homologar o papel de serviço antes de habilitar a carga remota.

## Migration Plan

Aplicar DDL e concessões em PostgreSQL de teste e validar restrições com a identidade operacional. Em ambiente gerenciado autorizado, homologar o papel, selecionar a execução inicial e as quatro revisões complementares documentadas e conferir chaves, unidades, cobertura observada e linhagem. Falhas em uma carga revertem a transação. Para reverter a implantação, desabilitar a operação e restaurar o schema Silver a partir de backup ou reconstruí-lo em ambiente isolado com o manifesto da última carga válida.
