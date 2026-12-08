"""Checks the match/above/below rule and the review requirement for overrides."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project import CATEGORY_CUTOFF, PAIRING, base_rows, percentiles
from validate import interpretation_errors


class CategoryRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r["player_name"]: r for r in base_rows()}

    def test_percentiles_run_from_0_to_100_with_ties(self):
        self.assertEqual(percentiles([1, 2, 3]), [0, 50, 100])
        self.assertEqual(percentiles([5, 5, 9]), [25, 25, 100])

    def test_every_position_uses_its_one_pairing(self):
        for r in self.rows.values():
            self.assertEqual((r["chosen_dimension"], r["primary_metric"]), PAIRING[r["fpl_role"]])

    def test_suggestion_follows_the_cutoff(self):
        for r in self.rows.values():
            gap = r["percentile_gap"]
            expected = "above" if gap >= CATEGORY_CUTOFF else "below" if gap <= -CATEGORY_CUTOFF else "match"
            self.assertEqual(r["suggested_category"], expected)
        self.assertEqual(self.rows["Rodrigo Muniz"]["suggested_category"], "above")
        self.assertEqual(self.rows["Ezri Konsa"]["suggested_category"], "below")

    def test_override_needs_a_reason(self):
        row = dict(self.rows["Erling Haaland"], alignment_judgment="above", review_note="", reviewed_by="Gavin Wang",
                   review_status="reviewed", evidence_note="e", limitation_note="l")
        self.assertTrue(any("without a reason" in e for e in interpretation_errors(row)))
        row["review_note"] = "Goals close to xG; I read this differently because..."
        self.assertEqual(interpretation_errors(row), [])


if __name__ == "__main__":
    unittest.main()
