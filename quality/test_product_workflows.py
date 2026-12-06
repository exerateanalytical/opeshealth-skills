"""Product policy regressions independent of the profiles' authored examples."""
import unittest

from .contracts import ROOT, load_json


def workflow(skill, filename, workflow_id):
    profile = load_json(ROOT / "skills" / skill / "references" / filename)
    return next(item for item in profile["workflows"] if item["id"] == workflow_id)


def reachable(model, start=None, without=()):
    states = {start or model["initial"]}
    pending = list(states)
    while pending:
        state = pending.pop()
        for step in model["steps"]:
            if step["action"] not in without and state in step["from"] and step["to"] not in states:
                states.add(step["to"])
                pending.append(step["to"])
    return states


class ProductPolicyTests(unittest.TestCase):
    def test_triage_routine_vitals_require_settlement_and_emergency_care_remains_reachable(self):
        journey = workflow("clinical-triage", "opes-triage.json", "arrival-to-receiver")
        unpaid = reachable(journey, without={"verify-full-settlement"})
        self.assertIn("payment-pending", unpaid)
        self.assertIn("emergency-accepted", unpaid)
        self.assertNotIn("assessment", unpaid)
        self.assertNotIn("nurse-ready", unpaid)
        self.assertIn("assessment", reachable(journey))

    def test_medicabria_intake_does_not_inherit_the_opes_triage_cashier_gate(self):
        journey = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "clinic-visit-worklists")
        state = journey["initial"]
        for action in ["check-in", "record-preconsultation", "request-downstream-work"]:
            step, = [s for s in journey["steps"] if action == s["action"] and state in s["from"]]
            state = step["to"]
        self.assertEqual(state, "department-work-open")

    def test_triage_handover_and_room_call_do_not_count_as_actual_provider_contact(self):
        journey = workflow("clinical-triage", "opes-triage.json", "arrival-to-receiver")
        unconfirmed = reachable(journey, start="receiver-acknowledged", without={"confirm-provider-contact"})
        self.assertIn("provider-called", unconfirmed)
        self.assertIn("provider-no-show", unconfirmed)
        self.assertNotIn("consult-in-progress", unconfirmed)
        self.assertNotIn("consultation-disposition", unconfirmed)

    def test_an_unconfirmed_mobile_collection_is_an_open_exception(self):
        journey = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "charges-and-settlement")
        pending = reachable(journey, start="collection-pending", without={"confirm-collection"})
        self.assertIn("unresolved", pending)
        self.assertNotIn("settled", pending)

    def test_a_patient_cannot_fetch_or_mark_an_unsigned_result_as_seen(self):
        journey = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "diagnostic-result-to-patient")
        unsigned = reachable(journey, without={"verify-and-sign-lab", "sign-final-imaging"})
        self.assertTrue({"entered", "imaging-draft", "withheld"}.issubset(unsigned))
        self.assertTrue(unsigned.isdisjoint({"released", "displayed", "seen"}))

    def test_offline_capture_and_refusal_cannot_mark_a_write_committed(self):
        journey = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "offline-clinical-write")
        unconfirmed = reachable(journey, without={"commit-on-server"})
        self.assertTrue({"awaiting-auth", "refused", "reviewed"}.issubset(unconfirmed))
        self.assertNotIn("accepted", unconfirmed)


if __name__ == "__main__":
    unittest.main()
