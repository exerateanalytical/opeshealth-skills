---
name: clinical-triage
description: "Design, implement or audit clinical triage in hospital software. Use for TriageAssessment records, triage queue and assessment, or tasks such as start assessment, record observation, assign priority."
---

# Clinical Triage

Inspect the existing TriageAssessment model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Permit direct emergency response without identity completion, payment, vitals, an acuity score or access to the routine triage policy.
- Require approved policy and a human decision to assign a routine priority. Preserve observation units, timestamps and missing-value reasons.
- Retain original queue arrival time across reassessment. Never infer that a patient has been seen from a page, SMS, elapsed time or payment.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Example work

- **Emergency on arrival.** escalate now → accept emergency. Expected outcome: `diverted`.
- **Patient deteriorates while waiting.** start assessment → assign priority → enqueue → reassess → escalate now → accept emergency. Expected outcome: `diverted`.

## Handoffs

- On `escalate_now`, coordinate with `emergency-department`. Alert the receiving team immediately. Use bedside or telephone handover during outage and reconcile the electronic acknowledgement afterwards.
- On `call_for_consultation`, coordinate with `outpatient-encounter`. Open or resume a single scoped encounter. A duplicate call or notification must preserve the original consultation start.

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
