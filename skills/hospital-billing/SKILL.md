---
name: hospital-billing
description: "Design, implement or audit hospital billing in hospital software. Use for Invoice records, invoice worklist, or tasks such as price charge, allocate payer, issue invoice."
---

# Hospital Billing

Inspect the existing Invoice model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Compute balances and currency precision from trusted ledger records. Accept a partial payment only below the previous balance and a settlement only for the exact previous balance.
- Emergency routing remains available during disputes, offline collection and refunds. Reconcile offline receipts by facility, device and receipt sequence.
- Restore a receivable only for a positive residual. Preserve a settled balance after a rejected dispute. Record any new debit in a separately identified adjustment.
- A physical movement, payment receipt or credit identifier is unique within its effect family, tenant and facility. Check this identity across records, actors and command keys in the same transaction as the ledger and downstream notification.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Partial then paid.** price charge → allocate payer → issue invoice → receive partial → settle invoice. Expected outcome: `settled`.
- **Disputed settled invoice credited.** price charge → allocate payer → issue invoice → settle invoice → raise dispute → approve credit. Expected outcome: `credited`.

## Handoffs

- On `settle_invoice`, coordinate with `hospital-accounting`. Publish a receipt allocation once. Accounting reconciles it by invoice and receipt identifiers and acknowledges the ledger posting; pending delivery remains visible.
- On `approve_credit`, coordinate with `hospital-accounting`. Accounting posts a linked reversal and acknowledges the credit identifier. A delayed acknowledgment leaves the credit pending reconciliation.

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
