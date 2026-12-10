"""Orquestração Silver e Gold com uma transação e um apontador de publicação."""

import json
from datetime import date, datetime
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from sqlalchemy.exc import SQLAlchemyError

from src.ingestao.store import Pending, json_text

from .macro import monthly, signal
from .municipal import indicators
from .normalize import InvalidLot
from .publish import VERSION as SILVER_VERSION, Publisher
from .ranking import CRITERIA, evaluate

VERSION = "1"
CONFIG = Path(__file__).resolve().parents[2] / "config" / "unidades_simuladas.json"


def serialize(value, *, exact=False):
    if isinstance(value, dict):
        return {key: serialize(item, exact=exact) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [serialize(item, exact=exact) for item in value]
    if isinstance(value, (Fraction, Decimal)):
        fraction = Fraction(value)
        if exact:
            return str(fraction)
        with localcontext() as context:
            context.prec = max(60, len(str(abs(fraction.numerator))) + 30)
            return format(Decimal(fraction.numerator) / Decimal(fraction.denominator), "f")
    if isinstance(value, (UUID, date)):
        return str(value)
    return value


def digest(value):
    return sha256(json_text(serialize(value, exact=True)).encode()).hexdigest()


def configuration():
    try:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        codes = [entry["codigo_ibge"] for entry in config["unidades"]]
        if (config["natureza"] != "simulada" or config["uf_ibge"] != "25"
                or config["definida_antes_do_ranking"] is not True or len(set(codes)) != 2
                or len(codes) != 2
                or any(len(code) != 7 or not code.isascii() or not code.isdecimal()
                       or not code.startswith("25") for code in codes)):
            raise ValueError
    except (KeyError, TypeError, AttributeError, ValueError, OSError):
        raise Pending("Configuração das unidades simuladas inválida.") from None
    return config, codes


def source(publisher, open_month):
    def rows(sql, **params):
        return [dict(row) for row in publisher.query(sql, **params).mappings()]

    places = rows("""
        SELECT m.*,u.codigo_regiao,u.lote_cadastro_id,c.lote_ufs_id
        FROM silver.municipio m JOIN silver.uf u USING (codigo_uf)
        LEFT JOIN silver.cadastro_evidencia c ON c.lote_municipios_id=u.lote_cadastro_id
        WHERE codigo_uf='25' ORDER BY codigo_ibge
        """)
    municipal = rows("""
        SELECT o.*,i.unidade_origem,i.unidade_padrao,i.fator_conversao
        FROM silver.observacao o JOIN silver.indicador i USING (agregado_id,variavel_id)
        JOIN silver.municipio m USING (codigo_ibge)
        WHERE m.codigo_uf='25' AND (o.agregado_id,o.variavel_id) IN
            ((6579,9324),(5938,37),(5938,498),(5938,517))
        ORDER BY agregado_id,variavel_id,codigo_ibge,ano
        """)
    macro = rows("""
        SELECT * FROM silver.observacao_macro WHERE referencia<:month
        ORDER BY fonte,serie,referencia
        """, month=open_month)
    evidence = rows("""
        SELECT lote_id,execucao_bronze_id,rota,parametros,lote_pai_id,sha256,periodos,
               janela_inicio,janela_fim,sgs_observacoes,
               row_number() OVER (PARTITION BY rota ORDER BY precedencia DESC,
                                  execucao_bronze_id DESC,lote_id DESC) AS ordem
        FROM silver.evidencia ORDER BY lote_id
        """)
    population_catalog = next((row for row in evidence
                               if row["rota"].endswith("/6579/periodos") and row["ordem"] == 1), None)
    population_years = (set(map(int, population_catalog["periodos"])) if population_catalog else
                        {row["ano"] for row in municipal if row["variavel_id"] == 9324})
    windows = [row for row in evidence if row["rota"].endswith(".10813/dados")
               and row["janela_inicio"] < open_month]
    bundle = dict(municipios=places, fatos=municipal, macro=macro)
    lots = {row["lote_id"] for row in municipal + macro + windows}
    for place in places:
        lots.update((place["lote_cadastro_id"], place["lote_ufs_id"]))
    if population_catalog:
        lots.add(population_catalog["lote_id"])
    # Percorre as árvores de requisições para preservar evidências de divisão.
    by_id = {row["lote_id"]: row for row in evidence}
    for lot in tuple(lots):
        while lot in by_id and by_id[lot]["lote_pai_id"] is not None:
            lot = by_id[lot]["lote_pai_id"]
            lots.add(lot)
    runs = {by_id[lot]["execucao_bronze_id"] for lot in lots if lot in by_id}
    dependencies = rows("""
        SELECT * FROM silver.dependencia_evidencia
        WHERE execucao_bronze_id=ANY(CAST(:runs AS uuid[]))
        ORDER BY execucao_bronze_id,rota
        """, runs=sorted(runs))
    lots.update(row["lote_id"] for row in dependencies)
    bundle["dependencias"] = dependencies
    bundle["lotes"] = [{key: value for key, value in row.items() if key != "ordem"}
                       for row in evidence if row["lote_id"] in lots]
    bundle["lotes_sem_metadados"] = sorted(lot for lot in lots if lot is not None and lot not in by_id)
    return bundle, population_years, windows


def write_rows(publisher, table, rows, keys=(), columns=()):
    # Os nomes de tabela e coluna são definidos no módulo. Os dados são parâmetros.
    dataset = f"jsonb_populate_recordset(NULL::gold.{table}, CAST(:rows AS jsonb))"
    params = {"rows": json_text(serialize(rows))}
    conflict = ""
    if keys:
        update = ",".join(f"{column}=EXCLUDED.{column}" for column in columns if column not in keys)
        changed = " OR ".join(
            f"{table}.{column} IS DISTINCT FROM EXCLUDED.{column}"
            for column in columns if column not in keys and column != "atualizado_em")
        conflict = f"ON CONFLICT ({','.join(keys)}) DO UPDATE SET {update} WHERE {changed}"
    publisher.query(f"INSERT INTO gold.{table} SELECT * FROM {dataset} {conflict}", **params)
    if keys:
        match = " AND ".join(f"incoming.{key}=old.{key}" for key in keys)
        publisher.query(f"""
            DELETE FROM gold.{table} old WHERE NOT EXISTS
                (SELECT 1 FROM {dataset} incoming WHERE {match})
            """, **params)


def promote(publisher, publication_id):
    publisher.query("""
        INSERT INTO gold.ativa VALUES (true,:id)
        ON CONFLICT (unica) DO UPDATE SET execucao_id=EXCLUDED.execucao_id
        """, id=publication_id)


def write_gold(publisher, load_id, open_month):
    config, units = configuration()
    bundle, population_years, windows = source(publisher, open_month)
    annual, current, profiles, years = indicators(bundle["municipios"], bundle["fatos"],
                                                   population_years)
    macro = monthly(bundle["macro"], windows, open_month)
    inputs = dict(insumos=bundle, configuracao=config, versao=VERSION, versao_silver=SILVER_VERSION,
                  ultimo_mes=max(macro, default=None))
    identity = digest(inputs)
    active = publisher.query("""
        SELECT p.id,p.hash_insumos FROM gold.ativa a JOIN gold.publicacao p ON p.id=a.execucao_id
        """).one_or_none()
    if active and identity == active.hash_insumos:
        return active.id, "sem_novidade"
    rankings, scenarios, audit = evaluate(profiles, units)
    publication_id = uuid4()
    now = datetime.now(ZoneInfo("America/Sao_Paulo"))
    origin_loads = publisher.query("""
        SELECT DISTINCT ON (lot.id) lot.id::bigint AS lote_id,c.id AS carga_silver_id
        FROM silver.carga c
        CROSS JOIN LATERAL jsonb_array_elements_text(c.manifesto->'lotes') AS lot(id)
        WHERE c.status='aceita' AND lot.id::bigint=ANY(CAST(:lots AS bigint[]))
        ORDER BY lot.id,c.registrada_em,c.id
        """, lots=[row["lote_id"] for row in bundle["lotes"]] + bundle["lotes_sem_metadados"])
    manifest = serialize(inputs, exact=True) | dict(
        cargas_silver_por_lote={str(row.lote_id): row.carga_silver_id for row in origin_loads},
        hash_configuracao=digest(config), referencias=serialize(years),
        calibracao=serialize(audit, exact=True),
        fechamento=max(macro, default=None),
        sensibilidade_minima=min(item["intersecao"] for item in scenarios if "intersecao" in item))
    publisher.query("""
        INSERT INTO gold.publicacao (id,carga_silver_id,hash_insumos,manifesto)
        VALUES (:id,:silver,:hash,CAST(:manifest AS jsonb))
        """, id=publication_id, silver=load_id, hash=identity,
        manifest=json_text(serialize(manifest)))
    write_rows(publisher, "painel_municipal_anual",
               [row | {"atualizado_em": now} for row in annual], ("codigo_ibge", "ano"), (
                   "municipio", "uf", "populacao", "pib_brl", "vab_total_brl",
                   "vab_industria_brl", "pib_per_capita_brl", "participacao", "medidas",
                   "atualizado_em"))
    write_rows(publisher, "indicadores_municipio", current, ("codigo_ibge",), (
        "municipio", "uf", "regiao", "populacao", "pib_brl", "pib_per_capita_brl", "crescimento",
        "medidas"))
    write_rows(publisher, "contexto_macro", list(macro.values()), ("mes",), (
        "selic", "cambio", "ipca", "ipca_12m", "cotacoes", "primeira_cotacao", "ultima_cotacao",
        "selic_data", "series", "selic_estado", "ipca_estado", "cambio_estado", "sessoes_esperadas",
        "lotes"))
    for row in rankings:
        measures = row["medidas"]
        row.update({key: value["valor"] for key, value in measures.items()})
        row.update(execucao_id=publication_id, ano_populacao=years["populacao"],
                   ano_base=years["base"], ano_industria=years["industria"])
        columns = ("nota_participacao", "nota_vab", "nota_populacao", "nota_crescimento",
                   "nota_semelhanca")
        row.update({column: row.get("notas", {}).get(key) for column, key in zip(columns, CRITERIA)})
    write_rows(publisher, "ranking_expansao", rankings)
    economic_signal = signal(macro)
    for name in ("selic", "cambio", "ipca"):
        terms = economic_signal.get("comparacao", {}).get(name)
        if terms is None:
            continue
        economic_signal.update({f"{name}_{key}": terms[key]
                                for key in ("atual", "anterior", "variacao", "tendencia")})
    write_rows(publisher, "sinal_economico", [economic_signal | {"execucao_id": publication_id}])
    write_rows(publisher, "validacao_ranking",
               [row | {"execucao_id": publication_id, "detalhes": row} for row in scenarios])
    promote(publisher, publication_id)
    return publication_id, "publicada"


def publish_joint(connection, ids, *, today=None):
    publisher = Publisher(connection)
    ids = list(dict.fromkeys(ids))
    attempt_id, load_id = uuid4(), uuid4()
    open_month = (today or datetime.now(ZoneInfo("America/Sao_Paulo")).date()).replace(day=1)
    try:
        with connection.begin():
            publisher.lock()
            publisher.write(ids, load_id)
            publication_id, status = write_gold(publisher, load_id, open_month)
            publisher.query("""
                INSERT INTO gold.tentativa (id,execucoes_bronze,carga_silver_id,execucao_id,estado)
                VALUES (:id,:runs,:silver,:gold,:status)
                """, id=attempt_id, runs=ids, silver=load_id, gold=publication_id, status=status)
    except (InvalidLot, Pending, SQLAlchemyError, ValueError, TypeError, ArithmeticError) as exc:
        reason = "falha PostgreSQL ou dados inválidos na publicação conjunta"
        if isinstance(exc, Pending):
            reason = str(exc)
        elif isinstance(exc, InvalidLot):
            reason = f"Evidência inválida na execução {exc.run_id}, lote {exc.lot_id}"
        try:
            with connection.begin():
                publisher.query("""
                    INSERT INTO gold.tentativa (id,execucoes_bronze,estado,erro)
                    VALUES (:id,:runs,'falha',:error)
                    """, id=attempt_id, runs=ids, error=reason)
        except SQLAlchemyError:
            reason += " (registro operacional indisponível)"
        raise Pending(f"Tentativa {attempt_id}: {reason}") from None
    return publication_id, status
