# Estratégia de testes

`.venv/bin/python exploration/check_scenarios.py` executou seis verificações, todas aprovadas na execução final. Os resultados esperados foram calculados sobre dados sintéticos e conferidos com aritmética exata, sem importar código de produção. A primeira execução encontrou um erro de soma no valor esperado do score. O total corrigido foi verificado por contribuição individual. [Script](../exploration/check_scenarios.py) · [Resultado](../exploration/synthetic_results.txt)

| Requisito | Entrada sintética | Resultado esperado independente |
|---|---|---|
| Configuração das referências | JSON com dois códigos autorizados | João Pessoa 2507507, Campina Grande 2504009, UF 25, natureza simulada e definição prévia |
| Unidades e denominadores | PIB 240.000 mil reais e 40.000 pessoas; VAB 20 de total 80; população de 32.000 para 40.000 | PIB per capita R$ 6.000; participação 25%; crescimento 25% |
| Notas e score | Candidato com notas normalizadas 50, 50, 50 e 25. Perfis normalizados (0,50,50,25) e (100,100,0,0) | Distâncias 12,5 e 43,75, semelhança 87,5. Contribuições 15 + 10 + 10 + 3,75 + 13,125 = 51,875 |
| Sensibilidade | 12 candidatos com notas iguais dentro de cada candidato e crescentes de 1 a 12 | Os pesos normalizados somam 100%. Todos os 32 cenários mantêm as posições de 12 a 3 no Top 10, com interseção 10 |
| Sinal | Selic 13 → 12, dólar 6 → média de 5 e 6. IPCA anterior acumulado de 3%, atual com dez taxas zero, 1% e 2% | Selic −1 p.p., dólar −0,5 R$/US$, IPCA 3,02% (+0,02 p.p.), dois favoráveis |
| Terço superior | Onze classificados, posições (2,4) e (2,5) | Limite 4. Primeiro par passa e segundo falha |

## Cenários de integração a verificar após implementação

| Requisito | Cenário e resultado esperado |
|---|---|
| Bronze fiel e tratamento silver | Resposta com `"0"`, `"-"` e `"..."`. Bronze preserva os três literais. Silver gera zero e dois nulos com estado de origem. Resposta HTTP inválida mantém o lote pendente |
| Idempotência e conflito | Repetir lote aceito da mesma execução sem duplicar. Duplicata idêntica converge. Dois valores conflitantes na mesma resposta impedem validar o lote |
| Temporalidade | PIB em 2023 e população em 2024 não produzem PIB per capita nesse par. População-base nula ou zero deixa crescimento indisponível. Ausência em um mês do IPCA impede compor a janela |
| Ranking | Excluir referências e municípios abaixo de 30 mil da classificação de expansão. Perfil ausente ou menos de dez pontuáveis conserva a publicação válida anterior. Notas de critério constante são 50. Coordenadas de referência fora do intervalo são limitadas. Em empate exato, aplicar indústria e depois código |
| Revisão e recuperação | Revisar um lote usado em publicação anterior. A nova versão reflete os insumos atualizados e a anterior pode ser reconstruída. Falha transacional e retomada obsoleta não mudam o apontador da versão válida |
| Automação e aceite | Validar execução n8n com novidade, sem novidade e com falha. Conferir app anônimo, acesso do app apenas à gold, notas no Top 10 e identificação do Top 3 e motivos em até 30 segundos |

Os seis resultados executados validam os oráculos e a configuração. Os cenários de integração acima são planejados.
