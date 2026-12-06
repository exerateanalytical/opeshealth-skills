# Next evidence for 44 MEDICURIA cases awaiting replay

Each row points to the original case and identifies the next record, receiver or observation to obtain. All 44 retain their existing status in the [case register](coverage.md). The five groups describe the next test to run. A proposed endpoint or facility witness does not establish that an entire service is present or absent. Source links refer to application revision `7318e87a70b958aef6c0b5c2ebc947f5987ce04c`.

## Protected contact and queued communications · 8

Use one synthetic patient, an initially authorized proxy, a second authorized recipient and a pending message. After the contact changes, read the portal, pending outreach, disclosure decision and actual channel receipt independently. Keep the original clinical deadline visible. The scheduling reminder request contains the appointment and scope, while the receiving channel resolves delivery. [Scheduling ports](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/scheduling-core/src/main/java/org/medicuria/scheduling/SchedulingPorts.java) · [Portal patient store](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/portal-core/src/main/java/org/medicuria/portal/PatientStore.java) · [Privacy decisions](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/privacy-core/src/main/java/org/medicuria/privacy/PrivacyStore.java)

| Pathway | Cases | Additional evidence |
|---|---|---|
| [Child safeguarding](coverage.md#child-safeguarding-and-safe-referral) | 1, 4 | Inspect scheduled sends, shared-device previews and agency disclosures before and after a contact becomes unsafe. |
| [Mental-health crisis](coverage.md#mental-health-crisis-continuity) | 3 | Inspect proxy-visible notification metadata and the clinician's timed retry. |
| [Antenatal care](coverage.md#antenatal-programme-to-birth-handover) | 2, 4 | Follow failed safe contact or a recorded pregnancy loss through a pre-existing reminder and open investigations. |
| [Postnatal care](coverage.md#postnatal-dyad-and-separate-dispositions) | 2 | Trace a relative's disclosure request and the worker's still-owned task. |
| [HIV programme](coverage.md#hiv-programme-continuity) | 1 | Compare the outgoing channel history with the confidential overdue queue. |
| [Sexual-violence care](coverage.md#sexual-violence-care-and-forensic-continuity) | 3 | Trace child-protection responsibility and any separately authorized disclosure after proxy revocation. |

Three unchanged native methods passed individually on disposable PostgreSQL 18.6. Scheduling refused the unconfigured reminder channel and proxy consent. Its success branch used recording test adapters. The portal refused access after revocation of a real, previously active proxy grant, with a fixture consent port. Privacy moved an authorized disclosure to `REVIEW_REQUIRED` after revocation, verified by SQL. These were separate service runs. An already-queued send crossing all three services and a facility's actual channel still requires replay. [Scheduling test](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/scheduling-core/src/test/java/org/medicuria/scheduling/SchedulingProductionExtensionsIntegrationTest.java#L288) · [Portal test](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/portal-core/src/test/java/org/medicuria/portal/PatientScreensPgTest.java#L204) · [Privacy test](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/privacy-core/src/test/java/org/medicuria/privacy/PrivacyPgIntegrationTest.java#L150)

## Urgent handoff, review and accountable receipt · 9

The emergency intake route takes a provisional presentation. The nursing handover records a designated receiver and supports rejection or acknowledgment. The referrals service records acceptance, attendance and ownership separately. Exercise the recipient's own worklist with an earlier or unrelated event as the control. [Emergency intake](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/clinical-core/src/main/java/org/medicuria/triage/EmergencyIntakeHttpHandler.java) · [Nursing handover](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/clinical-core/src/main/java/org/medicuria/nursing/NursingHandoverJdbc.java) · [Referral history and ownership](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/referrals-core/src/main/java/org/medicuria/referrals/ReferralStore.java)

| Pathway | Cases | Additional evidence |
|---|---|---|
| [Ward deterioration](coverage.md#ward-deterioration-and-rapid-response) | 1 | Match the offline family call, actual responder attendance and later entry in one response episode. |
| [Transmission precautions](coverage.md#transmission-precautions-and-transfer) | 1, 3, 4 | Read the active precaution and placement exception after a wrong-encounter result or an in-transit revision. Check transport and ward receipts separately. |
| [Child safeguarding](coverage.md#child-safeguarding-and-safe-referral) | 2 | Observe the approved immediate call while the form is incomplete, then recover the original time and protection owner. |
| [Antibiotic stewardship](coverage.md#inpatient-antibiotic-stewardship-review) | 1 | Retry one offline recommendation. Read its decision queue, dispensing and administration for the same order. |
| [Mental-health crisis](coverage.md#mental-health-crisis-continuity) | 2 | Verify that the emergency receiver sees the assessment limitations on the actual handover. |
| [Anaesthetic recovery](coverage.md#anaesthesia-and-post-anaesthetic-recovery) | 1 | Present a new concern after signed clearance and check the version accepted at ward transfer. |
| [Outbreak response](coverage.md#public-health-outbreak-investigation) | 3 | Stand down one incident and read both post-incident surveillance and outstanding individual follow-up. |

## Specialty episodes with installed legacy definitions · 9

M17 lists eight installed legacy definitions. Its newer typed package register is marked for review without clinical approval. The compatibility service records clinician-authored assessments and episode transitions. First demonstrate the patient, episode and specific clinical unit in its own record, then check the downstream action or outcome. [Specialty registry](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/registers/m17-specialty-registry-v1.json) · [Typed package readiness](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/registers/m17-typed-readiness-v1.json) · [Specialty episode service](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/specialty-core/src/main/java/org/medicuria/specialty/SpecialtyStore.java)

| Pathway | Cases | Additional evidence |
|---|---|---|
| [Chronic care](coverage.md#chronic-care-recall) | 1, 2 | P06. Compare an unmet goal with an unmeasured one, then check overdue ownership after an administrative event and restart. |
| [Child development](coverage.md#child-growth-development) | 2 | P02. Carry an independent caregiver concern through a reassuring screen to the clinician's recorded disposition. |
| [Rehabilitation](coverage.md#rehabilitation-functional-review) | 2 | P08. Reload the missed session, agreed accommodation, assigned provider and review date. |
| [Systemic therapy](coverage.md#systemic-antineoplastic-treatment-cycle) | 2, 4 | P07. Read delivered, withheld and remaining quantities per component, then trace actual exposure to the after-hours receiver. |
| [Wound care](coverage.md#wound-and-pressure-injury-care) | 1, 2 | P05. Preserve separate lesion IDs after closure of one site. Verify a referral after photography is declined. |
| [Dental care](coverage.md#oral-and-dental-care) | 1 | P04. Retain both notation systems and read the site hold before any procedure entry. |

## Coverage, follow-up and actual treatment · 9

Identify the owner of each source event and the rule or denominator that consumes it. The programme registry enumerates malaria, UHC, surveillance, finance and cross-programme pages. Its owner-record adapter distinguishes a found record, a missing one and an unavailable source. The M17 registry marks the renal, psychiatry and palliative package IDs as reserved and uninstalled. Inspect facility configuration and other interfaces before deciding where these clinical records can be obtained. [Programme registry](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/registers/health-programmes.json) · [Programme owner-record reads](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/programmes-core/src/main/java/org/medicuria/programmes/OwnerRecords.java) · [M17 definition status](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/registers/m17-specialty-registry-v1.json)

| Pathway | Cases | Additional evidence |
|---|---|---|
| [Preventive screening](coverage.md#preventive-screening-resolution) | 1 | Recalculate the completed-screen count from one refusal and one inadequate sample, and locate the owned repeat. |
| [Immunization](coverage.md#immunization-delivery-recall) | 1, 2, 3 | Reconcile imported, declined, deferred and delivered events to stock and coverage. Verify forecast rule/version and replay one administration with its separate adverse-event report acknowledgment. |
| [Mental-health crisis](coverage.md#mental-health-crisis-continuity) | 4 | Compare a delivered message against the clinical reassessment count and outstanding owner. |
| [Home palliative care](coverage.md#home-palliative-continuity) | 1 | Compare a scheduled undelivered visit with the dated provider contact and overdue home queue. |
| [Dialysis](coverage.md#dialysis-prescription-session-and-handover) | 1, 2, 3 | Obtain the actual treatment source for booking reconciliation, interrupted machine intervals and later recovery of a home-device upload. |

## Dispatch, external authority and custody · 9

Use the actual source and receiver identified by the facility. Local ED intake can establish hospital-side arrival, M16 can establish a scoped referral decision, and M32 can establish a disclosure decision. Ask for the case-linked records in the dispatcher, transplant network, specimen custodian or receiving agency when their action is the outcome under test. The local sources below establish only their respective boundaries. [Emergency intake](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/clinical-core/src/main/java/org/medicuria/triage/EmergencyIntakeHttpHandler.java) · [Referral store](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/referrals-core/src/main/java/org/medicuria/referrals/ReferralStore.java) · [Disclosure decision and independent review](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/services/privacy-core/src/test/java/org/medicuria/privacy/PrivacyPgIntegrationTest.java#L183)

| Pathway | Cases | Additional evidence |
|---|---|---|
| [Prehospital dispatch](coverage.md#prehospital-dispatch-and-handover) | 1, 3 | Reconcile two victims under one incident to the individual arrival and the independent supervisor disposition of an unfound patient. |
| [Organ donation](coverage.md#organ-donation-coordination) | 1, 2, 3 | Inspect private withdrawal, per-organ label and receipt, and independently documented authority for the deceased donor case. |
| [Transplant recipient](coverage.md#transplant-recipient-continuity) | 1, 2 | Follow the actual offer, withdrawal or mismatched identity to the theatre hold and network notice or receipt. |
| [Sexual-violence care](coverage.md#sexual-violence-care-and-forensic-continuity) | 1, 2 | Read separate clinical, collection and disclosure decisions, and the actual custodian and authorized transfer where applicable. |
