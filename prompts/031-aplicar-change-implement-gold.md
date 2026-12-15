PROMPT:

```plaintext
/opsx:apply implement-gold
Após revisão humana dos artefatos da change implement-gold, aprovo a proposta e autorizo sua implementação.

Aprovo as seguintes decisões técnicas:

1. Reutilizar o publicador Silver em uma transação compartilhada com a Gold, preservando a compatibilidade da CLI existente.

2. Complementar os metadados da Silver necessários à cobertura e à rastreabilidade da Gold, preservando os grãos, chaves e dados existentes. Reutilizar as evidências armazenadas na Bronze sem realizar novas consultas às APIs quando desnecessário.

3. Utilizar um identificador próprio de publicação Gold, explicitando seus relacionamentos e atualizando o SPEC e os contratos de dados de forma consistente.

Antes de implementar, incorporar os seguintes ajustes aos artefatos OpenSpec:

- Verificar se Store.historical() já exige que os lotes históricos pertençam a execuções aceitas. Caso contrário, corrigir a seleção e adicionar um teste de regressão.
- Organizar a execução das tarefas respeitando as dependências entre metadados, cálculos, DDL e publicação.
- Garantir que a identidade dos insumos efetivos não dependa de horários de execução ou outros metadados voláteis.
- Definir as permissões necessárias à publicação conjunta Silver e Gold sem ampliar o acesso às tabelas brutas da Bronze.

Após esses ajustes, prossiga autonomamente com a implementação das tarefas.

Priorize código simples, legível e reutilizável. Não crie frameworks, abstrações ou dependências desnecessárias.

Preserve integralmente o PRD e as regras de negócio.

Execute os testes unitários e de integração em ambiente local isolado, utilizando resultados esperados independentes da implementação.

Não aplique o DDL nem execute a carga no Supabase antes de concluir a validação local e receber autorização.

Ao finalizar, apresente:

- Arquivos criados e alterados.
- Tarefas concluídas.
- Testes executados e resultados.
- Resultados dos cenários matemáticos.
- Pendências e limitações.
- Comandos necessários à implantação e carga da Gold.
- Consultas SQL para validação manual dos resultados.

Registre integralmente este prompt, a resposta e as intervenções no histórico do projeto.

Não arquive a change e não implemente n8n ou Streamlit nesta etapa.
```

RESPOSTA ENTREGUE PELA IA:

**Gold implementada e validada localmente.** O OpenSpec registra **17 de 18 tarefas concluídas**. A tarefa 4.8, que inclui DDL, carga e aceite com dados oficiais no Supabase, aguarda autorização específica. O PRD e o enunciado foram preservados integralmente.

### Implementação e testes

- A CLI mantém o comando Silver e aceita `--gold` para publicar as duas camadas na mesma transação. A Bronze histórica passou a exigir execução oficial aceita, além de lote aceito. A Silver reaproveita a evidência persistida e o publicador mantém acesso à Bronze pelas views oficiais.
- A Gold tem UUID próprio, manifesto de linhagem, histórico de tentativas e apontador ativo. A identidade usa os insumos efetivos e a referência temporal servida. Horários operacionais e UUIDs de tentativa e carga Silver ficam fora do hash.
- **45 testes passaram** em PostgreSQL 17 isolado. A suíte verificou permissões, ausência revisada, reexecução idempotente, retomada antiga, concorrência, rollback antes da promoção e reprodução do hash em outro banco. O DDL foi reaplicado com sucesso, o SQL de aceite retornou zero duplicatas e `openspec validate implement-gold --strict` passou.

### Resultados matemáticos

| Cenário sintético | Resultado |
| --- | --- |
| PIB per capita, crescimento e participação industrial | **R$ 6.000 por pessoa**, **25%** de crescimento e participações de **0%** e **25%**. O caso acima de 100% foi diagnosticado. |
| Ranking | Critério constante em **50**, semelhança **87,5** e score **51,875**. Os desempates e a ordem entre scores iguais na exibição foram confirmados. |
| Macro | Câmbio de **R$ 5,50/US$** e IPCA composto de **3,02%**. A suíte confirmou os três sinais, a neutralidade e o estado de dados insuficientes. |
| Sensibilidade e retroativo | **32 cenários**, com interseção **10** no caso estável e mínimo **6** no caso que falha. Com 11 classificados, posições **2 e 4** passam e **2 e 5** falham. Unidade abaixo do piso gera resultado inconclusivo. |

### Implantação e aceite

Após autorização, execute a partir de `radar-expansao/`, com as credenciais de migração, publicação e auditoria definidas para o ambiente.

```sh
for ddl in silver_evidence silver_role gold gold_role; do
  psql -X -v ON_ERROR_STOP=1 "$MIGRATION_DB_URL" -f "src/transformacao/$ddl.sql" || exit 1
done

.venv/bin/python -m src.transformacao --gold \
  --execucao "$UUID_BRONZE_INICIAL" --execucao "$UUID_BRONZE_REVISAO"

psql -X -v ON_ERROR_STOP=1 "$AUDIT_DB_URL" -f docs/gold_validacao.sql
```

O [procedimento de operação](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/gold_operacao.md) explica como identificar todos os UUIDs oficiais necessários. As [consultas SQL](/Users/mac/www/data_challenge_fase_2/radar-expansao/docs/gold_validacao.sql) conferem versão ativa, cobertura, Top 3 e Top 10, exclusões, série macro, cenários, retroativo, manifesto e unicidade. O calendário oficial de sessões cambiais segue pendente. A média usa cotações válidas em janelas com cobertura comprovada, sem imputação. Os resultados de negócio com dados oficiais serão apurados no aceite remoto.

### Arquivos

- **Criados.** Em `src/transformacao/`, `municipal.py`, `ranking.py`, `macro.py`, `gold_publish.py`, `silver_evidence.sql`, `gold.sql` e `gold_role.sql`. Também `tests/test_gold.py`, `docs/gold_operacao.md`, `docs/gold_validacao.sql` e o [registro integral desta execução](/Users/mac/www/data_challenge_fase_2/radar-expansao/prompts/031-aplicar-change-implement-gold.md).
- **Alterados.** `src/ingestao/store.py`, `src/transformacao/{__main__.py,normalize.py,publish.py,silver_role.sql}`, `tests/test_bronze_postgres.py`, `spec.md`, `docs/{data_contracts.md,data_lineage.md}` e os artefatos `proposal.md`, `design.md`, `tasks.md` e `specs/publicacao-gold/spec.md` da change aberta.

AJUSTES REALIZADOS:

## Intervenções da sessão

1. Vou usar as skills openspec-update-change e openspec-apply-change para ajustar os artefatos antes de implementar a Gold e validar a publicação conjunta em ambiente local isolado.
2. A `Store.historical()` já exigia lote aceito, mas a visão `bronze.execucao_oficial` filtrava apenas a origem. Vou exigir também execução aceita e testar a exclusão de lotes aceitos pertencentes a execuções pendentes. A change `implement-gold` usa o schema `spec-driven` e está pronta para implementação, com 0 de 16 tarefas concluídas.
3. Os artefatos já refletem a ordem aprovada. Os cálculos municipais e macro estão separados da escrita no banco, e o ranking usa frações exatas para preservar a ordem quando dois scores aparecem iguais após arredondamento. Vou integrar esses cálculos à transação compartilhada e testar a publicação no PostgreSQL isolado.
4. O sandbox impediu a criação do segmento de memória compartilhada do PostgreSQL e a conexão por socket. As operações autorizadas de inicialização, migração, suíte e aceite foram executadas no cluster local descartável, com socket local e TCP desativado. A primeira execução da suíte apontou um erro na assinatura do fixture HTTP 404 do SGS. O fixture foi corrigido para usar a assinatura oficial já validada pela Bronze e a suíte foi repetida do zero.
5. A suíte passou com 45 testes no PostgreSQL local, incluindo rollback antes da promoção, concorrência, retomada antiga e reprodução do hash de uma publicação anterior em outro banco. Vou completar as consultas de aceite e conferir se o SPEC e os contratos descrevem os campos publicados.
6. A verificação final repetiu a suíte em quatro bancos descartáveis, reaplicou os quatro scripts da migração Gold e executou as consultas de aceite sob snapshot local. O caso integrado retornou 32 cenários, pior interseção 10, retroativo sintético nas posições 11 e 12 com limite 4, sinal com dados insuficientes e zero duplicatas. A tarefa remota permaneceu aberta.
