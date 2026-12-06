"""Catch routing, false coverage and source-mapping regressions in the prescriptive inventory."""
from copy import deepcopy
import unittest

from .clinical_pathways import collections, entry_points, validate_pathway
from .contracts import modules


class ClinicalPathwaysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = set(modules())
        cls.paths, cls.totals = collections(cls.skills)
        cls.lookup = {path["id"]: path for path in cls.paths}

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
