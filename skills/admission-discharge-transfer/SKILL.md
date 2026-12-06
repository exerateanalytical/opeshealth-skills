---
name: admission-discharge-transfer
description: "Design, implement or audit admission discharge transfer in hospital software. Use for ADTEvent records, bed and movement board, or tasks such as reserve admission, reserve transfer, record no capacity."
---

# Admission Discharge Transfer

Inspect the existing ADTEvent model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Derive and verify movement kind from the authoritative order. Require origin for transfer and discharge. Require destination for admission and transfer. Enforce different source and destination for transfers.
- Use one atomic occupancy change for origin, destination and reservation consumption. Release only this patient's reservations on cancellation.
- A correction after reconciliation is its own linked movement repair case and is re-published with a fresh event identifier. Retain sequence and reconcile consumer receipts independently.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Transmission-based precautions through transport, transfer and discontinuation](references/pathways/transmission-precautions-and-transfer.json)
- [Emergency dispatch, prehospital disposition and receiving handover](references/pathways/prehospital-dispatch-and-handover.json)

## Example work

- **Admission.** reserve admission → confirm inbound movement → publish census change → reconcile census. Expected outcome: `reconciled`.
- **Bed conflict recovered.** record no capacity → reopen request → reserve transfer → confirm inbound movement → publish census change → reconcile census. Expected outcome: `reconciled`.

## Handoffs

- On `publish_census_change`, coordinate with `hl7-v2-integration`. Map the actual movement or correction to the agreed ADT trigger and acknowledgement mode. Preserve source event, sequence and replay identity.
- On `confirm_inbound_movement`, coordinate with `inpatient-management`. Apply the confirmed location and reconcile receiving team responsibility. An out-of-order move requires review and must not release another patient's bed.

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
