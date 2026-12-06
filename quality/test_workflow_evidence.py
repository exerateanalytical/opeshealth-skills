from contextlib import closing
import unittest

from . import reference
from .testing import Record


class WorkflowEvidenceTests(unittest.TestCase):
    def refused(self, record, action, field, value, code=422):
        grant, cmd = record.build(action)
        cmd["payload"][field] = value
        counts = lambda: record.db.execute("SELECT (SELECT COUNT(*) FROM events), (SELECT COUNT(*) FROM outbox)").fetchone()
        before = counts()
        with self.assertRaises(reference.Rejected) as rejection:
            record.call(grant, cmd)
        self.assertEqual(rejection.exception.code, code)
        self.assertEqual(counts(), before)

    def test_exchange_receipts_are_bound_to_the_active_delivery(self):
        with closing(reference.connect()) as db:
            r = Record(db, "health-information-exchange")
            r.replay(["request_exchange", "match_subject", "authorize_scope"])
            self.refused(r, "commit_disclosure", "basis_id", "superseded")
            r.advance("commit_disclosure")
            original = r.last_delivery_id
            self.refused(r, "mark_receipt_missing", "delivery_id", "other")
            r.advance("mark_receipt_missing")
            self.refused(r, "reconcile_absent_delivery", "delivery_id", "other")
            r.replay(["reconcile_absent_delivery", "authorize_scope"])
            self.refused(r, "commit_disclosure", "delivery_id", original, 409)
            r.advance("commit_disclosure")
            self.refused(r, "accept_receipt", "delivery_id", original)
            r.advance("accept_receipt")
            self.assertEqual(r.state, "receipt_recorded")

    def test_referral_no_show_and_closure_belong_to_the_right_evidence(self):
        with closing(reference.connect()) as db:
            r = Record(db, "clinical-referrals")
            r.replay(["authorize_request", "dispatch", "confirm_receipt", "accept_request", "book_visit"])
            self.refused(r, "record_no_show", "appointment_id", "another-booking")
            r.replay(["record_attendance", "send_outcome"])
            self.refused(r, "close_loop", "outcome_id", "another-result")
            r.advance("close_loop")
            self.assertEqual(r.state, "completed")

    def test_only_matching_rerun_build_fixture_and_evidence_can_close_a_finding(self):
        with closing(reference.connect()) as db:
            r = Record(db, "clinical-workflow-testing")
            r.advance("scope_run")
            self.refused(r, "start_run", "build_id", "unscoped")
            r.advance("start_run")
            old = r.last_command["payload"].copy()
            r.advance("collect_failure")
            self.refused(r, "submit_fix", "defect_id", "other-defect")
            self.refused(r, "submit_fix", "fix_build_id", old["build_id"])
            r.advance("submit_fix")
            self.refused(r, "start_run", "build_id", old["build_id"])
            self.refused(r, "start_run", "fixture_id", "unrelated")
            self.refused(r, "start_run", "run_id", old["run_id"], 409)
            r.replay(["start_run", "collect_pass"])
            self.refused(r, "accept_evidence", "evidence_id", "other-test")
            r.advance("accept_evidence")
            self.assertEqual(r.state, "accepted")
