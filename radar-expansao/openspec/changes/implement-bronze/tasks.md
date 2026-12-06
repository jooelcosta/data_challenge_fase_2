# Tarefas

## 1. Ambiente e armazenamento

- [x] 1.1 Preparar o ambiente Python 3.12 e as dependências de bronze em `requirements.txt`. Verificar instalação em uma `venv` e documentar o comando no README.
- [x] 1.2 Configurar `DB_URL` e documentar PostgreSQL local, conexão direta e Session Pooler com TLS no Supabase. Verificar que `.env` é ignorado, `.env.example` usa apenas valor vazio ou fictício e os testes de configuração ausente e falha de conexão preservam o sigilo das credenciais.
- [x] 1.3 Criar o DDL portável de `bronze.execucao` e `bronze.lote` e a persistência da chave, estados e evidências. Verificar as restrições em PostgreSQL de teste e testar a igualdade exata do corpo original, JSON integral com literais de origem, corpo inválido após resposta JSON e falha de transporte após resposta HTTP.

## 2. Clientes e descoberta

- [x] 2.1 Implementar IBGE Localidades, metadados, períodos e dados municipais e IPCA. Verificar rotas e parâmetros, 498 e 517, identidade e categoria do IPCA, valores especiais, chaves conflitantes e cobertura municipal incompleta com respostas simuladas.
- [x] 2.2 Implementar o cliente SGS 432 e 10813. Verificar parâmetros e datas brasileiras, limite de janela e preservação dos textos decimais com respostas simuladas.
- [x] 2.3 Planejar referências municipais e nacionais. Testar população sem ano-base exato, PIB sem abertura setorial, a janela de 24 meses do IPCA, mês fechado no fuso do projeto, busca de Selic anterior e distinção entre lacuna nacional confirmada e verificação interrompida por falha.
- [x] 2.4 Planejar lotes determinísticos e checagens individuais. Testar ordem dos N6, divisão 100/100/23, distinção entre ausência confirmada e falha na consulta individual e identidade estável da requisição.

## 3. Execução e recuperação

- [x] 3.1 Aplicar limitação de chamadas, timeout, `Retry-After`, backoff e divisão persistida dos lotes. Testar o teto de tentativas, erro de parâmetro, retomada de filhos e falha persistente para um município com transporte e espera simulados.
- [x] 3.2 Expor os comandos de carga inicial, incremental, revisão e retomada na CLI e documentar exemplos. Testar seleção de períodos incompletos e dos dois últimos publicados, revisão municipal e nacional em novo ID, reuso de lote aceito, rejeição de retomada simultânea do mesmo ID e saída diferente de zero com pendência.
- [x] 3.3 Executar a suíte unitária e verificar em PostgreSQL de teste uma carga controlada com sucesso parcial, retomada e nova revisão. Registrar comandos, estados, proveniência dos lotes e evidência de que uma revisão preserva o lote aceito anterior.
- [ ] 3.4 Em um Supabase de teste autorizado, aplicar o mesmo DDL e verificar TLS, gravação e leitura de um lote controlado e exclusão mútua após commit pelo modo de conexão usado pelo host. Registrar a evidência sem expor a URL nem as credenciais.

[Evidências locais e pendências remotas](../../../docs/validacao_bronze.md)
