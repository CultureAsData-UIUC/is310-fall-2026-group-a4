"""Checks that the identity review tool only records human decisions."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review_identities import planned_changes, prepare
from validate import identity_errors


ALIAS, NAME = "explicit_alias_proposal", "unique_normalized_full_name"


def link(fpl_id, method, status, reviewer="", evidence=""):
    return {"fpl_id": fpl_id, "ea_id": "9", "match_method": method, "review_status": status,
            "reviewer": reviewer, "review_evidence": evidence}


def entry(fpl_id, decision, ea_id="9", at="2026-12-07T18:00:00-06:00"):
    return {"fpl_id": fpl_id, "ea_id": ea_id, "decision": decision, "reviewer": "Tester",
            "evidence_urls": "https://example.org", "reviewer_note": "note", "reviewed_at": at}


class IdentityReviewTests(unittest.TestCase):
    def test_risk_groups_cover_all_60_rows(self):
        groups = Counter(item["group"] for item in prepare())
        self.assertEqual(groups, {"alias": 13, "club_change": 10, "accent": 6, "simple": 31})

    def test_without_a_log_aliases_stay_pending_and_name_matches_are_labelled(self):
        crosswalk = [link("1", ALIAS, "needs_review"), link("2", NAME, "needs_review")]
        changes = planned_changes(crosswalk, [])
        self.assertNotIn("1", changes)
        self.assertEqual(changes["2"], {"review_status": "name_match_unreviewed"})

    def test_final_policy_requires_reviewed_aliases_only(self):
        good = [link("1", ALIAS, "reviewed", "Gavin", "url | note"), link("2", NAME, "name_match_unreviewed")]
        self.assertEqual(identity_errors(good), [])
        self.assertTrue(identity_errors([link("1", ALIAS, "needs_review")]))
        self.assertTrue(identity_errors([link("1", ALIAS, "name_match_unreviewed")]))
        self.assertTrue(identity_errors([link("1", ALIAS, "reviewed")]))          # no reviewer or evidence
        self.assertTrue(identity_errors([link("2", NAME, "needs_review")]))       # must be labelled explicitly
        self.assertTrue(identity_errors([link("2", NAME, "unresolved")]))

    def test_latest_decision_wins_and_maps_to_status(self):
        crosswalk = [{"fpl_id": "1", "ea_id": "9"}, {"fpl_id": "2", "ea_id": "9"}, {"fpl_id": "3", "ea_id": "9"}]
        log = [entry("1", "unsure"), entry("1", "confirmed"), entry("2", "unsure"), entry("3", "rejected")]
        changes = planned_changes(crosswalk, log)
        self.assertEqual(changes["1"]["review_status"], "reviewed")
        self.assertEqual(changes["2"]["review_status"], "unresolved")
        self.assertEqual(changes["3"]["review_status"], "rejected")

    def test_review_of_a_different_ea_record_is_refused(self):
        with self.assertRaises(ValueError):
            planned_changes([{"fpl_id": "1", "ea_id": "9"}], [entry("1", "confirmed", ea_id="8")])


if __name__ == "__main__":
    unittest.main()
