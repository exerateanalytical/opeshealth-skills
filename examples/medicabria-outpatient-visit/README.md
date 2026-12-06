# MEDICABRIA ordinary outpatient visit

One synthetic patient attends for a routine review. A second patient at the same site stays in the triage queue. The test follows the first patient's identifiers from registration through the examination, prescription order, pharmacist verification, stock issue and recorded follow-up contact. It exercises the MEDICABRIA baseline [cb0641ee](https://github.com/Opesware-Technologies/mobileclinic/tree/cb0641ee54771ca025578b1ea855781bb4425f34).

| Step | Independent check |
| --- | --- |
| Intake and triage | The encounter API rejects an attempt to attach the second patient's triage ID to the first patient with HTTP 400. Recording the correct encounter closes one visit. A fresh queue read still shows the second patient. |
| Consultation and prescribing | A fresh encounter read returns the examination. The signature endpoint and its database row identify the clinician who attested the note. The separate prescription order carries the same patient and encounter IDs, the prescriber actor, licence string and signature reference. The lot still holds 40 units. |
| Pharmacy issue and retry | A distinct pharmacist verifies the order and issues six units against its line. An exact retry with the original key, body and version returns a replay. The dispensing list contains one record and the lot has 34 units. |
| Follow-up and reconciliation | Staff record the scheduled follow-up as contacted. A PostgreSQL query joins this visit, encounter, note signature, follow-up, prescription, dispensing and stock movement. It finds one six-unit issue and the corresponding six-unit deduction. The second patient still has a waiting triage, zero encounters, zero prescriptions and zero follow-ups. |

The stock ledger records a pharmacist's issue. The ordinary prescription dispensing entry exercised here has no receiver identity or pickup acknowledgment. A facility verifying pickup should find its own handover record and match the patient or authorized recipient, dispensing ID and quantity, staff member, and time. The care-plan module has a separate collection command for an existing enrolment and refill. Its optional dispensing reference is supplied by staff. This visit creates neither an enrolment nor a refill. The contacted follow-up records a staff action. A final disposition such as departure home or transfer requires a separately linked disposition record. [Prescription dispensing API](https://github.com/Opesware-Technologies/mobileclinic/blob/cb0641ee54771ca025578b1ea855781bb4425f34/src/main/java/com/opeshealth/orders_medication/api/RxController.java) · [Care-plan collection service](https://github.com/Opesware-Technologies/mobileclinic/blob/cb0641ee54771ca025578b1ea855781bb4425f34/src/main/java/com/opeshealth/care_plans/application/CarePlanService.java)

## Reproduce

In a disposable checkout of the pinned mobileclinic revision, set `skills_checkout` to the absolute path of this skills repository. Use the product's Maven and JDK 21-compatible build environment. Run as an ordinary operating-system user with a writable temporary directory so embedded PostgreSQL can start.

```sh
skills_checkout=/absolute/path/to/opeshealth-skills
test "$(git rev-parse HEAD)" = cb0641ee54771ca025578b1ea855781bb4425f34
cp "$skills_checkout/examples/medicabria-outpatient-visit/OrdinaryOutpatientVisitEvidenceTest.java" \
  src/test/java/com/opeshealth/outpatient_clinical/
mvn -B -Dtest=OrdinaryOutpatientVisitEvidenceTest test
```

The fixture starts and closes a private database, runs the product migrations, enables the three relevant API flags and sets up synthetic triage and consultation-control settings. Spring MockMvc exercises the production controllers. The fixture supplies the staff identities, uses the real consultation and billing adapters, and executes application writes under a non-superuser role subject to row-level security. A separate database-owner connection checks the result. No external login, professional-licence verification, cryptographic prescription-signature verification or physical handover takes place in the test.

The committed example passed locally through Maven Surefire with one test, zero failures, zero errors and zero skips. The local build used the pinned product POM, the required production sources and the migration resources. The full product suite was a separate hosted run. Its backend job passed both Maven verification and the reverse-order end-to-end suite, including the native class that exercises registration, triage, encounter and partial dispensing. The custom test was added to this skills repository after that run. [Native ClinicalFlowE2eTest](https://github.com/Opesware-Technologies/mobileclinic/blob/cb0641ee54771ca025578b1ea855781bb4425f34/src/test/java/com/opeshealth/e2e/ClinicalFlowE2eTest.java) · [Pinned backend job](https://github.com/Opesware-Technologies/mobileclinic/actions/runs/45998430363/job/140503755095)

## Verify isolation with two populated clinics

A separate native pharmacy test reached its final isolation assertion after verifying partial issue, retry, invoicing and return. It then expected a second clinic's entire prescription list to be empty. That expectation failed twice when a preceding ordinary-visit test had legitimately created a prescription in the second clinic. In a targeted HTTP and PostgreSQL replay, the second clinic could see its own order, its read of the foreign order returned 404, and its filtered list for the foreign encounter contained zero items. Assert those specific outcomes and preserve the positive same-clinic control. Four hosted native runs confirmed the cause. The original pharmacy case passed alone and failed its last assertion after the ordinary-visit case. With the corrected assertion, both classes passed in both orders. [Four native runs](https://github.com/Opesware-Technologies/mobileclinic/actions/runs/47713008061) · [Independent test repair](https://github.com/Opesware-Technologies/mobileclinic/pull/408)
