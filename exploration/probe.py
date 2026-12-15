"""Sondagem somente leitura. A saída JSONL distingue HTTP, transporte e cobertura."""
from decimal import Decimal, InvalidOperation
import hashlib
import json
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

IBGE = "https://servicodados.ibge.gov.br/api"
SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs."


def is_numeric(value):
    try:
        return Decimal(value).is_finite()
    except (InvalidOperation, TypeError):
        return False


def describe(payload):
    if isinstance(payload, dict):
        return {key: payload[key] for key in ("id", "nome", "variaveis", "nivelTerritorial") if key in payload}
    result = {"linhas": len(payload)}
    if not payload:
        return result
    if "resultados" in payload[0]:
        result["series"] = []
        for variable in payload:
            observations = [
                item["serie"]
                for category in variable["resultados"]
                for item in category["series"]
            ]
            result["series"].append({
                "id": variable["id"],
                "unidade": variable["unidade"],
                "periodos": {
                    period: {
                        "presentes": sum(is_numeric(row.get(period)) for row in observations),
                        "retornados": sum(period in row for row in observations),
                    }
                    for period in sorted({period for row in observations for period in row})
                },
            })
    elif "data" in payload[0]:
        result["primeira"], result["ultima"] = payload[0], payload[-1]
    elif "id" in payload[0]:
        result["ids"] = [item["id"] for item in payload]
        result["referencias"] = [{key: item[key] for key in ("id", "nome")} for item in payload if item["id"] in (2504009, 2507507)]
    return result


def probe(label, url):
    record = {"sondagem": label, "url": url}
    try:
        with urlopen(url, timeout=8) as response:
            body = response.read()
            record.update(http=response.status, bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
            payload = json.loads(body)
            record["resultado"] = describe(payload)
    except HTTPError as error:
        record.update(http=error.code, erro=str(error))
    except (URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
        record["erro"] = str(error)
    print(json.dumps(record, ensure_ascii=False), flush=True)
    return payload if "resultado" in record else None


def main():
    probe("municípios PB", f"{IBGE}/v1/localidades/estados/25/municipios")
    for aggregate in (6579, 5938, 7060):
        for path in ("metadados", "periodos"):
            probe(f"{aggregate} {path}", f"{IBGE}/v3/agregados/{aggregate}/{path}")
    samples = (
        (6579, "2019,2021,2024,2025,2026", "9324", "N6%5BN3%5B25%5D%5D", ""),
        (5938, "2021,2022,2023", "37", "N6%5BN3%5B25%5D%5D", ""),
        (5938, "2021,2022,2023", "498,517", "N6%5BN3%5B25%5D%5D", ""),
        (7060, "-24", "63,2265", "N1%5B1%5D", "&classificacao=315%5B7169%5D"),
    )
    observations = {}
    for aggregate, periods, variables, territory, extra in samples:
        payload = probe(f"{aggregate}/{variables} amostra", f"{IBGE}/v3/agregados/{aggregate}/periodos/{periods}/variaveis/{variables}?localidades={territory}{extra}")
        for variable in payload or []:
            observations[variable["id"]] = {
                item["localidade"]["id"]: item["serie"]
                for group in variable["resultados"]
                for item in group["series"]
            }
    if all(series in observations for series in ("9324", "498", "517")):
        pop, total, industry = (observations[series] for series in ("9324", "498", "517"))
        complete = {
            code for code, values in pop.items()
            if all(is_numeric(values.get(year)) for year in ("2021", "2026"))
            and Decimal(values["2021"]) > 0
            and is_numeric(total.get(code, {}).get("2021"))
            and Decimal(total[code]["2021"]) > 0
            and is_numeric(industry.get(code, {}).get("2021"))
        }
        references = {"2504009", "2507507"}
        print(json.dumps({"sondagem": "intersecao PB 2026-2021", "perfis_completos": len(complete),
                          "referencias_completas": references <= complete,
                          "candidatos_pontuaveis": sum(Decimal(pop[code]["2026"]) >= 30000
                                                      for code in complete - references)}), flush=True)
    for first, last in (("01/10/2025", "31/10/2025"), ("01/10/2026", "30/11/2026")):
        for series in (432, 10813):
            probe(f"SGS {series} {first} a {last}", f"{SGS}{series}/dados?formato=json&dataInicial={first}&dataFinal={last}")


if __name__ == "__main__":
    main()
