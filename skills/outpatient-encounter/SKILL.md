---
name: outpatient-encounter
description: "Design, implement or audit outpatient encounter in hospital software. Use for Encounter records, consultation chart, or tasks such as begin visit, document assessment, record order. Use for outpatient consultation, clinician assessment, treatment planning and follow-up. Use for MEDICABRIA / Mobile Clinic workflows covering mobile patient and practitioner journeys, department worklists, offline replay and cross-device handoff, including full-census doctor desk counts."
---

# Outpatient Encounter

Inspect the existing Encounter model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Support zero or multiple orders. Absence of orders or a definitive diagnosis does not prevent accurate completion.
- Record who owns each pending result. Closure needs verification of all open orders and plans, including those administered by other modules.
- Patient departure is a clinical fact and cannot be inferred by a timeout. Receiving a result is distinct from a responsible clinician reviewing it.
- A corrected result received after closure opens a linked follow-up case. Supersede the prior reviewed version, retain communication attempts and route overdue contact to a named fallback owner.
- For each recorded order, track either review of its correlated result or a durable assigned follow-up obligation. Reject closure while any order has neither. Repeated submissions cannot count the same result or obligation against two different orders.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

For intake, consultation or dispensing, use the [outpatient visit audit](references/ambulatory-visit.md) to test the handoff to the next team, including high-census ranking and visibility, missed calls, partial supply, late results and interrupted writes.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Expected diagnostic result through clinical follow-up across a change of care](references/pathways/diagnostic-order-to-followup.json)
- [Chronic care from recall through an assessed outcome](references/pathways/chronic-care-recall.json)
- [Organised screening from offer to diagnostic or programme disposition](references/pathways/preventive-screening-resolution.json)
- [Immunization eligibility, delivery, recall and adverse-event reporting](references/pathways/immunization-delivery-recall.json)
- [Child well-care, growth and developmental follow-up](references/pathways/child-growth-development.json)
- [Palliative and home-care plan through delivered care and escalation](references/pathways/home-palliative-continuity.json)
- [Rehabilitation goals, delivered interventions and functional reassessment](references/pathways/rehabilitation-functional-review.json)
- [Antenatal enrolment, time-bound investigations and pregnancy disposition](references/pathways/antenatal-programme-to-birth-handover.json)
- [Postnatal maternal and newborn care with independent destinations](references/pathways/postnatal-dyad-and-separate-dispositions.json)
- [Systemic antineoplastic therapy from cycle authorization to toxicity follow-up](references/pathways/systemic-antineoplastic-treatment-cycle.json)
- [Dialysis prescription, delivered treatment and missed-session follow-up](references/pathways/dialysis-prescription-session-and-handover.json)
- [HIV programme linkage, retention and transfer](references/pathways/hiv-programme-continuity.json)
- [Tuberculosis evaluation, programme handover and outcome reconciliation](references/pathways/tb-programme-continuity.json)
- [Clinical nutrition from screening through delivered support and reassessment](references/pathways/clinical-nutrition-delivery.json)
- [Oral assessment, site-specific dental care and specialty referral](references/pathways/oral-and-dental-care.json)
- [Transplant candidacy, offer verification, surgery and lifelong follow-up](references/pathways/transplant-recipient-continuity.json)

## MEDICABRIA / Mobile Clinic

Use the [product workflow profile](references/medicabria-mobile-clinic.json) for mobile patient and practitioner journeys, department worklists, offline replay and cross-device handoff, including full-census doctor desk counts. Find a workflow by its ID below. Follow each action from its allowed starting state, identify the responsible role and apply its checks. Read the source labels to distinguish implementation, tests, design, owner policy and recommended corrections. An entry marked proposed is an acceptance target. Replay the scenarios on the target build with synthetic records and capture both ends of each handoff.

- `tenant-onboarding` — Provision and activate a clinic
- `clinic-visit-worklists` — Route a registered patient through triage and consultation
- `mobile-ticket-routing` — Move a waiting ticket to a service point
- `diagnostic-result-to-patient` — Release a diagnostic result and record a patient's separate read receipt
- `dispensing-and-partial-supply` — Verify and dispense an ordered item
- `admission-and-bed-turnover` — Receive a ward admission and return the bed to service
- `charges-and-settlement` — Collect charges, reconcile a payment and issue a receipt
- `patient-appointment` — Request and manage an appointment from a patient account
- `longitudinal-care-plan` — Enroll in a care plan and follow a scheduled visit
- `offline-clinical-write` — Recover a queued clinical write on a shared device
- `bedside-medication-record` — Record a bedside administration or a reason it was not given
- `shift-handover-and-note` — Transfer clinical responsibility and sign a progress note
- `cross-device-draft` — Continue one staff member's draft from a paired device
- `clinical-message` — Send and acknowledge a scoped clinical message
- `facility-emergency-broadcast` — Raise, acknowledge and close a facility emergency code
- `delegated-patient-access` — Grant, limit and revoke a patient portal relationship
- `staff-shift-cover` — Coordinate shift cover without self-approval
- `community-assessment` — Record and review a community-health assessment
- `outreach-report` — Prepare an outreach activity report
- `health-id-at-point-of-care` — Identify a patient with a Health ID card
- `remote-consultation` — Start and close a consented teleconsultation
- `interfacility-referral` — Request a receiving facility's review and return its findings
- `stock-lot-selection` — Receive and select an eligible stock lot
- `insurance-claim-response` — Submit a claim and record a payer response
- `theatre-to-recovery` — Trace a theatre case from booking to disposition
- `specialty-records` — Record a maternity form or a blood-bank unit and cross-match slip
- `birth-episode-accountability` — Audit childbirth, linked newborn identity and independent dispositions
- `transfusion-unit-fate` — Trace a prescribed blood component through issue, bedside checks and final disposition
- `purchase-to-usable-stock` — Audit requisition, purchase order, local receipt and usable stock
- `physical-interfacility-transfer` — Audit the physical transfer from the sending team to the receiving clinician
- `doctor-desk-census-and-continuation` — Doctor's desk from scoped waiting totals through the last eligible case

## Example work

- **Consultation only.** begin visit → document assessment → sign and close. Expected outcome: `completed`.
- **Late report owned.** begin visit → document assessment → record order → assign pending results → sign and close. Expected outcome: `completed`.

## Handoffs

- On `record_order`, coordinate with `laboratory-information-system`. For a laboratory order validate the patient/order correlation, accession separately and report acceptance or rejection. Keep an order worklist for unsent orders.
- On `sign_and_close`, coordinate with `clinical-documentation`. Store the signed summary version and send any late results to their assigned owner. A corrected report triggers a new review task.
- On `request_emergency_handover`, coordinate with `emergency-department`. Accept urgent handover via the available route and reconcile acknowledgement separately.

## References

- [workflow.json](references/workflow.json) — Reachable states, permitted transitions and decision rules.
- [security.json](references/security.json) — Action ownership and server-side identity and scope checks.
- [ui.json](references/ui.json) — Role-specific screens, fields, commands, layout and error states.
- [tests.json](references/tests.json) — Named synthetic paths and expected workflow outcomes.
- [operational-contract.json](references/operational-contract.json) — Handoff owners, acknowledgment and failure handling.
- [command.schema.json](references/command.schema.json) — Typed action payloads, including required inputs.
- [event.schema.json](references/event.schema.json) — The committed event returned to an authorized caller.
- [standards.md](references/standards.md) — Official sources and the limits of each mapping.
- [module.json](references/module.json) — The authoritative authoring record and implementation constraints.
