"""Pontuação exata e cenários de validação do PRD."""

from fractions import Fraction
from itertools import product

from src.ingestao.store import Pending

CRITERIA = ("participacao", "vab_industria_brl", "populacao", "crescimento", "semelhanca")
WEIGHTS = (30, 20, 20, 15, 15)


def weight_map(weights):
    return dict(zip(CRITERIA, (Fraction(w) / sum(weights) for w in weights)))


def fit(candidates, references):
    limits = tuple((Fraction(min(column)), Fraction(max(column)))
                   for column in zip(*candidates.values()))

    def scale(profile):
        return tuple(50 if hi == lo else max(0, min(100, 100 * (Fraction(x) - lo) / (hi - lo)))
                     for x, (lo, hi) in zip(profile, limits))

    scaled = {code: scale(profile) for code, profile in references.items()}
    notes = {}
    for code, profile in candidates.items():
        points = scale(profile)
        distance = min(Fraction(sum(abs(a - b) for a, b in zip(points, other)), 4)
                       for unit, other in scaled.items() if unit != code)
        notes[code] = (*points, 100 - distance)
    return notes, dict(extremos=dict(zip(CRITERIA, limits)), referencias=scaled)


def order(notes, weights):
    scores = {code: sum(Fraction(value) * weights[key] for key, value in zip(CRITERIA, points))
              for code, points in notes.items()}
    return sorted(notes, key=lambda code: (-scores[code], -notes[code][0], code)), scores


def sensitivity(notes, base):
    scenarios = []
    top = set(base[:10])
    for factors in product((8, 12), repeat=5):
        weights = weight_map(tuple(w * f for w, f in zip(WEIGHTS, factors)))
        ranked, _ = order(notes, weights)
        overlap = len(top.intersection(ranked[:10]))
        scenarios.append(dict(cenario="sens_" + "_".join(map(str, factors)), pesos=weights,
                              intersecao=overlap, resultado="sucesso" if overlap >= 7 else "falha",
                              top10=ranked[:10], fatores=factors))
    worst = min(row["intersecao"] for row in scenarios)
    for row in scenarios:
        row["pior"] = row["intersecao"] == worst
    return scenarios


def retroactive(candidates, references, weights):
    impediments = {code: "abaixo_do_piso" for code, values in references.items() if values[2] < 30000}
    if impediments:
        return dict(resultado="inconclusivo", motivo="unidade abaixo do piso", impedimentos=impediments,
                    universo=len(candidates) + len(references) - len(impediments))
    notes, audit = fit(candidates | references, references)
    ranked, _ = order(notes, weights)
    positions = {code: ranked.index(code) + 1 for code in references}
    limit = (len(ranked) + 2) // 3
    return dict(resultado="sucesso" if max(positions.values()) <= limit else "falha",
                posicoes=positions, universo=len(ranked), limite=limit, calibracao=audit, ordem=ranked)


def evaluate(profiles, units):
    entries, candidates, references = {}, {}, {}
    for code, measures in profiles.items():
        values = tuple(measures[key]["valor"] for key in CRITERIA[:4])
        missing = {key: measures[key]["estado"] for key in CRITERIA[:4]
                   if measures[key]["valor"] is None}
        reason = None
        if code in units:
            reason = "unidade_atual"
            if not missing:
                references[code] = values
        elif values[2] is not None and values[2] < 30000:
            reason = "abaixo_do_piso"
        elif missing:
            reason = "perfil_incompleto"
        else:
            candidates[code] = values
        entries[code] = dict(codigo_ibge=code, elegibilidade="excluido" if reason else "classificado",
                             motivo=reason, medidas=measures, impedimentos=missing)
    incomplete = sorted(set(units) - references.keys())
    if incomplete:
        raise Pending("Perfil de referência incompleto; retroativo inconclusivo: " + ", ".join(incomplete))
    if len(candidates) < 10:
        raise Pending(f"Cobertura municipal impeditiva: {len(candidates)} candidatos pontuáveis.")
    weights = weight_map(WEIGHTS)
    notes, audit = fit(candidates, references)
    ranked, scores = order(notes, weights)
    for position, code in enumerate(ranked, 1):
        points = dict(zip(CRITERIA, notes[code]))
        contributions = {key: value * weights[key] for key, value in points.items()}
        entries[code].update(posicao=position, notas=points, score=scores[code],
                             pesos=weights, contribuicoes=contributions)
    scenarios = sensitivity(notes, ranked)
    scenarios.append(dict(cenario="retroativo", pesos=weights,
                          **retroactive(candidates, references, weights)))
    return list(entries.values()), scenarios, audit
