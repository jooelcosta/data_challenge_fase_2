"""Oráculos sintéticos. Não importa código de produção."""
from decimal import Decimal
from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import unittest


class ExpectedResults(unittest.TestCase):
    def test_reference_configuration(self):
        path = Path(__file__).resolve().parents[1] / "config/unidades_simuladas.json"
        config = json.loads(path.read_text())
        self.assertTrue(config["definida_antes_do_ranking"])
        self.assertEqual(config["natureza"], "simulada")
        self.assertEqual(config["uf_ibge"], "25")
        self.assertEqual(
            {(item["codigo_ibge"], item["municipio"]) for item in config["unidades"]},
            {("2507507", "João Pessoa"), ("2504009", "Campina Grande")},
        )

    def test_units_and_denominators(self):
        self.assertEqual(Decimal("240000") * 1000 / 40000, 6000)
        self.assertEqual(F(100 * 20, 80), 25)
        self.assertEqual(F(100 * (40000 - 32000), 32000), 25)

    def test_normalization_similarity_score(self):
        raw = (30, 200, 45000, 10)
        minimum = (10, 100, 30000, 0)
        maximum = (50, 300, 60000, 40)
        notes = [F(100 * (value - low), high - low) for value, low, high in zip(raw, minimum, maximum)]
        self.assertEqual(notes, [50, 50, 50, 25])
        references = ((0, 50, 50, 25), (100, 100, 0, 0))
        distances = [sum(abs(a - b) for a, b in zip(notes, profile)) / 4 for profile in references]
        self.assertEqual(distances, [F(25, 2), F(175, 4)])
        self.assertEqual(sum(n * w for n, w in zip([*notes, 100 - min(distances)], (30, 20, 20, 15, 15))) / 100, F(415, 8))

    def test_sensitivity(self):
        weights = (30, 20, 20, 15, 15)
        scenarios = list(itertools.product((4, 6), repeat=5))
        self.assertEqual(len(scenarios), 32)
        for scenario in scenarios:
            revised = [w * multiplier for w, multiplier in zip(weights, scenario)]
            self.assertEqual(sum(F(weight, sum(revised)) for weight in revised), 1)
            candidates = {i: sum(F(i * weight, sum(revised)) for weight in revised) for i in range(1, 13)}
            self.assertEqual(sorted(candidates, key=candidates.get, reverse=True)[:10], list(range(12, 2, -1)))

    def test_macro(self):
        self.assertEqual(F(5 + 6, 2), F(11, 2))
        ipca = (1 + F(1, 100)) * (1 + F(2, 100))
        self.assertEqual(100 * (ipca - 1), F(151, 50))
        comparisons = (F(12) - F(13), F(11, 2) - F(6), F(151, 50) - F(3))
        self.assertEqual(sum(delta < 0 for delta in comparisons), 2)

    def test_retroactive_threshold(self):
        self.assertEqual(-(-11 // 3), 4)
        self.assertTrue(all(position <= 4 for position in (2, 4)))
        self.assertFalse(all(position <= 4 for position in (2, 5)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
