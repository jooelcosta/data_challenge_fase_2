"""Meses fechados e comparação econômica anual."""

from bisect import bisect_right
from collections import defaultdict
from datetime import timedelta
from fractions import Fraction
from math import prod

from src.ingestao.pipeline import month_end, shift_month

SERIES = {
    "selic": ("432", "% a.a."),
    "cambio": ("10813", "R$/US$"),
    "ipca": ("7060/63", "%"),
}


def covers(windows, start, end):
    cursor = start
    for window in windows:
        if window["janela_inicio"] > cursor:
            break
        if window["janela_fim"] >= cursor:
            cursor = window["janela_fim"] + timedelta(days=1)
            if cursor > end:
                return True
    return False


def monthly(facts, windows, open_month):
    by_month = defaultdict(list)
    selic = []
    starts = []
    for row in facts:
        day = row["referencia"]
        if day >= open_month:
            continue
        month = day.replace(day=1)
        starts.append(month)
        by_month[row["serie"], month].append(row)
        if row["serie"] == "432" and row["valor"] is not None:
            selic.append((day, row))
    selic.sort(key=lambda item: item[0])
    dates = [day for day, _ in selic]
    windows = sorted(windows, key=lambda row: row["janela_inicio"])
    starts.extend(row["janela_inicio"].replace(day=1) for row in windows)
    ends = [row["referencia"].replace(day=1) for row in facts if row["referencia"] < open_month]
    ends.extend(min(row["janela_fim"], open_month - timedelta(days=1)).replace(day=1)
                for row in windows if row["janela_inicio"] < open_month)
    month = min(starts, default=open_month)
    last = max(ends, default=shift_month(open_month, -1))
    rows = {}
    while month <= last:
        end = month_end(month)
        index = bisect_right(dates, end)
        meta = selic[index - 1][1] if index else {}
        rates = by_month["7060/63", month]
        rate = rates[0] if rates else {}
        quotes = sorted((row for row in by_month["10813", month] if row["valor"] is not None),
                        key=lambda row: row["referencia"])
        evidence = [row for row in windows
                    if row["janela_inicio"] <= end and row["janela_fim"] >= month]
        full = covers(evidence, month, end)
        exchange = (sum(Fraction(row["valor"]) for row in quotes) / len(quotes)
                    if full and quotes else None)
        ipca = rate.get("valor")
        ipca_window = [rows.get(shift_month(month, offset), {}).get("ipca")
                       for offset in range(-11, 0)] + [ipca]
        accumulated = None
        if all(value is not None for value in ipca_window):
            accumulated = 100 * (prod(1 + Fraction(value) / 100 for value in ipca_window) - 1)
        rows[month] = dict(
            mes=month, selic=meta.get("valor"), cambio=exchange, ipca=ipca, ipca_12m=accumulated,
            cotacoes=len(quotes), primeira_cotacao=quotes[0]["referencia"] if quotes else None,
            ultima_cotacao=quotes[-1]["referencia"] if quotes else None,
            selic_data=meta.get("referencia"), series=SERIES,
            selic_estado="observado" if meta else "sem_cobertura",
            ipca_estado=rate.get("status", "sem_cobertura"),
            cambio_estado=("observado" if exchange is not None else
                           "janela_integral_vazia" if full else
                           "janela_parcial" if evidence else "sem_cobertura"),
            sessoes_esperadas="nao_validadas",
            lotes=dict(selic=[meta["lote_id"]] if meta else [],
                       ipca=[rate["lote_id"]] if rate else [],
                       ipca_12m=sorted({
                           fact["lote_id"] for offset in range(-11, 1)
                           for fact in by_month["7060/63", shift_month(month, offset)]
                       }),
                       cambio=sorted({row["lote_id"] for row in quotes}),
                       janelas=sorted(row["lote_id"] for row in evidence)),
        )
        month = shift_month(month, 1)
    return rows


def signal(rows):
    keys = {"selic": "selic", "cambio": "cambio", "ipca": "ipca_12m"}
    latest = {}
    for series, key in keys.items():
        latest[series] = max((month for month, row in rows.items() if row[key] is not None),
                             default=None)

    for month in reversed(sorted(rows)):
        previous = shift_month(month, -12)
        if previous not in rows:
            continue
        comparison = {}
        for series, key in keys.items():
            current, old = rows[month][key], rows[previous][key]
            if current is None or old is None:
                break
            change = Fraction(current) - Fraction(old)
            trend = "favoravel" if change < 0 else "desfavoravel" if change > 0 else "neutra"
            comparison[series] = dict(atual=current, anterior=old, variacao=change, tendencia=trend,
                                      unidade="R$/US$" if series == "cambio" else "p.p.")
        if len(comparison) == len(keys):
            count = sum(item["tendencia"] == "favoravel" for item in comparison.values())
            label = ("esperar", "cautela", "favorável para expandir", "favorável para expandir")
            return dict(sinal=label[count], mes_atual=month, mes_anterior=previous,
                        comparacao=comparison, ultimos_meses=latest, favoraveis=count)
    gaps = {key: ("sem_referencia_valida" if month is None else "sem_par_anual_comum")
            for key, month in latest.items()}
    return dict(sinal="dados insuficientes", ultimos_meses=latest, comparacao={"lacunas": gaps},
                motivo="nenhum par anual fechado com Selic, câmbio integral e IPCA de 12 meses")
