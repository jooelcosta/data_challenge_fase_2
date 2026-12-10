"""Descoberta e seleção de referências, sem calcular indicadores derivados."""

from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta

from .sources import (
    AGGREGATES, IND, IPCA, MUNICIPAL, MUNICIPALITIES, PIB, POP, STATES, VAB,
    chunks, ibge, ibge_values, metadata, municipalities, numeric, parse_periods,
    series_request, sgs_limit, sgs_request, sgs_values, states,
)
from .store import Pending

# Primeira referência publicada nos metadados da série SGS 432.
SELIC_FLOOR = date(1999, 3, 5)


def shift_month(month, offset):
    year, index = divmod(month.year * 12 + month.month - 1 + offset, 12)
    return date(year, index + 1, 1)


def month_key(month):
    return month.strftime("%Y%m")


def parse_month(value):
    return date(int(value[:4]), int(value[4:]), 1)


def month_end(month):
    return month.replace(day=monthrange(month.year, month.month)[1])


def no_sgs_values(code, payload):
    if code != 404 or not isinstance(payload, dict) or not isinstance(payload.get("erro"), dict):
        return False
    error = payload["erro"]
    return (error.get("statusCode") == 404 and error.get("detail")
            == "br.gov.bcb.pec.sgs.comum.excecoes.SGSNegocioException: Value(s) not found")


class Pipeline:
    def __init__(self, collector, config):
        self.collector = collector
        self.store = collector.store
        self.config = config
        self.catalog = {}
        self.codes = []
        self.observations = {}
        self.errors = []
        self.reused = {}

    def attempt(self, operation, label):
        try:
            return operation()
        except Pending as exc:
            self.errors.append(f"{label}: {exc}")
            return None

    def catalog_for(self, series):
        sample = series[0]
        root = f"{AGGREGATES}/{sample.aggregate}"
        self.collector.load(ibge(f"{root}/metadados"), lambda data: metadata_result(data, series))
        periods = self.collector.load(
            ibge(f"{root}/periodos"), lambda data: parse_periods(data, sample == IPCA),
        )
        self.catalog[sample.aggregate] = periods
        return periods

    def municipality_catalog(self):
        region = self.collector.load(ibge(STATES), states)
        self.codes = self.collector.load(ibge(MUNICIPALITIES), municipalities)
        self.store.report(regiao=region, municipios=len(self.codes))

    def historical(self, series, year):
        roots = self.store.historical(series_request(series, year).route)
        by_run = defaultdict(list)
        for row in roots:
            by_run[row["execucao_id"]].append(row)
        for rows in by_run.values():
            coverage = {
                code for row in rows
                for code in row["parametros"]["localidades"][3:-1].split(",")
            }
            if coverage == set(self.codes):
                result = {}
                for row in rows:
                    result.update(self.collector.replay_municipal(row, series, year))
                self.reused[f"{series.aggregate}/{series.variable}/{year}"] = [
                    row["id"] for row in rows
                ]
                return result
        return None

    def municipal(self, series, year):
        key = (series, year)
        if key in self.observations:
            return self.observations[key]
        periods = self.catalog[series.aggregate]
        if self.config["modo"] == "incremental" and year not in periods[-2:]:
            values = self.historical(series, year)
            if values is not None:
                self.observations[key] = values
                return values

        values = {}
        pending = False
        for group in chunks(self.codes, self.config["lote"]):
            try:
                values.update(self.collector.municipal(series, year, group))
            except Pending as exc:
                pending = True
                self.errors.append(f"IBGE {series.aggregate}/{series.variable} {year}: {exc}")
        self.observations[key] = None if pending else values
        return self.observations[key]

    def municipal_references(self):
        self.municipality_catalog()
        if self.config["modo"] == "revisao":
            selection = self.config["serie"]
            selected = tuple(series for series in MUNICIPAL
                             if selection in {"municipal", str(series.variable)})
            for aggregate in dict.fromkeys(series.aggregate for series in selected):
                group = tuple(series for series in selected if series.aggregate == aggregate)
                years = self.in_range(self.catalog_for(group), "ano")
                if not years:
                    self.errors.append(f"IBGE {aggregate}: nenhum ano publicado no intervalo")
                for series in group:
                    for year in years:
                        self.municipal(series, year)
            return

        population = self.catalog_for((POP,))
        economy = self.catalog_for((PIB, VAB, IND))

        for series in MUNICIPAL:
            periods = self.catalog[series.aggregate]
            years = self.in_range(periods, "ano") if self.config["modo"] == "inicial" else periods
            for year in years:
                self.municipal(series, year)

        recent_pop = population[-1]
        base = str(int(recent_pop) - 5)
        self.store.report(
            populacao=recent_pop, populacao_base=base if base in population else None,
            populacao_base_ausente=None if base in population else base, pib=economy[-1],
        )
        self.municipal(POP, recent_pop)
        self.municipal(PIB, economy[-1])
        if base in population:
            self.municipal(POP, base)
        self.industry_reference(economy)
        self.common_years(population, economy)

    def industry_reference(self, economy):
        for year in reversed(economy):
            total = self.municipal(VAB, year)
            industry = self.municipal(IND, year)
            if total is None or industry is None:
                return
            if any(numeric(total.get(code), False) and numeric(industry.get(code), False)
                   for code in self.codes):
                self.store.report(abertura_industrial=year)
                return
        self.store.report(abertura_industrial=None)

    def common_years(self, population, economy):
        unresolved = set(self.codes)
        common = {}
        for year in sorted(set(population) & set(economy), reverse=True):
            pop = self.municipal(POP, year)
            pib = self.municipal(PIB, year)
            if pop is None or pib is None:
                return
            both = {code for code in unresolved
                    if numeric(pop.get(code), False) and pop[code].strip("0.") and
                    numeric(pib.get(code), False)}
            common.update(dict.fromkeys(both, year))
            unresolved -= both
            if not unresolved:
                break
        self.store.report(ano_comum_pib_populacao=common)

    def in_range(self, periods, unit):
        start = self.config[f"{unit}_inicio"]
        end = self.config[f"{unit}_fim"]
        return [period for period in periods if start <= period <= end]

    def ipca(self, period):
        values = self.collector.load(
            series_request(IPCA, period),
            lambda payload: ibge_values(payload, IPCA, period, ("1",)),
        )
        return values["1"]

    def sgs(self, code, start, end):
        def note(values):
            return None if values else "ausência confirmada na janela SGS"

        return self.collector.load(
            sgs_request(code, start, end), lambda data: sgs_values(data, start, end),
            empty_response=no_sgs_values, note=note,
        )

    def selic(self, month):
        end = month_end(month)
        values = self.sgs(432, month, end)
        if values:
            return max(values)
        end = month - timedelta(days=1)
        while end >= SELIC_FLOOR:
            start = max(SELIC_FLOOR, shift_month(end.replace(day=1), -119))
            values = self.sgs(432, start, end)
            if values:
                return max(values)
            end = start - timedelta(days=1)
        return None

    def national_references(self):
        periods = set(self.catalog_for((IPCA,)))
        closing = date.fromisoformat(self.config["hoje"]).replace(day=1)
        month = shift_month(closing, -1)
        first = shift_month(parse_month(min(periods)), 23)
        gaps = []
        while month >= first:
            key = month_key(month)
            window = [month_key(shift_month(month, offset)) for offset in range(-23, 1)]
            unpublished = sorted(set(window) - periods)
            if unpublished:
                gaps.append({"mes": key, "ipca_nao_publicado": unpublished})
            else:
                report = self.national_window(month, window)
                if all(report["selic"].values()) and all(report["cambio"].values()) and not report["ipca_ausente"]:
                    self.store.report(mes_nacional=key, lacunas_nacionais=gaps, cobertura_nacional=report)
                    return
                gaps.append({"mes": key, **report})
            self.store.report(lacunas_nacionais=gaps)
            month = shift_month(month, -1)
        self.store.report(mes_nacional=None, lacunas_nacionais=gaps)

    def national_window(self, month, window):
        report = {"ipca_ausente": [], "selic": {}, "cambio": {}}
        for period in window:
            if not numeric(self.ipca(period), True):
                report["ipca_ausente"].append(period)
        for reference in (shift_month(month, -12), month):
            key = month_key(reference)
            exchange = self.sgs(10813, reference, month_end(reference))
            report["cambio"][key] = (
                {"quantidade": len(exchange), "primeira": min(exchange).isoformat(),
                 "ultima": max(exchange).isoformat()} if exchange else None
            )
            selic = self.selic(reference)
            report["selic"][key] = selic.isoformat() if selic else None
        return report

    def national_revision(self):
        series = self.config["serie"]
        if series == "ipca":
            periods = self.in_range(self.catalog_for((IPCA,)), "mes")
            if not periods:
                raise Pending("nenhum mês de IPCA publicado no intervalo")
            for period in periods:
                self.attempt(lambda: self.ipca(period), f"IPCA {period}")
            return
        start = date.fromisoformat(self.config["data_inicio"])
        end = date.fromisoformat(self.config["data_fim"])
        while start <= end:
            last = min(end, sgs_limit(start))
            self.attempt(lambda: self.sgs(int(series), start, last), f"SGS {series} {start}")
            if last == end:
                break
            start = last + timedelta(days=1)

    def run(self):
        if self.config["modo"] != "revisao":
            self.attempt(self.municipal_references, "descoberta municipal")
            self.attempt(self.national_references, "descoberta nacional")
        elif self.config["serie"] in {"ipca", "432", "10813"}:
            self.attempt(self.national_revision, "revisão nacional")
        else:
            self.attempt(self.municipal_references, "revisão municipal")
        self.store.report(pendencias=list(dict.fromkeys(self.errors)),
                          lotes_municipais_reutilizados=self.reused)
        if self.errors:
            raise Pending(f"{len(self.errors)} pendência(s). Consulte bronze.execucao e bronze.lote.")


def metadata_result(payload, series):
    metadata(payload, series)
    return payload
