"""Defend the distinction between a recommended workflow and a verified target outcome."""
import json
import re
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import Draft202012Validator

from .audit_guide import audit_files, audit_schema, validate_report


def source_report():
    return {
        "schema_version": "1.0",
        "target": {"product": "Example clinic", "revision": "build-A", "environment": "source tree",
                   "scope": "Synthetic queue call and encounter intake"},
        "coverage_limits": ["Receiving device rendering was outside the review."],
        "checks": [{
            "id": "Q-1", "workflow": "Queue call", "status": "confirmed-defect",
            "expected": "A room call preserves the ticket until confirmed contact.",
            "observed": "The call transitions directly to seen.",
            "severity": "high", "impact": "The receiving team loses visibility of an unanswered call.",
            "basis": [{"kind": "policy", "name": "Attendance", "version": "2", "locator": "policy 2 §3",
                       "applicability": "A clinician must confirm actual attendance in this facility."}],
            "evidence": [{"kind": "source-inspection", "product": "Example clinic", "revision": "build-A",
                          "locator": "queue.handle_call at build-A", "observation": "Calling persists seen."}],
            "repair": {
                "owner": "Queue team", "policy_change": "none",
                "steps": [{"from": "waiting", "actor": "Receiving clinician", "action": "Call",
                           "guard": "Current ticket", "to": "called", "effect": "Persist the call receipt."}],
                "exceptions": [{"condition": "No answer", "owner": "Receiving clinician", "outcome": "Restore waiting."}],
                "acceptance": [{"given": "Waiting ticket", "when": "Called", "then": "No encounter has opened.",
                                "evidence_to_collect": "Persisted ticket and empty receiving queue."}],
                "rollout": "Reconcile outstanding calls against the receipt history.",
            },
        }],
    }


def verified_report():
    report = source_report()
    report["target"]["revision"] = "build-B"
    check = report["checks"][0]
    check["status"] = "verified-fix"
    check["evidence"].extend([
        {"id": "run-A", "kind": "executed-test", "product": "Example clinic", "revision": "build-A",
         "locator": "ci/1/queue", "observation": "An encounter opened.",
         "execution": {"test_id": "queue.case", "case_ref": "synthetic-unanswered-call-v1", "result": "fail"}},
        {"id": "run-B", "kind": "archived-test", "product": "Example clinic", "revision": "build-B",
         "locator": "ci/2/queue", "observation": "No encounter opened after a page.",
         "execution": {"test_id": "queue.case", "case_ref": "synthetic-unanswered-call-v1", "result": "pass"}},
    ])
    check["verification"] = {
        "before": "run-A", "after": "run-B",
        "residual_risk": "Role-specific device rendering requires facility acceptance.",
    }
    return report


class AuditContractTests(unittest.TestCase):
    def test_all_six_staff_entry_points_ship_the_same_six_ambulatory_cases(self):
        root = Path(__file__).resolve().parents[1]
        guide = (root / "quality/ambulatory-visit.md").read_text(encoding="utf-8")
        cases = guide.split("## Cases to replay on the target", 1)[1].split("\n## ", 1)[0]
        headings = re.findall(r"^(\d+)\. \*\*(.+?)\.\*\*", cases, re.MULTILINE)
        self.assertEqual([int(number) for number, _ in headings], list(range(1, 7)))
        self.assertIn("High-census queue, visibility and first contact", dict(headings).values())
        expected = {"patient-registration", "clinical-triage", "outpatient-encounter",
                    "electronic-prescribing", "pharmacy-management", "clinical-workflow-testing"}
        guides = list((root / "skills").glob("*/references/ambulatory-visit.md"))
        self.assertEqual({path.parents[1].name for path in guides}, expected)
        for path in guides:
            with self.subTest(skill=path.parents[1].name):
                self.assertEqual(path.read_text(encoding="utf-8"), guide)
                for relative_link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", guide):
                    if "://" not in relative_link:
                        self.assertTrue((path.parent / relative_link).is_file(), relative_link)
                self.assertIn("(references/ambulatory-visit.md)",
                              (path.parents[1] / "SKILL.md").read_text(encoding="utf-8"))

    def test_handoff_procedure_is_available_inside_each_relevant_skill(self):
        root = Path(__file__).resolve().parents[1]
        canonical = (root / "quality/ohn-triage-handoffs.md").read_bytes()
        copies = list((root / "skills").glob("*/references/ohn-triage-handoffs.md"))
        self.assertEqual({p.parents[1].name for p in copies},
                         {"clinical-workflow-testing", "clinical-triage", "clinical-referrals", "health-information-exchange"})
        for path in copies:
            self.assertEqual(path.read_bytes(), canonical)
            self.assertIn("(references/ohn-triage-handoffs.md)", (path.parents[1] / "SKILL.md").read_text())

    def test_bedside_plan_procedure_is_installed_and_linked_from_each_care_plan_skill(self):
        root = Path(__file__).resolve().parents[1]
        expected = {"nursing-workflows", "inpatient-management", "clinical-documentation", "clinical-workflow-testing"}
        guide = (root / "quality/bedside-care-plan.md").read_bytes()
        copies = list((root / "skills").glob("*/references/bedside-care-plan.md"))
        self.assertEqual({path.parents[1].name for path in copies}, expected)
        for path in copies:
            self.assertEqual(path.read_bytes(), guide)
            self.assertIn("(references/bedside-care-plan.md)", (path.parents[1] / "SKILL.md").read_text())

    def test_generated_reference_is_portable_and_the_schema_is_valid(self):
        files = audit_files()
        schema = json.loads(files["references/audit-report.schema.json"])
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema, audit_schema())
        guide = files["references/audit-workflow.md"]
        self.assertIn("](audit-report.schema.json)", guide)
        self.assertIn("python -m quality.audit_guide", guide)
        self.assertEqual(files, audit_files())

    def test_confirmed_source_defect_accepts_scoped_evidence(self):
        self.assertEqual(validate_report(source_report()), {"confirmed-defect": 1})

    def test_other_product_or_revision_cannot_confirm_a_defect(self):
        for field, value in (("product", "Sibling application"), ("revision", "older")):
            report = source_report()
            report["checks"][0]["evidence"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "matching evidence"):
                validate_report(report)

    def test_a_design_and_a_signed_policy_alone_cannot_confirm_a_defect(self):
        report = source_report()
        report["checks"][0]["evidence"][0]["kind"] = "design"
        with self.assertRaises(ValueError):
            validate_report(report)

    def test_a_new_design_preference_does_not_establish_a_violated_rule(self):
        report = source_report()
        report["checks"][0]["basis"][0]["kind"] = "design"
        with self.assertRaises(ValueError):
            validate_report(report)

    def test_confirmed_defect_requires_owned_repair_measurable_tests_and_exceptions(self):
        for key in ("owner", "steps", "acceptance", "exceptions"):
            report = source_report()
            del report["checks"][0]["repair"][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_report(report)

    def test_source_inspection_and_missing_evidence_cannot_claim_a_pass(self):
        for kind in ("source-inspection", "missing", "design"):
            report = source_report()
            check = report["checks"][0]
            check["status"] = "pass"
            check["evidence"][0]["kind"] = kind
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                validate_report(report)

    def test_target_execution_can_substantiate_a_pass(self):
        report = source_report()
        check = report["checks"][0]
        check["status"] = "pass"
        del check["repair"], check["severity"], check["impact"]
        check["evidence"][0]["kind"] = "observed-operation"
        check["evidence"][0]["execution"] = {"test_id": "queue.case", "case_ref": "queue-v1", "result": "pass"}
        self.assertEqual(validate_report(report), {"pass": 1})

    def test_gap_preserves_unknowns_and_requires_named_next_evidence(self):
        report = source_report()
        check = report["checks"][0]
        check["status"] = "evidence-gap"
        check["evidence"][0]["kind"] = "missing"
        del check["repair"]
        with self.assertRaises(ValueError):
            validate_report(report)
        check["next_evidence"] = "Observe encounter creation with a synthetic unanswered call."
        self.assertEqual(validate_report(report), {"evidence-gap": 1})

    def test_recommendation_does_not_need_a_manufactured_target_defect(self):
        report = source_report()
        check = report["checks"][0]
        check["status"] = "proposed-improvement"
        check["evidence"][0]["kind"] = "design"
        self.assertEqual(validate_report(report), {"proposed-improvement": 1})

    def test_duplicate_check_ids_are_rejected(self):
        report = source_report()
        report["checks"].append(deepcopy(report["checks"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate check ID"):
            validate_report(report)

    def test_null_target_identity_preserves_only_gaps_and_provisional_designs(self):
        for field in ("product", "revision"):
            for status in ("evidence-gap", "proposed-improvement", "pass", "verified-fix", "confirmed-defect", "not-applicable"):
                report = verified_report() if status == "verified-fix" else source_report()
                report["target"][field] = None
                check = report["checks"][0]
                for e in check["evidence"]:
                    e[field] = None
                check["status"] = status
                if status in ("evidence-gap", "proposed-improvement"):
                    check["next_evidence"] = "Read the target build ID, then trace the synthetic operation."
                    self.assertEqual(validate_report(report), {status: 1})
                else:
                    with self.subTest(field=field, status=status), self.assertRaises(ValueError):
                        validate_report(report)

    def test_unknown_identity_strings_do_not_verify_even_if_target_and_evidence_match(self):
        for field, value in (("revision", " UnKnOwN "), ("revision", "latest"), ("revision", "<commit>"),
                             ("revision", "not_provided"), ("product", "n/A"), ("product", "TBD")):
            report = source_report()
            report["target"][field] = value
            report["checks"][0]["evidence"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate_report(report)

    def test_failing_regression_with_an_unidentified_old_revision_cannot_close_a_fix(self):
        report = verified_report()
        report["checks"][0]["evidence"][1]["revision"] = None
        with self.assertRaises(ValueError):
            validate_report(report)

    def test_verified_fix_requires_the_same_regression_on_the_correct_builds(self):
        self.assertEqual(validate_report(verified_report()), {"verified-fix": 1})
        for field, value in (("test_id", "unrelated.case"), ("case_ref", "different-fixture"),
                             ("result", "fail"), ("revision", "build-C"), ("kind", "source-inspection")):
            report = verified_report()
            after = report["checks"][0]["evidence"][-1]
            if field in after:
                after[field] = value
            else:
                after["execution"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_report(report)

    def test_other_product_original_failure_cannot_close_a_target_patch(self):
        report = verified_report()
        report["checks"][0]["evidence"][1]["product"] = "Different application"
        with self.assertRaisesRegex(ValueError, "both runs must concern the target product"):
            validate_report(report)

    def test_unrelated_artifact_duplicate_ids_and_ambiguous_run_pointer_are_rejected(self):
        for mode in ("missing", "unrelated", "duplicate-id", "same-locator"):
            report = verified_report()
            check = report["checks"][0]
            if mode == "missing":
                check["verification"]["before"] = "foreign-run"
            elif mode == "unrelated":
                check["evidence"][0]["id"] = "source-only"
                check["verification"]["before"] = "source-only"
            elif mode == "duplicate-id":
                check["evidence"][0]["id"] = "run-A"
            else:
                check["evidence"][-1]["locator"] = "ci/1/queue"
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                validate_report(report)

    def test_passing_or_inconclusive_run_alone_does_not_confirm_a_defect(self):
        for result in ("pass", "inconclusive"):
            report = source_report()
            e = report["checks"][0]["evidence"][0]
            e.update(kind="executed-test", execution={"test_id": "queue.case", "case_ref": "v1", "result": result})
            with self.subTest(result=result), self.assertRaises(ValueError):
                validate_report(report)

    def test_policy_change_requires_versioned_owner_approval_for_closure(self):
        report = verified_report()
        check = report["checks"][0]
        check["repair"]["policy_change"] = "clinical"
        with self.assertRaises(ValueError):
            validate_report(report)
        approval = {"authority": "Facility clinical lead", "version": "policy-3", "locator": "approval record 3",
                    "scope": "Pilot facility intake", "decision": "approved", "policy_change": "clinical",
                    "product": "Example clinic"}
        check["verification"]["approval"] = approval
        self.assertEqual(validate_report(report), {"verified-fix": 1})
        for key, value in (("policy_change", "financial"), ("product", "Different clinic"), ("decision", "pending")):
            check["verification"]["approval"] = {**approval, key: value}
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_report(report)

    def test_cli_reports_structure_separately_from_the_outcomes(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.json"
            cmd = [sys.executable, "-m", "quality.audit_guide", str(path)]
            path.write_text(json.dumps(source_report()), encoding="utf-8")
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("confirmed-defect: 1", result.stdout)
            path.write_text("{}", encoding="utf-8")
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Invalid audit report", result.stderr)


if __name__ == "__main__":
    unittest.main()
