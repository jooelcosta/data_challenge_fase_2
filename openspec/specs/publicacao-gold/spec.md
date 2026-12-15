# publicacao-gold Specification

## Purpose

Publicar resultados Gold consistentes e permitir auditoria e reprodução de versões anteriores após revisão dos insumos.

## Requirements

### Requirement: PG1 Contratos e entrada apta

A Gold SHALL consumir exclusivamente fatos, dimensões e evidências aptas da Silver como fonte de dados oficiais. As seis saídas SHALL obedecer ao grão, chaves, tipos, FKs e nulabilidade definidos no SPEC e nos contratos de dados. Credenciais SHALL permanecer fora do banco de evidências, dos registros e da CLI.

#### Scenario: Grão e integridade

- **WHEN** uma versão é publicada
- **THEN** o histórico tem chave município–ano, os indicadores correntes têm chave municipal e o contexto mensal tem chave mês
- **AND** ranking, sinal e validação têm chaves execução–município, execução e execução–cenário, respectivamente, com posição única por execução entre classificados

### Requirement: PG2 Promoção transacional e retomada

A CLI SHALL disponibilizar publicação conjunta Silver e Gold sob bloqueio PostgreSQL. A promoção das saídas e do apontador SHALL ocorrer na mesma transação. Reexecução sem alteração efetiva SHALL preservar o apontador e a última tentativa SHALL ser consultável separadamente.

#### Scenario: Rollback e visibilidade

- **WHEN** uma falha ocorre após escrever saídas e antes da promoção
- **THEN** as escritas Silver e Gold da operação são revertidas e a CLI retorna código diferente de zero
- **AND** leitores continuam a ver a última publicação válida, se houver, e a falha fica registrada separadamente

#### Scenario: Retomada antiga e concorrência

- **WHEN** uma execução antiga tenta publicar depois de outra publicação ou duas publicações competem
- **THEN** a operação reconcilia a publicação-base e os insumos com a versão atual sob bloqueio
- **AND** os dados em vigor não regridem e reprocessar a mesma entrada efetiva não duplica saídas nem promove nova versão

### Requirement: PG3 Manifesto e reprodução

Cada publicação SHALL registrar, em manifesto imutável, a versão da transformação, a configuração efetiva e seu hash, as referências temporais e as chaves e versões dos insumos e lotes usados, inclusive herdados, ausências e dimensões. O manifesto SHALL registrar hashes de corpos quando disponíveis pela evidência de linhagem.

#### Scenario: Auditoria após revisão

- **WHEN** uma observação utilizada é revisada na Silver
- **THEN** a publicação nova reflete a revisão nas saídas dependentes
- **AND** um procedimento independente pode usar o acervo oficial e a normalização Silver para reconstruir e conferir a publicação anterior usando seu manifesto

#### Scenario: Identidade e permissões da operação

- **WHEN** variam apenas horários operacionais ou identificadores de tentativa ou de carga Silver com os mesmos insumos efetivos
- **THEN** a identidade efetiva e a publicação Gold ativa permanecem iguais
- **AND** o papel de publicação conjunta usa as views oficiais Bronze para a Silver, sem receber acesso às tabelas brutas
