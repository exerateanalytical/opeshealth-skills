---
name: maternity-workflows
description: "Design, implement or audit maternity workflows in hospital software. Use for MaternityEpisode records, maternity episode, or tasks such as register episode, record antenatal visit, enter delivery."
---

# Maternity Workflows

Inspect the existing MaternityEpisode model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Never assign the same identifier to mother and child. Within a delivery, enforce birth-record and newborn linkage uniqueness while supporting multiple births.
- Capture birth outcomes, antepartum loss and transfers under locally approved processes. Maternal/newborn disagreement blocks the affected link, independent care remains available.
- Verify the expected recording status of every individual birth before episode completion; the care team documents an explicit exception for an unresolved link with an assigned reviewer.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Child well-care, growth and developmental follow-up](references/pathways/child-growth-development.json)
- [Small or sick newborn admission, neonatal-unit care and transition](references/pathways/small-sick-newborn-unit.json)
- [Antenatal enrolment, time-bound investigations and pregnancy disposition](references/pathways/antenatal-programme-to-birth-handover.json)
- [Postnatal maternal and newborn care with independent destinations](references/pathways/postnatal-dyad-and-separate-dispositions.json)

## Example work

- **Repeated antenatal encounters and birth.** register episode → record antenatal visit → record antenatal visit → enter delivery → record delivery → link newborn → record outcome → complete followup plan. Expected outcome: `completed`.
- **Multiple births with link review.** enter delivery → record delivery → link newborn → flag identity discrepancy → resolve birth link → link newborn → record outcome → complete followup plan. Expected outcome: `completed`.

## Handoffs

- On `link_newborn`, coordinate with `patient-registration`. Correlate each individual birth with its own patient identity. Detect duplicate birth records and hold uncertain links for steward review.
- On `call_urgent_team`, coordinate with `emergency-department`. Escalate promptly on the available channel. Manage maternal and infant care and receipts separately without waiting for identity reconciliation.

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
