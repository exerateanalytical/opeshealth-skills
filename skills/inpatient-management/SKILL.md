---
name: inpatient-management
description: "Design, implement or audit inpatient management in hospital software. Use for Admission records, ward census and rounds, or tasks such as accept admission, record capacity delay, confirm placement. Use to audit a bedside care plan, signed revisions, draft approval and responsibility for clinical activities."
---

# Inpatient Management

Inspect the existing Admission model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- A reservation creates no physical occupancy. If admission is cancelled after reservation, issue a release to ADT; never silently free an occupied bed.
- A ward location or level of care change retains clinical history. Care ownership transfers only after receiving handover and actual movement are reconciled.
- Admit urgent cases to documented safe temporary locations under local policy when routine bed allocation is unavailable.
- Use a locally authorized verifying professional. Recording a verified death, certification of cause, custody transfer, notifications and physical bed release are distinct responsibilities. Never infer death from inactivity or an absent patient.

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
- [Healthcare-associated infection surveillance, validation and feedback](references/pathways/healthcare-associated-infection-surveillance.json)
- [Dialysis prescription, delivered treatment and missed-session follow-up](references/pathways/dialysis-prescription-session-and-handover.json)
- [Clinical nutrition from screening through delivered support and reassessment](references/pathways/clinical-nutrition-delivery.json)
- [Wound identification, pressure-injury prevention and healing review](references/pathways/wound-and-pressure-injury-care.json)

## Example work

- **Ward discharge.** accept admission → record capacity delay → confirm placement → receive patient → review round → start discharge plan → confirm departure. Expected outcome: `departed`.
- **Transfer and renewed plan.** accept admission → confirm placement → receive patient → propose transfer → receive transfer → start discharge plan → withdraw readiness → review round → start discharge plan → confirm departure. Expected outcome: `departed`.

## Handoffs

- On `propose_transfer`, coordinate with `admission-discharge-transfer`. Reserve the destination, confirm actual movement and reconcile the census using the same transfer identifier. A rejected transfer leaves the original location active.
- On `start_discharge_plan`, coordinate with `patient-discharge`. Track readiness reviews, medicines reconciliation, summary and outstanding follow-up. Send withdrawal to the discharge coordinator if readiness changes.
- On `receive_patient`, coordinate with `nursing-workflows`. Assign the ward tasks and obtain handover acknowledgment with current plan and unresolved items.
- On `verify_death`, coordinate with `clinical-documentation`. File the signed verification with the correct encounter. Certification of cause and notifications follow local authority. Reconcile any rejected identity link before release to downstream parties.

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
