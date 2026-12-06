"""Catch routing, false coverage and source-mapping regressions in the prescriptive inventory."""
from collections import Counter
from copy import deepcopy
import unittest

from .clinical_pathways import COLLECTIONS, DIRECTORY, collections, entry_points, validate_pathway
from .contracts import ROOT, load_json, modules


class ClinicalPathwaysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = set(modules())
        cls.paths, cls.totals = collections(cls.skills)
        cls.lookup = {path["id"]: path for path in cls.paths}

    def test_medicuria_register_matches_every_canonical_oracle(self):
        register = load_json(ROOT / "examples/medicuria-target-audit/clinical-acceptance-register.json")
        expected = {}
        for collection in COLLECTIONS:
            for pathway in load_json(DIRECTORY / collection)["pathways"]:
                for ordinal, oracle in enumerate(pathway["acceptance"], 1):
                    identifier = f"{pathway['id']}/{ordinal}"
                    expected[identifier] = dict(pathway=pathway["id"], ordinal=ordinal,
                                                collection=collection, **oracle)
        cases = register["cases"]
        self.assertCountEqual([case["id"] for case in cases], list(expected))
        for case in cases:
            with self.subTest(case=case["id"]):
                oracle = expected[case["id"]]
                self.assertEqual({key: case[key] for key in oracle}, oracle)
                self.assertTrue(case["boundary"].strip())
                self.assertIn(case["disposition"], register["dispositions"])
                references = case["evidence_refs"]
                self.assertTrue(references)
                self.assertEqual(len(references), len(set(references)))
                evidence = [register["evidence"][key] for key in references]
                if case["disposition"] in {"partial", "subcheck_failed"}:
                    self.assertTrue(any(e["kind"] in {"executed_test", "executed_probe"} for e in evidence))
                if case["disposition"] == "verified":
                    # A source listing or adjacent passing suite cannot verify the entire patient-level case.
                    self.assertTrue(any(e.get("replayed_case") == case["id"]
                                        and e.get("oracle_observed") == oracle["then"]
                                        and e["kind"] in {"executed_test", "executed_probe"} for e in evidence))
        self.assertEqual(set(register["proposed_clinical_reviewers"]), {case["pathway"] for case in cases})
        self.assertTrue(all(role.strip() for role in register["proposed_clinical_reviewers"].values()))
        self.assertEqual(register["summary"]["cases"], len(expected))
        self.assertEqual(register["summary"]["pathways"], len({case["pathway"] for case in cases}))
        self.assertEqual(register["summary"]["dispositions"], dict(Counter(case["disposition"] for case in cases)))

    def test_medicuria_evidence_is_traceable_and_test_totals_balance(self):
        register = load_json(ROOT / "examples/medicuria-target-audit/clinical-acceptance-register.json")
        references = {ref for case in register["cases"] for ref in case["evidence_refs"]}
        self.assertEqual(references, set(register["evidence"]))
        for key, item in register["evidence"].items():
            with self.subTest(evidence=key):
                self.assertRegex(item["revision"], r"^[0-9a-f]{40}$")
                self.assertTrue(item["observed"].strip())
                if item["kind"] == "executed_probe":
                    self.assertTrue((ROOT / item["local_path"]).is_file())
                else:
                    self.assertTrue(item["path"].startswith(("services/", "registers/")))
                if item["kind"] == "executed_test":
                    self.assertTrue(item["methods"])
        for module, run in register["native_test_runs"].items():
            for suite, result in run["suites"].items():
                with self.subTest(module=module, suite=suite):
                    self.assertEqual(result["tests"], sum(result[k] for k in ("passed", "failures", "errors", "skipped")))
        for replay in register["specialty_opt_in_replays"]:
            self.assertEqual(replay["passed"], 1)
            self.assertEqual(sum(replay[key] for key in ("failures", "errors", "skipped")), 0)

    def test_new_service_paths_are_reachable_from_individual_skills(self):
        for name, entry in [
            ("immunization-delivery-recall","medication-administration"),
            ("mental-health-crisis-continuity","emergency-department"),
            ("rehabilitation-functional-review","patient-discharge"),
            ("inpatient-antibiotic-stewardship-review","electronic-prescribing"),
        ]:
            self.assertIn(entry, entry_points(self.lookup[name]))

    def test_specialty_gap_register_routes_each_requested_service(self):
        expected = {
            "anaesthesia-and-post-anaesthetic-recovery": "surgical-theatre",
            "small-sick-newborn-unit": "intensive-care",
            "antenatal-programme-to-birth-handover": "maternity-workflows",
            "postnatal-dyad-and-separate-dispositions": "maternity-workflows",
            "systemic-antineoplastic-treatment-cycle": "electronic-prescribing",
            "dialysis-prescription-session-and-handover": "inpatient-management",
            "hiv-programme-continuity": "outpatient-encounter",
            "tb-programme-continuity": "clinical-referrals",
            "public-health-outbreak-investigation": "hospital-quality-management",
            "clinical-nutrition-delivery": "nursing-workflows",
            "wound-and-pressure-injury-care": "nursing-workflows",
            "oral-and-dental-care": "outpatient-encounter",
            "prehospital-dispatch-and-handover": "emergency-department",
            "organ-donation-coordination": "intensive-care",
            "transplant-recipient-continuity": "surgical-theatre",
            "sexual-violence-care-and-forensic-continuity": "healthcare-rbac",
        }
        for identifier, domain in expected.items():
            with self.subTest(pathway=identifier):
                self.assertIn(domain, entry_points(self.lookup[identifier]))

    def test_reference_path_needs_an_exception_scenario(self):
        p = deepcopy(self.lookup["medication-reconciliation-at-transitions"])
        p["scenarios"] = p["scenarios"][:1]
        with self.assertRaisesRegex(ValueError, "untested edges"):
            validate_pathway(p, self.skills)

    def test_detects_an_invalid_state_jump(self):
        p = deepcopy(self.lookup["diagnostic-order-to-followup"])
        p["scenarios"][0]["actions"] = [p["steps"][-1]["action"]]
        with self.assertRaisesRegex(ValueError, "invalid replay edge"):
            validate_pathway(p, self.skills)

    def test_rejects_a_duplicate_action_from_the_same_state(self):
        p = deepcopy(self.paths[0])
        p["steps"].append(p["steps"][0])
        with self.assertRaisesRegex(ValueError, "ambiguous transition"):
            validate_pathway(p, self.skills)

    def test_rejects_unknown_domain(self):
        p = deepcopy(self.paths[0])
        p["baseline"]["existing"].append("unknown-service")
        with self.assertRaisesRegex(ValueError, "unknown entry point"):
            validate_pathway(p, self.skills)

    def test_fragmented_claim_requires_predecessor(self):
        p = deepcopy(self.lookup["immunization-delivery-recall"])
        p["baseline"]["status"] = "fragmented"
        with self.assertRaisesRegex(ValueError, "expected text entries"):
            validate_pathway(p, self.skills)

    def test_empty_applicability_or_missing_source_is_rejected(self):
        p = deepcopy(self.paths[0])
        p["sources"][0]["application"] = ""
        with self.assertRaisesRegex(ValueError, "incomplete source mapping"):
            validate_pathway(p, self.skills)

    def test_claimed_outcome_has_a_replay(self):
        p = deepcopy(self.paths[0])
        p["outcomes"].append("unobserved")
        with self.assertRaisesRegex(ValueError, "untested outcome"):
            validate_pathway(p, self.skills)
