tenta fazer a conexao novamente usando os novos dados

## Resposta

As duas conexões, `DB_URL` e `DB_READ_URL`, funcionaram com TLS. Os schemas `bronze`, `silver` e `gold` existem e retornaram zero objetos visíveis na consulta a tabelas e views. O bloqueio por sessão da Bronze permaneceu ativo após o commit.

Podemos seguir com as camadas. O próximo passo no Supabase é aplicar o DDL da Bronze e validar a gravação e leitura de um lote controlado. Este reteste fez apenas consultas e verificou o bloqueio de sessão.
