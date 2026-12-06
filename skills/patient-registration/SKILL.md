---
name: patient-registration
description: "Design, implement or audit patient registration in hospital software. Use for Patient records, registration and identity search, or tasks such as search directory, open provisional, select verified existing. Use for front-desk intake, patient registration and check-in."
---

# Patient Registration

Inspect the existing Patient model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Allocate temporary identifiers safely during downtime, retaining facility namespace and origin when systems reconnect.
- Never merge candidate records during registration. Search or enrollment disagreement remains on the identity team's queue.
- Enforce unique active issuer/value pairs under simultaneous registrations. Link the provisional record to the adjudicated identity without losing orders or encounter history.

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

- [Transmission-based precautions through transport, transfer and discontinuation](references/pathways/transmission-precautions-and-transfer.json)

## Example work

- **Known patient.** search directory → select verified existing. Expected outcome: `existing_selected`.
- **Urgent unidentified arrival.** open provisional → search directory → send for review → confirm existing match. Expected outcome: `existing_selected`.

## Handoffs

- On `send_for_review`, coordinate with `master-patient-index`. Accept the assessment request by search identifier. Maintain a pending task when delivery fails and reconcile the signed decision before issuing an additional permanent identifier.
- On `open_provisional`, coordinate with `clinical-triage`. Accept the provisional identifier for care and reconcile later identifiers through a versioned identity-link notification. Copy neither billing status nor duplicate flags into a clinical gate.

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
