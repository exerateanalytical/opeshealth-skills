"""Exercise the installed checker through its documented command-line interface."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "clinical-workflow-testing"
CHECKER = SKILL / "scripts" / "check_expected_results.py"
FIXTURE = SKILL / "references" / "expected-results-example.json"


class ExpectedResultsCliTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.item = self.snapshot["expected"][1]
        self.identity = {field: self.item[field] for field in ("facility", "patient", "item")}
        self.task = {
            **self.identity, "at": "2026-01-02T08:00:00Z", "evidence": "receiving-worklist/2",
            "owner": "ward-A", "queue_receipt": "ward-A/ack-2",
            "next_review": "2026-01-03T11:00:00Z",
        }

    def invoke(self, *, use_file=False, transfer=False):
        flags = ["--require-assignment"] if transfer else []
        result = subprocess.run(
            [sys.executable, str(CHECKER), *flags, str(FIXTURE) if use_file else "-"],
            input=None if use_file else json.dumps(self.snapshot),
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)

    def assert_verdict(self, code, verdict, **kwargs):
        actual, report = self.invoke(**kwargs)
        self.assertEqual((actual, report["verdict"]), (code, verdict), report)
        return report

    def test_bundled_failure_orders_each_sibling_independently(self):
        report = self.assert_verdict(1, "fail", use_file=True)
        self.assertEqual(report["overdue_without_current_followup"], 1)
        self.assertEqual(report["items"][1]["status"], "overdue-unowned-or-stale")

    def test_current_task_passes_after_receiving_owner_accepts(self):
        self.item.update(responsible_owner="ward-B", responsible_since="2026-01-02T12:00:00Z")
        self.task.update(owner="ward-B", at="2026-01-02T14:00:00+01:00", queue_receipt="B/receipt")
        self.snapshot["worklist"] = [self.task]
        self.assert_verdict(0, "pass", transfer=True)

    def test_handoff_check_requires_independent_assignment_evidence(self):
        self.snapshot["worklist"] = [self.task]
        self.assert_verdict(0, "pass")
        self.assert_verdict(2, "inconclusive", transfer=True)

    def test_originating_owner_cannot_settle_a_transferred_obligation(self):
        self.item.update(responsible_owner="ward-B", responsible_since="2026-01-02T12:00:00Z")
        self.snapshot["worklist"] = [self.task]
        self.assert_verdict(1, "fail")

    def test_prior_assignment_to_same_receiver_cannot_settle_reaccepted_work(self):
        self.item.update(responsible_owner="ward-A", responsible_since="2026-01-02T12:00:00Z")
        self.snapshot["worklist"] = [self.task]
        self.assert_verdict(1, "fail")

    def test_overdue_review_deadline_and_missing_ack_are_failures(self):
        for field, value in (("next_review", self.snapshot["as_of"]),
                             ("next_review", None), ("queue_receipt", None), ("owner", None)):
            with self.subTest(field=field):
                self.snapshot["worklist"] = [{**self.task, field: value}]
                self.assert_verdict(1, "fail")

    def test_preliminary_report_does_not_discharge_final_result_obligation(self):
        self.snapshot["reports"].append({**self.identity, "at": self.task["at"],
                                        "evidence": "lab/prelim-2", "status": "preliminary"})
        self.assert_verdict(1, "fail")

    def test_no_active_overdue_case_is_inconclusive(self):
        self.snapshot["cancellations"] = [{**self.identity, "at": self.task["at"],
                                          "evidence": "lab/cancel-2", "reason": "superseded",
                                          "authorized_by": "clinician-2"}]
        self.assert_verdict(2, "inconclusive")
        self.snapshot["cancellations"].clear()
        self.item["due"] = "2026-01-04T09:00:00Z"
        self.assert_verdict(2, "inconclusive")

    def test_conflicting_final_and_cancellation_cannot_hide_in_a_passing_cohort(self):
        final = self.snapshot["reports"][0]
        self.snapshot["cancellations"] = [{**final, "authorized_by": "clinician-1",
                                          "reason": "withdrawn", "evidence": "cancel/1"}]
        self.snapshot["worklist"] = [self.task]
        self.assert_verdict(2, "inconclusive")

    def test_conflicting_current_tasks_have_no_unique_accountable_owner(self):
        self.snapshot["worklist"] = [self.task, {**self.task, "owner": "ward-Y",
                                                 "queue_receipt": "ward-Y/2", "evidence": "work/Y"}]
        self.assert_verdict(2, "inconclusive")

    def test_missing_fields_partial_feeds_and_invalid_evidence_are_inconclusive(self):
        rows = [
            {k: v for k, v in self.task.items() if k != "queue_receipt"},
            {**self.task, "at": "2026-01-04T20:00:00Z"},
            {**self.task, "next_review": "2026-01-02T08:00:00"},
            {**self.task, "at": "2026-01-02T08:00:00+00:80"},
            {**self.task, "patient": "different-case"},
        ]
        for row in rows:
            with self.subTest(row=row):
                self.snapshot["worklist"] = [row]
                self.assert_verdict(2, "inconclusive")
        self.snapshot["worklist"] = [self.task]
        self.snapshot["complete"]["reports"] = False
        self.assert_verdict(2, "inconclusive")

    def test_future_or_half_declared_transfer_is_inconclusive(self):
        self.snapshot["worklist"] = [self.task]
        self.item["responsible_owner"] = "ward-A"
        self.assert_verdict(2, "inconclusive")
        self.item["responsible_since"] = "2026-01-04T12:00:00Z"
        self.assert_verdict(2, "inconclusive")

    def test_synthetic_scope_and_unique_order_items_are_required(self):
        self.snapshot["synthetic"] = False
        self.assert_verdict(2, "inconclusive")
        self.snapshot["synthetic"] = True
        self.snapshot["expected"].append(dict(self.item))
        self.assert_verdict(2, "inconclusive")
