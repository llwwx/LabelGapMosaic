"""Regressions for label budget."""

import json
import unittest
from pathlib import Path

from labelgapmosaic import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="label_budget"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class LabelBudgetTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("label_budget.report"))
        self.assertEqual(data, example())

    def test_budget_funds_the_least_expensive_group_first(self):
        plan = analyze(example(), ROOT)["details"]["label_plan"]
        self.assertEqual(plan["absent"], ["coast"])
        self.assertEqual(
            plan["proposals"],
            [
                {"group": "plain", "labels_needed": 1, "funded": True},
                {"group": "valley", "labels_needed": 2, "funded": False},
            ],
        )
        self.assertEqual(plan["unspent"], 0)

    def test_decimal_threshold_does_not_require_an_extra_label(self):
        records = [{"group": "g", "labeled": False} for _ in range(100)]
        data = {
            "records": records,
            "expected_groups": ["g"],
            "min_coverage": 0.14,
            "label_budget": 14,
        }
        got = analyze(data, ROOT)
        self.assertFalse(got["ok"])
        self.assertEqual(got["details"]["label_plan"]["proposals"][0]["labels_needed"], 14)
        self.assertEqual(got["summary"]["funded_groups"], 1)

    def test_order_independent_ties_and_unexpected_groups(self):
        records = [{"group": g, "labeled": False} for g in ["c", "b", "a"]]
        data = {"records": records, "expected_groups": ["a", "b"], "label_budget": 1}
        a = analyze(data, ROOT)
        self.assertEqual(a, analyze(dict(data, records=records[::-1]), ROOT))
        plan = a["details"]["label_plan"]
        self.assertEqual([v["group"] for v in plan["proposals"]], ["a", "b"])
        self.assertTrue(plan["proposals"][0]["funded"])

    def test_zero_budget_and_invalid_values(self):
        self.assertEqual(
            analyze(dict(example(), label_budget=0), ROOT)["summary"]["funded_groups"], 0
        )
        for bad in [-1, True, None, 1.5]:
            with self.assertRaises(ValueError):
                analyze(dict(example(), label_budget=bad), ROOT)
