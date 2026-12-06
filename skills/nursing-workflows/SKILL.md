---
name: nursing-workflows
description: "Design, implement or audit nursing workflows in hospital software. Use for NursingTask records, my ward tasks, or tasks such as accept task, verify context, record observation. Use to audit a bedside care plan, signed revisions, draft approval and responsibility for clinical activities."
---

# Nursing Workflows

Inspect the existing NursingTask model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Repeated bedside observations remain separately attributable. Scope of practice and assignment are enforced at write time.
- An alert acknowledgement does not resolve an abnormal observation or prove an intervention. Carry open escalations and omissions through shift handover.
- Prevent a missed or refused task being reported as performed; if a later attempt is authorized, create a linked occurrence.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

For signed care plans, use the [bedside care-plan audit](references/bedside-care-plan.md) to trace the approved plan, pending revisions, activity owners and the receiving nurse's view.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Acute deterioration, rapid response and reassessment on the ward](references/pathways/ward-deterioration-and-rapid-response.json)
- [Transmission-based precautions through transport, transfer and discontinuation](references/pathways/transmission-precautions-and-transfer.json)
- [Immunization eligibility, delivery, recall and adverse-event reporting](references/pathways/immunization-delivery-recall.json)
- [Anaesthetic assessment, monitored recovery and onward transfer](references/pathways/anaesthesia-and-post-anaesthetic-recovery.json)
- [Postnatal maternal and newborn care with independent destinations](references/pathways/postnatal-dyad-and-separate-dispositions.json)
- [Dialysis prescription, delivered treatment and missed-session follow-up](references/pathways/dialysis-prescription-session-and-handover.json)
- [Clinical nutrition from screening through delivered support and reassessment](references/pathways/clinical-nutrition-delivery.json)
- [Wound identification, pressure-injury prevention and healing review](references/pathways/wound-and-pressure-injury-care.json)

## Example work

- **Observed and performed.** accept task → verify context → record observation → complete task. Expected outcome: `performed`.
- **Concern reassessed.** accept task → verify context → report concern → acknowledge concern → review task → complete task. Expected outcome: `performed`.

## Handoffs

- On `report_concern`, coordinate with `inpatient-management`. Notify the current responsible clinician. If electronic receipt is delayed, use the locally defined urgent contact route and reconcile timestamps.
- On `complete_task`, coordinate with `medication-administration`. For linked medication tasks reconcile against the actual administration record. Completing a checklist must never generate a dose administration automatically.
- On `accept_concern_handover`, coordinate with `inpatient-management`. Transfer the open escalation and its required follow-up to the named accepting owner. Receipt ends this nursing assignment. Reconcile persistent open clinical tasks separately.
- On `accept_reassessment_handover`, coordinate with `inpatient-management`. Transfer the open escalation and its required follow-up to the named accepting owner. Receipt ends this nursing assignment. Reconcile persistent open clinical tasks separately.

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
