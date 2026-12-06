---
name: clinical-triage
description: "Design, implement or audit clinical triage in hospital software. Use for TriageAssessment records, triage queue and assessment, or tasks such as start assessment, record observation, assign priority. Use for triage intake, queue reassessment and handoff to consultation. Use for OPES Triage workflows covering department questionnaires, routine settlement, emergency bypass, the doctor queue and partner readings received by OpesCare."
---

# Clinical Triage

Inspect the existing TriageAssessment model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Permit direct emergency response without identity completion, payment, vitals, an acuity score or access to the routine triage policy.
- Require approved policy and a human decision to assign a routine priority. Preserve observation units, timestamps and missing-value reasons.
- Retain original queue arrival time across reassessment. Never infer that a patient has been seen from a page, SMS, elapsed time or payment.
- Correlate no-answer and actual consultation start with the current ticket call event. Restore waiting on no answer. Send the outpatient handoff only when the receiving clinician confirms that care began.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

Follow a referral decision from the source outbox into the named recipient's worklist with the [OHN referral and triage handoff cases](references/ohn-triage-handoffs.md).

For intake, consultation or dispensing, use the [outpatient visit audit](references/ambulatory-visit.md) to test the handoff to the next team, including high-census ranking and visibility, missed calls, partial supply, late results and interrupted writes.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Acute deterioration, rapid response and reassessment on the ward](references/pathways/ward-deterioration-and-rapid-response.json)
- [Oral assessment, site-specific dental care and specialty referral](references/pathways/oral-and-dental-care.json)
- [Emergency dispatch, prehospital disposition and receiving handover](references/pathways/prehospital-dispatch-and-handover.json)

## OPES Triage

Use the [product workflow profile](references/opes-triage.json) for department questionnaires, routine settlement, emergency bypass, the doctor queue and partner readings received by OpesCare. Find a workflow by its ID below. Follow each action from its allowed starting state, identify the responsible role and apply its checks. Read the source labels to distinguish implementation, tests, design, owner policy and recommended corrections. An entry marked proposed is an acceptance target. Replay the scenarios on the target build with synthetic records and capture both ends of each handoff.

- `arrival-to-receiver` — Follow a visit from first contact through clinician handover, consultation and disposition
- `ticket-visibility-and-recovery` — Show the right information on each ticket or display
- `department-questionnaire-governance` — Select and activate a usable specialty questionnaire
- `standalone-reading-to-opescare-chart` — OPES Triage partner reading received by OpesCare

## Example work

- **Emergency on arrival.** escalate now → accept emergency. Expected outcome: `diverted`.
- **Patient deteriorates while waiting.** start assessment → assign priority → enqueue → reassess → escalate now → accept emergency. Expected outcome: `diverted`.

## Handoffs

- On `escalate_now`, coordinate with `emergency-department`. Alert the receiving team immediately. Use bedside or telephone handover during outage and reconcile the electronic acknowledgement afterwards.
- On `confirm_consultation_started`, coordinate with `outpatient-encounter`. Open or resume the scoped encounter only when the clinician confirms the current call and records the start of care. A page or an unanswered call leaves the encounter unopened.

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
