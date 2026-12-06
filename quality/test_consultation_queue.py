"""Exercise the portable first-page queue comparison on independent synthetic feeds."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from quality.consultation_queue import example, review, EvidenceError


class ConsultationQueueTests(unittest.TestCase):
    def setUp(self):
        self.data = example()
        self.view = self.data["view"]
        self.entries = self.data["census"]["entries"]

    def test_example_catches_a_late_priority_after_202_older_patients(self):
        older = [dict(self.entries[0], id=f"low-{i}", arrival_sequence=i) for i in range(202)]
        self.entries[:] = older + [dict(self.entries[1], arrival_sequence=204), self.entries[2]]
        self.view.update(limit=100, entry_ids=[r["id"] for r in older[:100]])
        self.assertEqual(review(self.data)["verdict"], "fail")
        self.view["entry_ids"] = ["later-priority"] + self.view["entry_ids"][:99]
        self.assertEqual(review(self.data)["verdict"], "pass")

    def test_eligible_patient_after_older_hidden_entries(self):
        self.entries[0]["in_scope"] = False
        self.view.update(entry_ids=[], truncated=False, hidden=1)
        self.assertEqual(len(review(self.data)["findings"]), 3)
        self.view.update(entry_ids=["later-priority"], hidden=2)
        self.assertEqual(review(self.data)["verdict"], "pass")

    def test_scope_closed_foreign_room_and_facility_are_independent(self):
        self.view.update(entry_ids=["later-priority"])
        self.entries.extend([dict(self.entries[0], id="ended", live=False),
                             dict(self.entries[0], id="other-point", point="room-2"),
                             dict(self.entries[0], id="other-facility", facility="B")])
        self.assertEqual(review(self.data)["verdict"], "pass")
        for item in ("restricted", "ended", "other-point", "other-facility", "unknown"):
            self.view.update(entry_ids=[item])
            self.assertIn("displayed entry outside the eligible queue", review(self.data)["findings"])

    def test_stable_arrival_and_exact_ties(self):
        self.entries[1]["priority_group"] = self.entries[0]["priority_group"]
        self.view.update(entry_ids=["later-priority"])
        self.assertEqual(review(self.data)["verdict"], "fail")
        self.entries[1]["arrival_sequence"] = self.entries[0]["arrival_sequence"]
        self.assertEqual(review(self.data)["verdict"], "pass")
        self.view.update(limit=2, entry_ids=["early", "early"], truncated=False)
        self.assertIn("duplicate displayed entry", review(self.data)["findings"])

    def test_optional_indicators_and_truthful_empty_page(self):
        del self.view["truncated"], self.view["hidden"]
        self.entries.clear()
        self.view["entry_ids"] = []
        report = review(self.data)
        self.assertEqual(report["verdict"], "pass")
        self.assertFalse(report["checked_hidden"] or report["checked_truncation"])

    def test_invalid_and_mismatched_evidence_is_inconclusive(self):
        for field, value in (("snapshot", "later"), ("reader", "another"), ("facility", "B"),
                             ("complete", False), ("first_page", False), ("limit", True),
                             ("hidden", -1), ("truncated", None), ("evidence", self.data["census"]["evidence"])):
            with self.subTest(field=field), self.assertRaises(EvidenceError):
                review({**self.data, "view": {**self.view, field: value}})
        for field in ("disclosure_allowed", "arrival_sequence", "priority_group"):
            with self.subTest(field=field), self.assertRaises(EvidenceError):
                review({**self.data, "census": {**self.data["census"], "entries": [{**self.entries[0], field: None}]}})

    def test_installed_program_accepts_example_via_standard_input(self):
        script = Path(__file__).resolve().parents[1] / "skills/clinical-workflow-testing/scripts/check_consultation_queue.py"
        sample = subprocess.check_output([sys.executable, str(script), "--example"])
        for raw, code, verdict in ((sample, 1, "fail"), (b"{}", 2, "inconclusive")):
            completed = subprocess.run([sys.executable, str(script), "--input", "-"], input=raw, capture_output=True)
            self.assertEqual((completed.returncode, json.loads(completed.stdout)["verdict"]), (code, verdict))
