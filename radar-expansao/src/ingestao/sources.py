"""Requisições e validação dos contratos oficiais, sem transformar o payload."""

import re
from dataclasses import dataclass
from datetime import date, datetime

IBGE = "https://servicodados.ibge.gov.br"
BCB = "https://api.bcb.gov.br"
STATES = "/api/v1/localidades/estados"
MUNICIPALITIES = f"{STATES}/25/municipios"
AGGREGATES = "/api/v3/agregados"
ABSENT = {"-", "...", "..", "X"}
DECIMAL = re.compile(r"-?[0-9]+(?:\.[0-9]+)?")
N6 = re.compile(r"25[0-9]{5}")


@dataclass(frozen=True)
class Series:
    aggregate: int
    variable: int
    name: str
    unit: str
    level: str = "N6"


POP = Series(6579, 9324, "População residente estimada", "Pessoas")
PIB = Series(5938, 37, "Produto Interno Bruto a preços correntes", "Mil Reais")
VAB = Series(5938, 498, "Valor adicionado bruto a preços correntes total", "Mil Reais")
IND = Series(5938, 517, "Valor adicionado bruto a preços correntes da indústria", "Mil Reais")
IPCA = Series(7060, 63, "IPCA - Variação mensal", "%", "N1")
MUNICIPAL = (POP, PIB, VAB, IND)


@dataclass(frozen=True)
class Request:
    source: str
    route: str
    params: dict

    @property
    def url(self):
        return {"IBGE": IBGE, "BCB": BCB}[self.source] + self.route


def ibge(route, **params):
    return Request("IBGE", route, params)


def series_request(series, period, codes=("1",)):
    params = {"localidades": f"{series.level}[{','.join(sorted(set(codes)))}]"}
    if series == IPCA:
        params["classificacao"] = "315[7169]"
    return ibge(
        f"{AGGREGATES}/{series.aggregate}/periodos/{period}/variaveis/{series.variable}",
        **params,
    )


def chunks(codes, size):
    ordered = sorted(set(codes))
    return [ordered[start:start + size] for start in range(0, len(ordered), size)]


def sgs_limit(start):
    year = min(start.year + 10, 9999)
    try:
        return start.replace(year=year)
    except ValueError:
        return date(year, 2, 28)


def sgs_request(code, start, end):
    require(code in {432, 10813} and start <= end <= sgs_limit(start), "janela SGS inválida")
    return Request("BCB", f"/dados/serie/bcdata.sgs.{code}/dados", {
        "formato": "json",
        "dataInicial": start.strftime("%d/%m/%Y"),
        "dataFinal": end.strftime("%d/%m/%Y"),
    })


def require(condition, message):
    if not condition:
        raise ValueError(message)


def states(payload):
    require(isinstance(payload, list), "cadastro de UFs inválido")
    pb = [item for item in payload if str(item["id"]) == "25"]
    require(len(pb) == 1 and pb[0]["sigla"] == "PB", "UF 25 ausente ou conflitante")
    region = pb[0]["regiao"]
    require(all(region[field] for field in ("id", "nome", "sigla")), "região ausente")
    return region


def municipalities(payload):
    require(isinstance(payload, list) and payload, "cadastro municipal inválido")
    codes = []
    for item in payload:
        code = str(item["id"])
        require(N6.fullmatch(code) and isinstance(item["nome"], str) and item["nome"],
                "município inválido no cadastro")
        codes.append(code)
    require(len(set(codes)) == len(codes), "código repetido no cadastro")
    return sorted(codes)


def metadata(payload, series):
    require(str(payload["id"]) == str(series[0].aggregate), "agregado divergente")
    require(isinstance(payload["nivelTerritorial"]["Administrativo"], list),
            "catálogo territorial inválido")
    for item in series:
        variables = [
            variable for variable in payload["variaveis"]
            if str(variable["id"]) == str(item.variable)
        ]
        require(len(variables) == 1 and variables[0]["unidade"].casefold() == item.unit.casefold()
                and variables[0]["nome"].casefold() == item.name.casefold(),
                "variável divergente no catálogo")
        require(item.level in payload["nivelTerritorial"]["Administrativo"],
                "nível territorial ausente")


def parse_periods(payload, monthly=False):
    require(isinstance(payload, list) and payload, "catálogo de períodos vazio ou inválido")
    periods = set()
    for item in payload:
        period = str(item["id"])
        require(re.fullmatch(r"[0-9]{6}" if monthly else r"[0-9]{4}", period),
                "período inválido no catálogo")
        if monthly:
            date(int(period[:4]), int(period[4:]), 1)
        else:
            date(int(period), 1, 1)
        periods.add(period)
    return sorted(periods)


def numeric(value, monthly):
    return isinstance(value, str) and DECIMAL.fullmatch(value) and (monthly or not value.startswith("-"))


def ibge_values(payload, series, period, codes):
    require(isinstance(payload, list) and len(payload) == 1, "lista de variáveis inválida")
    variable = payload[0]
    unit = variable["unidade"]
    require(str(variable["id"]) == str(series.variable)
            and variable["variavel"].casefold() == series.name.casefold(),
            "variável divergente")
    results = variable["resultados"]
    require(isinstance(results, list) and results, "resultados IBGE inválidos")
    expected = set(codes)
    values = {}
    for result in results:
        classes = result["classificacoes"]
        if series == IPCA:
            require(isinstance(classes, list) and len(classes) == 1
                    and str(classes[0]["id"]) == "315"
                    and set(classes[0]["categoria"]) == {"7169"},
                    "classificação IPCA divergente")
        else:
            require(classes == [], "classificação municipal inesperada")
        require(isinstance(result["series"], list), "séries territoriais inválidas")
        for item in result["series"]:
            local = item["localidade"]
            code = str(local["id"])
            require(code in expected and local["nivel"]["id"] == series.level,
                    "território inesperado")
            observations = item["serie"]
            require(isinstance(observations, dict) and set(observations) == {str(period)},
                    "período divergente")
            value = observations[str(period)]
            require(isinstance(value, str) and (value in ABSENT or numeric(value, series == IPCA)),
                    "valor IBGE inválido")
            require(code not in values or values[code] == value, "valores IBGE conflitantes")
            values[code] = value
    # O IBGE omite a unidade do VAB quando todas as observações retornadas
    # são marcadores de ausência setorial. Os metadados mantêm Mil Reais.
    unpublished_vab = (
        series in (VAB, IND) and unit == "" and values and set(values.values()) == {"..."}
    )
    require(unit.casefold() == series.unit.casefold() or unpublished_vab, "unidade divergente")
    if series == IPCA:
        require(set(values) == expected, "Brasil ausente no IPCA")
    return values


def sgs_values(payload, start, end):
    require(isinstance(payload, list), "série SGS inválida")
    values = {}
    for item in payload:
        raw_date = item["data"]
        require(isinstance(raw_date, str) and re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", raw_date),
                "formato de data SGS inválido")
        day = datetime.strptime(raw_date, "%d/%m/%Y").date()
        value = item["valor"]
        require(start <= day <= end and numeric(value, False), "observação SGS inválida")
        require(day not in values or values[day] == value, "valores SGS conflitantes")
        values[day] = value
    return values
