"""Publicação transacional da Silver a partir das views oficiais."""

from collections import defaultdict
from datetime import date, datetime
from hashlib import sha256
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.ingestao.sources import MUNICIPALITIES, POP, STATES, parse_periods
from src.ingestao.store import Pending, json_text

from .normalize import (
    Batch, InvalidLot, SGS_ROUTE, municipality_catalog, normalize, payload, region_catalog, validate,
)

VERSION = "1"
LOCK = 641009513
LOT_VIEW = """
    SELECT l.*, e.iniciada_em, e.configuracao, e.referencias
    FROM bronze.lote_oficial l JOIN bronze.execucao_oficial e ON e.id=l.execucao_id
    WHERE e.status='aceita' AND l.status='aceito'
"""


def priority(row):
    return row["iniciada_em"], row["execucao_id"]


class Publisher:
    def __init__(self, connection):
        self.connection = connection
        self.lots = {}
        self.catalogs = {}
        self.dependencies = {}
        self.runs = {}

    def query(self, sql, **params):
        return self.connection.execute(text(sql), params)

    def many(self, sql, rows):
        if rows:
            self.connection.execute(text(sql), rows)

    def remember(self, row):
        self.lots[row["id"]] = row

    def dependency(self, row, route):
        key = row["execucao_id"], route
        if key in self.dependencies:
            return self.dependencies[key]
        evidence = self.query(
            LOT_VIEW + """
            AND l.rota=:route AND l.lote_pai_id IS NULL
            AND (e.iniciada_em,e.id)<=(:started,:run)
            ORDER BY e.iniciada_em DESC,e.id DESC,l.id LIMIT 1
            """, route=route, started=row["iniciada_em"], run=row["execucao_id"],
        ).mappings().one_or_none()
        if evidence is None:
            raise InvalidLot(row, f"dependência oficial ausente: {route}")
        self.remember(evidence)
        self.dependencies[key] = evidence
        return evidence

    def catalog(self, row, batch):
        municipal = self.dependency(row, MUNICIPALITIES)
        if municipal["id"] not in self.catalogs:
            state = self.dependency(municipal, STATES)
            if state["execucao_id"] != municipal["execucao_id"]:
                raise InvalidLot(municipal, "cadastro territorial sem lote de UF da mesma execução")
            names = validate(municipal, municipality_catalog, municipal["referencias"].get("municipios"))
            region = validate(state, region_catalog)
            self.catalogs[municipal["id"]] = region, names, state["id"]
        region, names, state_id = self.catalogs[municipal["id"]]
        batch.used.update((municipal["id"], state_id))
        batch.catalogs.append((municipal, region, names))
        return names

    def collect(self, ids):
        self.lots.clear()
        self.catalogs.clear()
        self.dependencies.clear()
        self.runs.clear()
        sources = defaultdict(dict)
        for run_id in ids:
            run = self.query("""
                SELECT * FROM bronze.execucao_oficial WHERE id=:id AND status='aceita'
                """, id=run_id).mappings().one_or_none()
            if run is None:
                raise Pending(f"Execução oficial aceita indisponível: {run_id}")
            rows = self.query(LOT_VIEW + " AND e.id=:id ORDER BY l.id", id=run_id).mappings().all()
            self.runs[str(run_id)] = run["configuracao"]
            reused = run["referencias"].get("lotes_municipais_reutilizados", {})
            if not rows and not any(reused.values()):
                raise Pending(f"Execução sem lotes aceitos: {run_id}")
            for row in rows:
                self.remember(row)
                sources[run_id][row["id"]] = row
            for group in reused.values():
                for lot_id in group:
                    inherited = self.query(
                        LOT_VIEW + """
                        AND (l.id=:lot OR l.execucao_id=(
                            SELECT execucao_id FROM bronze.lote_oficial WHERE id=:lot))
                        ORDER BY l.id
                        """, lot=lot_id,
                    ).mappings().all()
                    root = next((row for row in inherited if row["id"] == lot_id), None)
                    if (root is None or root["lote_pai_id"] is not None
                            or (priority(root) >= (run["iniciada_em"], run_id))):
                        raise Pending(f"Lote histórico inválido na execução {run_id}: {lot_id}")
                    tree = {lot_id}
                    for item in inherited:
                        if item["id"] == lot_id or item["lote_pai_id"] in tree:
                            tree.add(item["id"])
                            self.remember(item)
                            sources[root["execucao_id"]][item["id"]] = item
        result = Batch()
        for source in sorted(sources.values(), key=lambda rows: priority(next(iter(rows.values())))):
            rows = list(source.values())
            batch = Batch()
            for row in rows:
                if row["rota"] == MUNICIPALITIES:
                    self.catalog(row, batch)
                    break
            normalize(rows, self.dependency, lambda row: self.catalog(row, batch), batch)
            for row in rows:
                if row["rota"].endswith("/periodos"):
                    validate(row, lambda lot: parse_periods(
                        payload(lot), lot["rota"].endswith("/7060/periodos")))
                    batch.used.add(row["id"])
            result.used.update(batch.used)
            result.sgs_counts.update(batch.sgs_counts)
            result.catalogs.extend(batch.catalogs)
            result.municipal.update(batch.municipal)
            result.macro.update(batch.macro)
        return result

    def geography(self, catalogs):
        if not catalogs:
            return
        by_id = {row["id"]: (row, region, names) for row, region, names in catalogs}
        current = self.query("""
            SELECT l.* FROM silver.uf u JOIN bronze.lote_oficial l ON l.id=u.lote_cadastro_id
            JOIN bronze.execucao_oficial e ON e.id=l.execucao_id
            WHERE u.codigo_uf='25'
            """).mappings().one_or_none()
        for row, (region, region_name, uf_name), names in sorted(
            by_id.values(), key=lambda item: priority(item[0])
        ):
            update_current = current is None or self.later(row, current["id"])
            self.query("""
                INSERT INTO silver.regiao VALUES (:code,:name)
                ON CONFLICT (codigo_regiao) DO UPDATE SET nome=EXCLUDED.nome
                WHERE :latest
                """, code=region, name=region_name, latest=update_current)
            if update_current:
                self.query("""
                    INSERT INTO silver.uf VALUES ('25','PB',:name,:region,:lot)
                    ON CONFLICT (codigo_uf) DO UPDATE SET nome=EXCLUDED.nome,
                        codigo_regiao=EXCLUDED.codigo_regiao,lote_cadastro_id=EXCLUDED.lote_cadastro_id
                    """, name=uf_name, region=region, lot=row["id"])
                self.query("""
                    UPDATE silver.municipio SET ativo=false
                    WHERE codigo_uf='25' AND ativo AND NOT (codigo_ibge=ANY(:codes))
                    """, codes=list(names))
                current = row
            self.query("""
                INSERT INTO silver.municipio
                SELECT code,'25',name,:latest FROM jsonb_each_text(CAST(:names AS jsonb)) AS n(code,name)
                ON CONFLICT (codigo_ibge) DO UPDATE SET nome=EXCLUDED.nome,ativo=true
                WHERE :latest
                """, names=json_text(names), latest=update_current)

    def later(self, row, lot_id):
        other = self.lots.get(lot_id)
        if other is None:
            other = self.query(LOT_VIEW + " AND l.id=:lot", lot=lot_id).mappings().one()
            self.remember(other)
        return priority(row) >= priority(other)

    def facts(self, batch):
        days = {key[2] for key in batch.macro}
        days.update(date(year, 1, 1) for _, _, year in batch.municipal)
        if days:
            self.query("""
                INSERT INTO silver.calendario
                SELECT day,extract(year FROM day),extract(month FROM day)
                FROM unnest(CAST(:days AS date[])) AS d(day)
                ON CONFLICT DO NOTHING
                """, days=sorted(days))
        self.many("""
            INSERT INTO silver.indicador VALUES (:aggregate,:variable,:name,:unit,:standard,:factor)
            ON CONFLICT DO NOTHING
            """, [dict(aggregate=s.aggregate, variable=s.variable, name=s.name, unit=s.unit,
                        standard=s.unit if s == POP else "Reais", factor=1 if s == POP else 1000)
                  for s in dict.fromkeys(key[0] for key in batch.municipal)])
        self.upsert(
            "observacao", ("agregado_id", "variavel_id", "codigo_ibge", "ano"),
            {"referencia": lambda key: date(key[-1], 1, 1)},
            {(s.aggregate, s.variable, code, year): value
             for (s, code, year), value in batch.municipal.items()},
        )
        self.upsert("observacao_macro", ("fonte", "serie", "referencia"), {}, batch.macro)

    def upsert(self, table, keys, extra, facts):
        if not facts:
            return
        columns = (*keys, *extra, "valor", "status", "valor_origem", "lote_id")
        rows = []
        for key, (value, raw, lot) in facts.items():
            row = dict(zip(keys, key))
            row.update({name: resolve(key) for name, resolve in extra.items()})
            row.update(valor=value, status="observado" if value is not None else "ausente_origem",
                       valor_origem=raw, lote_id=lot)
            rows.append(row)
        # Envia os fatos em uma consulta, inclusive com o Session Pooler.
        # Representa decimais como texto no transporte para preservar precisão.
        types = dict(agregado_id="integer", variavel_id="integer", codigo_ibge="char(7)",
                     ano="smallint", referencia="date", fonte="text", serie="text",
                     valor="numeric", status="text", valor_origem="text", lote_id="bigint")
        schema = ",".join(f"{column} {types[column]}" for column in columns)
        serializable = [
            {name: str(value) if name in {"valor", "referencia"} and value is not None
             else value for name, value in row.items()}
            for row in rows
        ]
        self.query(f"""
            INSERT INTO silver.{table} ({','.join(columns)})
            SELECT {','.join(columns)} FROM jsonb_to_recordset(CAST(:data AS jsonb)) AS src({schema})
            ON CONFLICT ({','.join(keys)}) DO UPDATE SET valor=EXCLUDED.valor,
                status=EXCLUDED.status,valor_origem=EXCLUDED.valor_origem,lote_id=EXCLUDED.lote_id
            WHERE EXISTS (
                SELECT 1 FROM bronze.lote_oficial incoming
                JOIN bronze.execucao_oficial ie ON ie.id=incoming.execucao_id
                JOIN bronze.lote_oficial previous ON previous.id={table}.lote_id
                JOIN bronze.execucao_oficial pe ON pe.id=previous.execucao_id
                WHERE incoming.id=EXCLUDED.lote_id
                  AND (ie.iniciada_em,ie.id)>=(pe.iniciada_em,pe.id)
            )
            """, data=json_text(serializable))

    def evidence(self, batch):
        # A CLI Silver também funciona durante a implantação anterior à migração auxiliar.
        if self.query("SELECT to_regclass('silver.evidencia')").scalar_one() is None:
            return
        rows = []
        for lot in sorted(batch.used):
            row = self.lots[lot]
            route, params = row["rota"], row["parametros"]
            periods = None
            start = end = None
            if route.endswith("/periodos"):
                periods = sorted(parse_periods(payload(row), route.endswith("/7060/periodos")))
            if SGS_ROUTE.fullmatch(route):
                start, end = (datetime.strptime(params[key], "%d/%m/%Y").date()
                              for key in ("dataInicial", "dataFinal"))
            body = row["corpo"]
            rows.append(dict(lote_id=lot, execucao_bronze_id=str(row["execucao_id"]), rota=route,
                             parametros=params, lote_pai_id=row["lote_pai_id"], periodos=periods,
                             sha256=sha256(body.encode()).hexdigest() if body is not None else None,
                             janela_inicio=str(start) if start else None,
                             janela_fim=str(end) if end else None,
                             sgs_observacoes=batch.sgs_counts.get(lot),
                             precedencia=row["iniciada_em"].isoformat()))
        self.query("""
            INSERT INTO silver.evidencia
            SELECT * FROM jsonb_populate_recordset(NULL::silver.evidencia,CAST(:rows AS jsonb))
            ON CONFLICT DO NOTHING
            """, rows=json_text(rows))
        self.many("""
            INSERT INTO silver.dependencia_evidencia VALUES (:run,:route,:lot)
            ON CONFLICT DO NOTHING
            """, [dict(run=run, route=route, lot=row["id"])
                  for (run, route), row in self.dependencies.items() if row["id"] in batch.used])
        self.many("""
            INSERT INTO silver.cadastro_evidencia VALUES (:municipal,:state)
            ON CONFLICT DO NOTHING
            """, [dict(municipal=lot, state=entry[2]) for lot, entry in self.catalogs.items()])

    def lock(self):
        self.query("SELECT pg_advisory_xact_lock(:key)", key=LOCK)

    def write(self, ids, load_id):
        batch = self.collect(ids)
        self.geography(batch.catalogs)
        self.facts(batch)
        self.evidence(batch)
        manifest = dict(
            lotes=sorted(batch.used),
            configuracoes=self.runs | {
                str(self.lots[lot]["execucao_id"]): self.lots[lot]["configuracao"]
                for lot in sorted(batch.used)
            },
        )
        self.query("""
            INSERT INTO silver.carga (id,execucoes,versao,status,manifesto)
            VALUES (:id,:runs,:version,'aceita',CAST(:manifest AS jsonb))
            """, id=load_id, runs=ids, version=VERSION, manifest=json_text(manifest))

    def publish(self, ids):
        ids = list(dict.fromkeys(ids))
        load_id = uuid4()
        try:
            with self.connection.begin():
                self.lock()
                self.write(ids, load_id)
        except (InvalidLot, Pending, SQLAlchemyError) as exc:
            reason = str(exc) if isinstance(exc, (Pending, InvalidLot)) else "falha PostgreSQL na carga"
            lot = exc.lot_id if isinstance(exc, InvalidLot) else None
            if lot is not None:
                reason = f"Execução {exc.run_id}, lote {lot}: {reason}"
            try:
                with self.connection.begin():
                    self.query("""
                        INSERT INTO silver.carga (id,execucoes,versao,status,lote_id,erro)
                        VALUES (:id,:runs,:version,'falha',:lot,:reason)
                        """, id=load_id, runs=ids, version=VERSION, lot=lot, reason=reason)
            except SQLAlchemyError:
                reason += " (registro operacional indisponível)"
            raise Pending(f"Carga {load_id}: {reason}") from None
        return load_id
