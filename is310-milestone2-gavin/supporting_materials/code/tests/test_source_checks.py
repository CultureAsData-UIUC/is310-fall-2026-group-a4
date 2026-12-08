"""Checks the source-check policy: AI evidence for all 10, plus a minimum of human spot checks."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate import SOURCE_SPOT_CHECK_MIN, source_check_errors


def row(i, status):
    return {"fpl_id": str(i), "review_status": status, "reviewer": "x", "checked_at": "2026-12-07",
            "finding": "match", "evidence_url": "https://example.org"}


class SourceCheckPolicyTests(unittest.TestCase):
    def test_ai_only_is_not_enough(self):
        errors = source_check_errors([row(i, "ai_checked") for i in range(10)])
        self.assertTrue(any("spot-checked by a person" in e for e in errors))

    def test_minimum_human_spot_checks_pass(self):
        rows = [row(i, "reviewed" if i < SOURCE_SPOT_CHECK_MIN else "ai_checked") for i in range(10)]
        self.assertEqual(source_check_errors(rows), [])

    def test_missing_evidence_fails(self):
        rows = [row(i, "reviewed") for i in range(10)]
        rows[0]["evidence_url"] = ""
        self.assertTrue(source_check_errors(rows))


if __name__ == "__main__":
    unittest.main()
