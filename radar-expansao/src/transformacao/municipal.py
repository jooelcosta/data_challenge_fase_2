"""Indicadores municipais e insumos comparáveis para o ranking."""

from collections import Counter, defaultdict
from fractions import Fraction

MEASURES = {
    (6579, 9324): ("populacao", "pessoas"),
    (5938, 37): ("pib_brl", "R$"),
    (5938, 498): ("vab_total_brl", "R$"),
    (5938, 517): ("vab_industria_brl", "R$"),
}


def measure(value, year, unit, lots=(), status=None):
    return dict(valor=value, ano=year, unidade=unit, lotes=list(lots),
                estado=status or ("observado" if value is not None else "sem_cobertura"))


def ratio(numerator, denominator, unit, scale=1, lower=None, upper=None):
    top, bottom = numerator["valor"], denominator["valor"]
    status = value = None
    if top is None or bottom is None:
        states = {numerator["estado"], denominator["estado"]}
        status = "sem_cobertura" if "sem_cobertura" in states else "ausente_origem"
    elif bottom <= 0:
        status = "denominador_nao_positivo"
    else:
        value = scale * Fraction(top) / Fraction(bottom)
        if (lower is not None and value < lower) or (upper is not None and value > upper):
            status, value = "fora_da_faixa", None
    return measure(value, numerator["ano"], unit, numerator["lotes"] + denominator["lotes"],
                   status) | {"ano_base": denominator["ano"]}


def indicators(places, facts, population_years):
    data = defaultdict(dict)
    for fact in facts:
        name, unit = MEASURES[fact["agregado_id"], fact["variavel_id"]]
        data[fact["codigo_ibge"], fact["ano"]][name] = measure(
            fact["valor"], fact["ano"], unit, [fact["lote_id"]], fact["status"])
    geography = {p["codigo_ibge"]: dict(codigo_ibge=p["codigo_ibge"], municipio=p["nome"],
                                       uf="PB", regiao=p["codigo_regiao"]) for p in places}
    by_place = defaultdict(dict)
    industrial_years = set()
    coverage = defaultdict(Counter)
    annual = []
    for (code, year), observed in sorted(data.items()):
        row = {name: observed.get(name, measure(None, year, unit))
               for name, unit in MEASURES.values()}
        row["pib_per_capita_brl"] = ratio(row["pib_brl"], row["populacao"], "R$/pessoa")
        row["participacao"] = ratio(row["vab_industria_brl"], row["vab_total_brl"], "%", 100, 0, 100)
        if all(row[name]["valor"] is not None for name in ("vab_industria_brl", "vab_total_brl")):
            industrial_years.add(year)
        for name, detail in row.items():
            coverage[f"{year}/{name}"][detail["estado"]] += 1
        by_place[code][year] = row
        annual.append(geography[code] | {"ano": year, "medidas": row} |
                      {name: detail["valor"] for name, detail in row.items()})

    current, profiles = [], {}
    pop_year = max(population_years, default=None)
    industry_year = max(industrial_years, default=None)
    base_year = pop_year - 5 if pop_year is not None else None
    for p in places:
        if not p["ativo"]:
            continue
        code = p["codigo_ibge"]
        history = by_place[code]

        def get(year, name, unit):
            return history.get(year, {}).get(name, measure(None, year, unit))

        def latest(name, unit):
            rows = [row[name] for row in reversed(list(history.values()))]
            return next((row for row in rows if row["valor"] is not None),
                        next((row for row in rows if row["estado"] != "sem_cobertura"),
                             measure(None, None, unit)))

        pop = get(pop_year, "populacao", "pessoas")
        base = get(base_year, "populacao", "pessoas")
        growth = ratio(pop, base, "%", 100)
        if growth["valor"] is not None:
            growth["valor"] -= 100
        headline = dict(populacao=pop, pib_brl=latest("pib_brl", "R$"),
                        pib_per_capita_brl=latest("pib_per_capita_brl", "R$/pessoa"),
                        crescimento=growth)
        current.append(geography[code] | {"medidas": headline} |
                       {name: detail["valor"] for name, detail in headline.items()})
        profiles[code] = dict(participacao=get(industry_year, "participacao", "%"),
                              vab_industria_brl=get(industry_year, "vab_industria_brl", "R$"),
                              vab_total_brl=get(industry_year, "vab_total_brl", "R$"),
                              populacao=pop, crescimento=growth)
    return annual, current, profiles, dict(populacao=pop_year, base=base_year,
                                           industria=industry_year, cobertura=coverage)
