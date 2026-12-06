# Changes

## 3.3.6

Added a signed care-plan audit to the nursing, inpatient, clinical documentation and workflow testing skills. It exercises preservation of activity owners across edits, active versus proposed revisions, explicit reassignment, rejection and the receiving nurse's independent read. [Bedside care-plan procedure](skills/nursing-workflows/references/bedside-care-plan.md)

## 3.3.5

All 40 audit procedures now exercise calendar dates across time zones, isolation between two populated clinics and outbound delivery after an authorization change. The six ambulatory guides link a real consultation, prescription, single pharmacy issue after retry and follow-up contact. The MEDICURIA audit gained evidence for nine specialty scenarios, including a defect involving the day shown to staff. [Results and reproduction](examples/medicuria-target-audit/README.md#nine-specialty-cases-and-the-follow-up-date-shown-to-staff)

## 3.3.4

Added full-queue or displayed-page counter checks to the six ambulatory skills. A worked MEDICABRIA replay catches three misleading totals even when every first-page patient is in the correct order. The separate OPES Triage-to-OpesCare workflow covers receipt, consent, replay, conflicting content, chart provenance and the receiving clinician's responsibilities. [Release evidence](INTEGRATION-EVIDENCE.md#verification-of-release-334)

## 3.3.3

The six ambulatory skills now include target procedures for checking emergency intake from the browser through the receiving worklist and a partial-fill retry across independent prescribing and pharmacy databases. The triage, referral, exchange and testing skills include a reproducible OHN referral decision through its event hub and notification inbox. [Application evidence](INTEGRATION-EVIDENCE.md#verification-of-release-333)

## 3.3.2

- Added a sixth portable outpatient case to the testing skill and the five skills used for ordinary clinic visits. The auditor checks the first eligible patient at high census, consent and permissions before pagination, and actual clinician contact after an unanswered call.
- Shipped a standalone first-page comparison in all six skills. It detected two faulty MEDICURIA views and accepted their repaired responses against independent synthetic database extracts.
- Added two reproducible MEDICURIA allergy probes and updated the 103-case audit register. The same-surname case met its complete synthetic service-level expectations. The stale-review case gained separate prescribing and bedside evidence. [Target evidence](examples/medicuria-target-audit/README.md#an-allergy-update-in-two-patients-with-the-same-surname)
- Recorded the MEDICURIA baseline queue failure and the separately tested candidates for high-census ranking and first-contact handling. [Queue ranking](https://github.com/opeshealth/medicuria/pull/541) · [Missed calls](https://github.com/opeshealth/medicuria/pull/540)

## 3.3.1

Added an independently attributable pickup receipt for a partial pharmacy issue. A synthetic MEDICURIA test reproduced a lost reply, a four-unit issue from a ten-unit prescription, a subsequent six-unit fill and an uncollected control order. The pharmacy skill now asks for the same evidence after a partial fill or a later cancellation. [Reproduction and scope](INTEGRATION-EVIDENCE.md#partial-dispensing-after-a-lost-acknowledgment)

Published the case-by-case MEDICURIA register and a repeatable medication-reconciliation check using the application's HTTP handler and PostgreSQL. [Target audit](examples/medicuria-target-audit/)

## 3.3.0

Added dedicated pathways for all sixteen services identified in the 3.2.0 specialty gap register. Publish the appropriate paths with each relevant domain skill and check that all declared edges and outcomes are exercised. The existing 40 domain commands, exchange contracts and product profiles retain their prior versions.

Added a portable outpatient visit audit to the central testing skill and the five commands covering check-in, triage intake, consultation, prescribing and dispensing. Five cases follow the receiving team and the remaining clinical or stock obligation.

Application repair evidence includes draft changes in MEDICURIA, Mobile Clinic and HealthCore, with distinct results for source inspection, synthetic service tests, database acceptance and model-only checks. See [integration evidence](INTEGRATION-EVIDENCE.md).

## 3.2.0

- Added 15 source-mapped clinical reference pathways with baseline gaps, alternative routes, named owners and target acceptance probes. The central audit skill and relevant individual domain skills include the designs.
- Added a service coverage assessment and a repository evidence guide. The guides distinguish working patterns from implementation errors, identify remaining specialty gaps and describe how to establish local acceptance.
- Added a portable synthetic expected-result surveillance check. It distinguishes an unowned overdue order from a currently owned follow-up, a legitimately settled item and inconclusive evidence. Transfer checks require the current receiving assignment.
- Existing domain command and event versions remain compatible. The added pathways describe proposed care processes. Adopting facilities choose and validate their implementations and clinical policies.

## 3.1.0

All 40 skills include a workflow audit procedure and a structured report format. Clinical Workflow Testing adds a cross-module audit procedure. Auditors can record the current behavior, its source, a corrected end-to-end flow, recovery, ownership, acceptance tests and the evidence still needed. The report checker tests the consistency of the submitted evidence references. [Audit guide](skills/clinical-workflow-testing/references/audit-workflow.md) · [Worked MEDICURIA finding](examples/medicuria-referral-retry/report.json)

Health Information Exchange now includes an OHN product profile. The MEDICABRIA profile adds childbirth, transfusion, procurement and physical interfacility transport with separate observed and proposed steps. The target flows preserve the difference between receiver notification, clinical action and sender review. [OHN profile](skills/health-information-exchange/references/ohn.json) · [MEDICABRIA profile](skills/outpatient-encounter/references/medicabria-mobile-clinic.json)

The reference adapter now binds exchange receipts to the active delivery, referral no-shows and closure to the relevant appointment or outcome, and QA acceptance to the recorded build, fixture, defect, run and evidence. Integrations should reconcile ambiguous open records and supply the actual recorded identifiers when resuming work. Existing signed events and exact committed retries retain their original receipts.

## 3.0.0

The Clinical Triage skill now includes the OPES Triage patient, nurse, cashier and receiving-clinician workflows. The Outpatient Encounter skill includes the MEDICABRIA Mobile Clinic workflows. Both names appear in Claude's skill discovery metadata. The product profiles distinguish source implementation, upstream test evidence, design and owner requirements. The validator replays each named scenario and checks each declared transition. [OPES Triage profile](skills/clinical-triage/references/opes-triage.json) · [MEDICABRIA profile](skills/outpatient-encounter/references/medicabria-mobile-clinic.json)

### Migrating the consultation handoff from 2.0.0

1. Update the queue client. Send `call_for_consultation` with `occurred_at` and save the call event ID. The ticket enters `called` and stays visible. The outgoing outpatient handoff is deferred.
2. If the patient answers and care actually starts, the receiving clinician submits `confirm_consultation_started` with `call_event_id`, `receipt_id` and `occurred_at`. Subscribe the outpatient adapter to this event to open or resume the encounter. If the call goes unanswered, submit `record_no_answer` with `call_event_id`, `occurred_at` and `reason` and retain the original queue priority and arrival time. A later call has a new event ID.
3. Preserve completed v2 receipts and existing handoffs. The reference adapter recognizes an exact authorized retry of a committed v2 call and returns its original receipt. For a v2 `seen` record without evidence of clinical contact, reconcile it with the receiving service before recording a new contact or changing the queue. The triage event schema accepts both historical v2 receipts and current v3 events. Other modules retain their v2 event formats.

Outpatient closure now checks that each order has its own result review or follow-up evidence. An open legacy encounter with ambiguous evidence requires reconciliation before closure. Late-result follow-up can close only against the result version that opened it. The original events remain available for audit. [Regression tests](model_tests.py)

## 2.0.0

All 40 skill names remain available. Install by plugin or by individual directory. Branching statecharts, typed inputs, per-action evidence requirements, local command/event schemas and scenario paths replace the older workflow format. The release adds an OpenAPI contract, a synthetic transactional adapter, concurrent replay tests and a clean Claude Code installation check.

### Migrating from 1.2.0

Existing consumers that parse the JSON must migrate explicitly. Start with a separate checkout. Match the old action by meaning and responsible role, then map each outstanding record into a locally reviewed state. Capture who makes the decision for ambiguous or partially processed records. Reconcile previously emitted messages and keep the original version on receipts. A bulk renaming of state strings loses clinical and financial history.

| Previous consumer input | Current equivalent |
| --- | --- |
| Linear workflow states and numeric transition IDs | `references/workflow.json` provides named actions, allowed source states, outcomes and actor roles |
| Generic transition permission | `references/security.json` maps procedure-specific permissions and independent reviewers |
| Logical exception field names | `references/ui.json` and `references/command.schema.json` define typed data and conditional forms |
| Generic exception notification | `references/event.schema.json` and `references/operational-contract.json` specify named events and consumers |
| 844 written acceptance specifications and 800 in-memory examples | Current `references/tests.json` gives named business journeys; executable tests also exercise every authored source/action edge, wire format, retry and transaction. Test counts between versions measure different things. |

The exact earlier source, tests, acceptance specifications and audit remain available at [v1.2.0 commit 13d09f9](https://github.com/exerateanalytical/opeshealth-skills/tree/13d09f9872088f8fb822cf6728f73add34e815b5).

## 1.2.0

Introduced one named exception per skill, action permissions and local reference-model checks.

## 1.1.0

Added module-specific operational contracts, review ownership, recovery checkpoints and an in-memory model.

## 1.0.0

Initial 40 skills and engineering requirements.
