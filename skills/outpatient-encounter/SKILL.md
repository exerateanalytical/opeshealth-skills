---
name: outpatient-encounter
description: "Design, implement or audit outpatient encounter in hospital software. Use for Encounter records, consultation chart, or tasks such as begin visit, document assessment, record order."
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
