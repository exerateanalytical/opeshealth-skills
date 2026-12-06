---
name: hospital-inventory
description: "Design, implement or audit hospital inventory in hospital software. Use for StockMovement records, receiving and issues, or tasks such as receive lot, release lot, issue partial."
---

# Hospital Inventory

Inspect the existing StockMovement model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Compute available stock per facility, item, base unit, lot and location; reserve and move it atomically. Include physical count and approved discrepancy adjustment in the location ledger.
- Check recall status, expiry, quarantine and prior reservations at issue time. Maintain movement provenance and unit conversion history. A released hold requires a documented inspection.
- A physical movement, payment receipt or credit identifier is unique within its effect family, tenant and facility. Check this identity across records, actors and command keys in the same transaction as the ledger and downstream notification.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Two issues deplete a lot.** receive lot → release lot → issue partial → issue balance. Expected outcome: `depleted`.
- **Recall and dispose.** receive lot → release lot → quarantine → dispose lot. Expected outcome: `disposed`.

## Handoffs

- On `quarantine`, coordinate with `pharmacy-management`. Send affected lot and location to dispensing. Track acknowledgment at each destination, block issue locally and chase outstanding acknowledgments.
- On `dispose_lot`, coordinate with `hospital-accounting`. Post the approved write-off movement once; match the resulting journal or keep the movement pending financial reconciliation.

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
