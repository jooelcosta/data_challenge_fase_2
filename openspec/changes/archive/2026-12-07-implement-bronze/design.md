# Design técnico

## Context

O projeto já tem um esqueleto em `src/`, um `requirements.txt` com Streamlit e um `.env.example` vazio. O [SPEC](../../../../spec.md) define Python 3.12, PostgreSQL e os contratos de bronze. A [validação da exploração](../../../../docs/validacao_exploracao.md) e os [contratos de dados](../../../../docs/data_contracts.md) orientam as conferências. Os períodos observados servem como referências para testes, pois a carga consulta a disponibilidade a cada execução.

## Goals / Non-Goals

- Permitir que uma pessoa execute a coleta localmente, inspecione suas respostas no PostgreSQL e retome uma execução interrompida.
- Validar identidade e cobertura para decidir o estado operacional do lote. Conversão de unidades, expansão em fatos, agregações e publicação ficam fora desta change.

## Decisions

### Ambiente e código

Usar `venv` com Python 3.12. Acrescentar `requests`, `SQLAlchemy`, `psycopg2` e `python-dotenv` ao `requirements.txt` conforme o SPEC, preservando a dependência do app atual. Usar `argparse`, `unittest` e mocks da biblioteca padrão. A CLI em `src/ingestao/__main__.py` coordena funções de clientes IBGE e BCB, planejamento e persistência dentro de `src/ingestao/`. Dois clientes pequenos refletem os formatos distintos das fontes e podem compartilhar as regras HTTP.

Documentar os comandos inicial e incremental previstos no SPEC, `--retomar ID` e a seleção explícita de referências antigas. A sintaxe proposta para revisão usa `--modo revisao` com intervalo de anos para séries municipais, intervalo de meses para IPCA ou intervalo de datas para SGS.

### PostgreSQL local e Supabase

A CLI usa SQLAlchemy e psycopg2 com o mesmo código para PostgreSQL local e PostgreSQL gerenciado pelo Supabase em produção. A conexão usa o protocolo PostgreSQL e dispensa o SDK e as chaves de API do Supabase.

- Ler a URL PostgreSQL de `DB_URL`. No desenvolvimento, aceitar um `.env` local ignorado pelo Git. Em produção, injetar `DB_URL` como segredo do ambiente. Versionar apenas um `.env.example` com valor vazio ou fictício e omitir a URL completa dos logs e mensagens de erro.
- No Supabase, copiar a URL da opção **Connect**. Usar a conexão direta quando o host de execução alcançar o endpoint direto ou o **Session Pooler** quando a rede oferecer apenas IPv4 e o endpoint direto exigir IPv6. Exigir TLS no Supabase com `sslmode=require` ou `sslmode=verify-full` com o certificado CA configurado.
- Usar uma sessão PostgreSQL estável para o bloqueio da execução entre transações. A conexão direta e o Session Pooler preservam essa sessão. O Transaction Pooler devolve a conexão ao pool após cada transação e fica fora das opções para esta CLI. [Documentação de conexão do Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres)

O DDL em `src/transformacao/schema.sql` cria apenas o schema `bronze` e suas duas tabelas. Usar SQL e tipos nativos do PostgreSQL, com nomes qualificados pelo schema e sem dependências de extensões, funções ou papéis específicos do Supabase. Aplicar o mesmo arquivo nos dois ambientes com um papel autorizado a criar os objetos.

### Contratos e descoberta

| Coleta | Requisição e verificação |
| --- | --- |
| Cadastro | IBGE `/api/v1/localidades/estados` e `/api/v1/localidades/estados/25/municipios`. Obter a região da UF e a lista de códigos municipais oficiais. |
| Descoberta | IBGE `/api/v3/agregados/{agregado}/metadados` e `/periodos` sob o mesmo agregado. Guardar ambas as respostas e cruzar catálogo e cobertura por variável. |
| Municipal | IBGE `/api/v3/agregados/{agregado}/periodos/{ano}/variaveis/{variavel}` com `localidades=N6[...]`. População 6579/9324 em pessoas e PIB 5938/37, VAB total 5938/498 e VAB industrial 5938/517 em mil reais. |
| IPCA | IBGE `/api/v3/agregados/7060/periodos/{mes}/variaveis/63` com `localidades=N1[1]` e `classificacao=315[7169]`. Conferir `resultados[].classificacoes`, Brasil, AAAAMM e unidade de variação mensal. |
| Selic e câmbio | BCB `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados`. Usar 432 (% a.a.) e 10813 (R$/US$) com `formato=json`, `dataInicial` e `dataFinal`. Conferir lista de objetos com `data` brasileira dentro da janela e `valor` decimal em texto. |

Usar os períodos publicados para cada agregado e validar as séries no conteúdo retornado. Para população, incluir a referência mais recente e o ano exato cinco anos antes, se publicado. Verificar em ordem descendente os períodos candidatos de 5938 para encontrar abertura industrial com os dois VABs na Paraíba, inclusive fora do intervalo solicitado se necessário. Uma resposta válida com marcadores setoriais permite seguir para o ano anterior. Uma falha em um período candidato mantém a descoberta pendente. Incluir o PIB mais recente e o último par PIB e população do mesmo ano com cobertura observável para abastecer o cálculo posterior.

Para a janela nacional, buscar em ordem decrescente o último mês fechado comum em `America/Sao_Paulo` com insumos válidos para ele e para o mesmo mês do ano anterior. Conferir os 24 meses de IPCA, as janelas integrais de câmbio e a última meta Selic até o fim de cada mês, buscando a anterior à janela quando necessário. Registrar lacunas confirmadas e manter falhas ou respostas inválidas pendentes. Usar limites de até dez anos no SGS. A carga incremental consulta períodos novos ou incompletos, considerando os descendentes aceitos de lotes divididos, e relê os dois últimos períodos municipais e a janela nacional em nova execução. A retomada aproveita o plano já persistido e continua sua descoberta pendente com os insumos da mesma execução.

### Persistência, validação e retomada

Adotar o grão e as colunas do SPEC. Usar chave canônica determinística derivada da fonte, rota e parâmetros normalizados, com unicidade em `(execucao_id, chave)`. Ordenar a lista territorial antes de formar a chave. Persistir cadastro, metadados, períodos, requisições de dados e checagens individuais pelo mesmo contrato. Guardar o corpo recebido sem reserializar em `corpo` e o JSON integral em `resposta` quando decodificável, inclusive em respostas rejeitadas. Persistir o diagnóstico antes de seguir para a próxima tentativa. A atualização do lote grava juntos corpo, JSON, status HTTP e instante da resposta mais recente, além do contador acumulado. Se o corpo recebido for inválido, o campo JSON fica vazio. Uma falha sem resposta registra o erro e mantém a evidência HTTP anterior, se houver. Após o aceite, o lote fica imutável. Essa é uma decisão técnica baseada no grão de uma linha por requisição.

Conferir códigos, períodos, variáveis, unidade e estrutura antes do aceite. Inspecionar chaves repetidas de período antes de uma decodificação que as colapse e rejeitar valores conflitantes. Preservar duplicatas idênticas no corpo, zeros, valores negativos válidos no IPCA e marcadores de origem. Quando um município estiver omitido, persistir a checagem individual vinculada ao lote e aceitar a ausência somente com evidência válida.

Executar de forma sequencial com limite municipal configurável de até 100 códigos e intervalo inicial configurável de um segundo. Aplicar até cinco tentativas por ciclo, respeitando `Retry-After` para 429 e usando espera exponencial com jitter em timeout e 5xx. Dividir ao meio em caso de limitação por tamanho ou URL ou de timeout persistente sensível ao volume. Gravar o estado do pai e a criação dos filhos na mesma transação curta. Finalizar o pai quando as verificações e os filhos exigidos estiverem resolvidos. Ao retomar, usar a chave e os vínculos persistidos para aproveitar lotes aceitos e continuar filhos pendentes. Restringir a execução simultânea do mesmo ID com bloqueio por execução no PostgreSQL. Uma nova revisão recebe outro ID e preserva os lotes anteriores.

## Risks / Trade-offs

- Catálogo de períodos descreve o agregado e pode listar anos sem valores setoriais → conferir as duas séries de VAB e guardar os marcadores antes de selecionar a referência industrial.
- A contagem observada de 223 municípios descreve o recorte da exploração → conferir cada lote contra o cadastro obtido na própria execução.
- A completude de câmbio por calendário de sessões segue sem verificação → preservar toda a janela recebida e sua cobertura observável para avaliação posterior.

## Migration Plan

Após a aprovação, preparar o ambiente, configurar `DB_URL`, aplicar o DDL bronze em um PostgreSQL de teste e verificar a CLI com requisições controladas. Em caso de recuo, interromper a execução e preservar as tabelas e os lotes coletados para diagnóstico.
