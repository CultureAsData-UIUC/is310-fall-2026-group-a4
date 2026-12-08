"""Checks that automated identity checks catch wrong matches and stay labelled as automated."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from auto_check_identities import check_pair, nation_map, run
from project import inputs, keyed
from validate import identity_errors


class AutoCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.summary = run()

    def test_decoy_joao_pedro_is_caught_by_age(self):
        players, _, ratings = inputs()
        fpl, ea = keyed(players, "id"), keyed(ratings, "ID")
        checks = check_pair(fpl["129"], ea["70170"], nation_map([]), 2, ("n/a", ""))
        self.assertEqual(checks["age"][0], "fail")
        self.assertEqual(checks["unique"][0], "fail")

    def test_negative_control_catches_most_wrong_pairs_without_names(self):
        control = self.summary["negative_control"]
        self.assertEqual(control["caught_by_name"], control["wrong_pairs"])
        self.assertGreater(control["caught_without_names_by_age_nation_or_position"] / control["wrong_pairs"], 0.95)

    def test_aliases_are_never_auto_labelled(self):
        results = Counter(r["auto_result"] for r in self.rows if r["match_method"] == "explicit_alias_proposal")
        self.assertEqual(results, {"human_reviewed_alias": 13})

    def test_validator_requires_evidence_for_auto_label(self):
        link = {"fpl_id": "1", "match_method": "unique_normalized_full_name", "review_status": "name_match_auto_checked",
                "reviewer": "auto_check_identities.py", "review_evidence": ""}
        self.assertTrue(identity_errors([link]))
        self.assertEqual(identity_errors([dict(link, review_evidence="checks passed")]), [])


if __name__ == "__main__":
    unittest.main()
