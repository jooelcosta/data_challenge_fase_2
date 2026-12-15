"""Validação e normalização de evidências aceitas pela Bronze."""

import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, localcontext

from src.ingestao.collector import decode
from src.ingestao.pipeline import no_sgs_values
from src.ingestao.sources import (
    ABSENT, AGGREGATES, IPCA, MUNICIPAL, MUNICIPALITIES, N6, POP, STATES,
    ibge_values, metadata, municipalities, parse_periods, require,
    series_request, sgs_request, sgs_values, states,
)

SERIES = {(str(s.aggregate), str(s.variable)): s for s in (*MUNICIPAL, IPCA)}
DATA_ROUTE = re.compile(rf"{AGGREGATES}/([0-9]+)/periodos/([0-9]+)/variaveis/([0-9]+)")
SGS_ROUTE = re.compile(r"/dados/serie/bcdata\.sgs\.(432|10813)/dados")
DIVIDED = "lote concluído pelos filhos"
CHECKED_ABSENCE = "ausência territorial confirmada"


class InvalidLot(ValueError):
    def __init__(self, row, message):
        self.lot_id = row["id"]
        self.run_id = row["execucao_id"]
        super().__init__(message)


def validate(row, operation, *args):
    try:
        return operation(row, *args)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError) as exc:
        if isinstance(exc, InvalidLot):
            raise
        message = str(exc) if type(exc) is ValueError else "estrutura da evidência inválida"
        raise InvalidLot(row, message) from exc


def payload(row, *, sgs=False):
    code = row["http_status"]
    require(code is not None and row["coletado_em"] is not None, "evidência HTTP ausente")
    data = decode(row["corpo"], strict=True)
    require(data == row["resposta"], "JSON diverge do corpo original")
    if sgs and no_sgs_values(code, data):
        return []
    require(200 <= code < 300, "HTTP inválido")
    return data


def municipal_codes(row, series, period):
    params = row["parametros"]
    match = re.fullmatch(r"N6\[([^\]]+)\]", params["localidades"])
    require(match is not None, "parâmetro territorial inválido")
    codes = match[1].split(",")
    require(all(N6.fullmatch(code) for code in codes), "código municipal inválido")
    request = series_request(series, period, codes)
    require((row["fonte"], row["rota"], params) ==
            (request.source, request.route, request.params), "requisição municipal divergente")
    return set(codes)


def municipal_tree(row, series, period, descendants, used):
    used.add(row["id"])
    codes = municipal_codes(row, series, period)
    children = descendants.get(row["id"], ())
    split = row["erro"] == DIVIDED
    if split:
        require(len(children) >= 2, "divisão sem partições aceitas")
        values = {}
    else:
        values = {code: (value, row["id"]) for code, value in
                  ibge_values(payload(row), series, period, codes).items()}

    remaining = codes - values.keys()
    for child in children:
        child_codes = validate(child, municipal_codes, series, period)
        require(child_codes <= remaining and (split or len(child_codes) == 1),
                "partições ou checagens incompatíveis")
        values.update(validate(child, municipal_tree, series, period, descendants, used))
        remaining -= child_codes
    if remaining:
        require(not children and len(codes) == 1 and row["erro"] == CHECKED_ABSENCE,
                "ausência territorial sem confirmação individual")
        values[next(iter(remaining))] = (None, row["id"])
    return values


def municipality_catalog(row, expected_count):
    require(row["fonte"] == "IBGE" and row["parametros"] == {}, "cadastro municipal divergente")
    data = payload(row)
    codes = municipalities(data)
    require(len(codes) == expected_count, "cadastro municipal diverge da cobertura registrada")
    return {str(item["id"]): item["nome"] for item in data}


def region_catalog(row):
    require(row["fonte"] == "IBGE" and row["parametros"] == {}, "cadastro de UFs divergente")
    data = payload(row)
    region = states(data)
    uf = next(item for item in data if str(item["id"]) == "25")
    require(re.fullmatch(r"[0-9]", str(region["id"])) and isinstance(region["nome"], str)
            and isinstance(uf["nome"], str) and uf["nome"], "cadastro de UFs inválido")
    return str(region["id"]), region["nome"], uf["nome"]


def catalog_payload(row, series, period):
    require(row["fonte"] == "IBGE" and row["parametros"] == {}, "catálogo divergente")
    data = payload(row)
    if row["rota"].endswith("/metadados"):
        metadata(data, (series,))
    else:
        require(period in parse_periods(data, series == IPCA), "período ausente do catálogo")


def ibge_value(raw, series):
    if raw is None or raw in ABSENT:
        return None
    value = Decimal(raw)
    if series == POP:
        require(value == value.to_integral_value(), "população fracionária")
    elif series != IPCA:
        with localcontext() as context:
            context.prec = len(value.as_tuple().digits) + 3
            value *= 1000
    return value


def ipca(row, period):
    request = series_request(IPCA, period)
    require((row["fonte"], row["rota"], row["parametros"]) ==
            (request.source, request.route, request.params), "requisição IPCA divergente")
    return ibge_values(payload(row), IPCA, period, ("1",))["1"]


def sgs(row, code):
    params = row["parametros"]
    start, end = (datetime.strptime(params[key], "%d/%m/%Y").date()
                  for key in ("dataInicial", "dataFinal"))
    request = sgs_request(int(code), start, end)
    require((row["fonte"], row["rota"], params) ==
            (request.source, request.route, request.params), "requisição SGS divergente")
    return sgs_values(payload(row, sgs=True), start, end)


@dataclass
class Batch:
    catalogs: list = field(default_factory=list)
    municipal: dict = field(default_factory=dict)
    macro: dict = field(default_factory=dict)
    used: set = field(default_factory=set)
    sgs_counts: dict = field(default_factory=dict)


def add_fact(row, target, key, value, literal, lot_id):
    current = target.get(key)
    if current is not None and current[:2] != (value, literal):
        raise InvalidLot(row, "valores conflitantes para a mesma chave na execução")
    target[key] = (value, literal, min(lot_id, current[2]) if current else lot_id)


def normalize(rows, dependency, catalog, batch):
    descendants = defaultdict(list)
    for row in rows:
        if row["lote_pai_id"] is not None:
            descendants[row["lote_pai_id"]].append(row)
    for row in rows:
        if row["lote_pai_id"] is not None:
            continue
        route = row["rota"]
        ibge_match = DATA_ROUTE.fullmatch(route)
        sgs_match = SGS_ROUTE.fullmatch(route)
        if ibge_match:
            aggregate, period, variable = ibge_match.groups()
            series = SERIES.get((aggregate, variable))
            if not series:
                raise InvalidLot(row, "série IBGE incompatível")
            for kind in ("metadados", "periodos"):
                evidence = dependency(row, f"{AGGREGATES}/{aggregate}/{kind}")
                validate(evidence, catalog_payload, series, period)
                batch.used.add(evidence["id"])
            if series == IPCA:
                raw = validate(row, ipca, period)
                month = date(int(period[:4]), int(period[4:]), 1)
                add_fact(row, batch.macro, ("IBGE", "7060/63", month),
                         ibge_value(raw, IPCA), raw, row["id"])
            else:
                codes = catalog(row)
                values = validate(row, municipal_tree, series, period, descendants, batch.used)
                for code, (raw, lot_id) in values.items():
                    if code not in codes:
                        raise InvalidLot(row, "município sem evidência no cadastro associado")
                    value = validate(row, lambda _: ibge_value(raw, series))
                    add_fact(row, batch.municipal, (series, code, int(period)), value, raw, lot_id)
            batch.used.add(row["id"])
        elif sgs_match:
            code = sgs_match[1]
            values = validate(row, sgs, code)
            batch.sgs_counts[row["id"]] = len(values)
            for day, raw in values.items():
                add_fact(row, batch.macro, ("BCB", code, day), Decimal(raw), raw, row["id"])
            batch.used.add(row["id"])
        elif route not in {STATES, MUNICIPALITIES} and not re.fullmatch(
            rf"{AGGREGATES}/[0-9]+/(metadados|periodos)", route
        ):
            raise InvalidLot(row, "rota Bronze incompatível")
    for parent_id, children in descendants.items():
        if parent_id not in batch.used or any(child["id"] not in batch.used for child in children):
            raise InvalidLot(children[0], "descendente sem partição ou checagem válida")
