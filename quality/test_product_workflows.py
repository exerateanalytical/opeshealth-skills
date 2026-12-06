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
    def test_partner_receipt_or_patient_read_alone_cannot_record_a_clinician_review(self):
        model = workflow("clinical-triage", "opes-triage.json", "standalone-reading-to-opescare-chart")
        received = reachable(model, without={"read-as-authorized-clinician"})
        self.assertTrue({"write-refused", "partner-reading-stored", "patient-own-reading", "chart-withheld"} <= received)
        self.assertNotIn("clinical-review-recorded", received)
        self.assertNotIn("clinical-review-recorded", reachable(model, start="chart-withheld"))
        self.assertIn("clinical-review-recorded", reachable(model))

    def test_doctor_desk_has_separate_first_page_total_and_later_case_evidence(self):
        model = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "doctor-desk-census-and-continuation")
        first = reachable(model, without={"reconcile-full-queue-indicators", "show-later-patients"})
        self.assertIn("first-page-visible", first)
        self.assertTrue({"counts-reconciled", "later-cases-visible"}.isdisjoint(first))
        self.assertIn("later-cases-visible", reachable(model, without={"reconcile-full-queue-indicators"}))

    def test_ohn_referral_receipt_alone_cannot_complete_the_proposed_clinical_loop(self):
        journey = workflow("health-information-exchange", "ohn.json", "closed-loop-referral-target")
        administrative = reachable(journey, without={"capture-attendance", "confirm-nonattendance", "decline-with-feedback"})
        self.assertIn("appointment-due", administrative)
        self.assertNotIn("closed-loop", administrative)
        self.assertNotIn("closed-loop", reachable(journey, without={"acknowledge-feedback"}))

    def test_receiving_care_can_progress_while_sender_receipt_notification_is_offline(self):
        care = workflow("health-information-exchange", "ohn.json", "closed-loop-referral-target")
        notice = workflow("health-information-exchange", "ohn.json", "referral-receipt-notification-target")
        self.assertEqual(care["initial"], notice["initial"])
        self.assertIn("attended", reachable(care, without={"notify-referrer-of-receipt"}))
        self.assertIn("retry-due", reachable(notice, without={"notify-referrer-of-receipt"}))

    def test_ohn_result_correction_requires_receiver_reconciliation(self):
        journey = workflow("health-information-exchange", "ohn.json", "versioned-result-correction")
        queued = reachable(journey, without={"reconcile-replacement-at-receiver"})
        self.assertIn("notice-enqueued", queued)
        self.assertNotIn("reconciled", queued)

    def test_device_only_procurement_receipt_cannot_reconcile_an_invoice(self):
        journey = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "purchase-to-usable-stock")
        local = reachable(journey, start="local-only", without={"reconcile-device-receipt"})
        self.assertNotIn("matched", local)
        self.assertNotIn("stock-posted", local)

    def test_referral_arrival_and_product_issue_each_require_a_separate_handover(self):
        trip = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "physical-interfacility-transfer")
        at_destination = reachable(trip, start="arrived", without={"accept-patient"})
        self.assertIn("handover-pending", at_destination)
        self.assertNotIn("transfer-reconciled", at_destination)
        unit = workflow("outpatient-encounter", "medicabria-mobile-clinic.json", "transfusion-unit-fate")
        issued = reachable(unit, start="issued", without={"check-at-bedside"})
        self.assertIn("returned", issued)
        self.assertNotIn("fate-verified", issued)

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
