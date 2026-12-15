-- Executar com papel de auditoria. O snapshot mantém todas as leituras na mesma versão.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;

SELECT a.execucao_id, p.carga_silver_id, p.criada_em, p.hash_insumos,
       p.manifesto->'referencias' AS referencias, p.manifesto->'fechamento' AS fechamento,
       p.manifesto->'sensibilidade_minima' AS sensibilidade_minima
FROM gold.ativa a JOIN gold.publicacao p ON p.id=a.execucao_id;

SELECT id, estado, registrada_em, execucoes_bronze, carga_silver_id, execucao_id, erro
FROM gold.tentativa ORDER BY registrada_em DESC, id DESC LIMIT 10;

SELECT ano, uf, count(*) AS linhas, count(populacao) AS com_populacao,
       count(pib_brl) AS com_pib, count(vab_industria_brl) AS com_vab_industrial,
       count(pib_per_capita_brl) AS com_pib_per_capita
FROM gold.painel_municipal_anual GROUP BY ano,uf ORDER BY ano,uf;

SELECT i.uf, m.key AS medida, m.value->>'ano' AS ano, m.value->>'estado' AS estado, count(*)
FROM gold.indicadores_municipio i CROSS JOIN LATERAL jsonb_each(i.medidas) m
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4;

SELECT r.posicao, r.posicao<=3 AS top3, r.codigo_ibge, i.municipio, r.score,
       r.participacao, r.vab_industria_brl, r.vab_total_brl, r.populacao, r.crescimento,
       r.ano_populacao,r.ano_base,r.ano_industria,
       r.nota_participacao,r.nota_vab,r.nota_populacao,r.nota_crescimento,r.nota_semelhanca,
       r.pesos, r.contribuicoes
FROM gold.ranking_expansao r JOIN gold.ativa a USING (execucao_id)
JOIN gold.indicadores_municipio i USING (codigo_ibge)
WHERE r.posicao<=10 ORDER BY r.posicao;

SELECT r.codigo_ibge, r.motivo, r.impedimentos, r.medidas
FROM gold.ranking_expansao r JOIN gold.ativa a USING (execucao_id)
WHERE r.elegibilidade='excluido' ORDER BY r.motivo,r.codigo_ibge;

SELECT * FROM gold.contexto_macro ORDER BY mes;
SELECT s.* FROM gold.sinal_economico s JOIN gold.ativa a USING (execucao_id);

SELECT v.cenario, v.intersecao, v.resultado, v.pesos, v.detalhes->'pior' AS pior,
       v.detalhes->'top10' AS top10
FROM gold.validacao_ranking v JOIN gold.ativa a USING (execucao_id)
WHERE v.intersecao IS NOT NULL ORDER BY v.intersecao,v.cenario;

SELECT count(*) AS cenarios, min(v.intersecao) AS pior_intersecao,
       count(*)=32 AND min(v.intersecao)>=7 AS atende_meta_sensibilidade
FROM gold.validacao_ranking v JOIN gold.ativa a USING (execucao_id)
WHERE v.intersecao IS NOT NULL;

SELECT v.* FROM gold.validacao_ranking v JOIN gold.ativa a USING (execucao_id)
WHERE v.cenario='retroativo';

SELECT p.id, p.manifesto->>'versao' AS versao, p.manifesto->>'versao_silver' AS versao_silver,
       p.manifesto->>'hash_configuracao' AS hash_configuracao, p.manifesto->'calibracao' AS calibracao,
       p.manifesto->'insumos'->'lotes_sem_metadados' AS lotes_sem_metadados,
       p.manifesto->'cargas_silver_por_lote' AS cargas_silver_por_lote,
       jsonb_array_length(p.manifesto->'insumos'->'lotes') AS lotes_com_metadados
FROM gold.publicacao p JOIN gold.ativa a ON a.execucao_id=p.id;

-- Zero linhas indica ausência de duplicatas.
SELECT 'ranking/codigo' AS chave, execucao_id::text AS versao, codigo_ibge::text AS valor, count(*)
FROM gold.ranking_expansao GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'ranking/posicao',execucao_id::text,posicao::text,count(*)
FROM gold.ranking_expansao WHERE posicao IS NOT NULL GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'painel/municipio-ano',ano::text,codigo_ibge::text,count(*)
FROM gold.painel_municipal_anual GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'indicadores/municipio','corrente',codigo_ibge::text,count(*)
FROM gold.indicadores_municipio GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'macro/mes','corrente',mes::text,count(*)
FROM gold.contexto_macro GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'sinal/publicacao',execucao_id::text,'sinal',count(*)
FROM gold.sinal_economico GROUP BY 1,2,3 HAVING count(*)>1
UNION ALL
SELECT 'validacao/cenario',execucao_id::text,cenario,count(*)
FROM gold.validacao_ranking GROUP BY 1,2,3 HAVING count(*)>1;

COMMIT;
