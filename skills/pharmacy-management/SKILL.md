---
name: pharmacy-management
description: "Design, implement or audit pharmacy management in hospital software. Use for Dispense records, dispense verification and lot selection, or tasks such as review order, hold order, dispense partial. Use for dispensing, partial fills, pharmacy pickup and uncollected medicines."
---

# Pharmacy Management

Inspect the existing Dispense model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Stock availability, lot status and outstanding authorization must be read from authoritative records within the issue transaction. Ignore client assertions for these fields.
- Record pickup of each partial issue against its own scoped issue ID, quantity, unit, recipient-verification evidence, actual handover time and unique receipt. Supply status and stock stay as recorded when the receipt arrives. A hold, cancellation or final pickup still permits a missing partial receipt to arrive. On a version conflict, refresh and reconcile the original command before retrying. No pickup is inferred from historical issue rows. The final pickup references the issue that exhausted the balance.
- Use exact decimal arithmetic in a common validated unit. Update stock, cumulative supplies and outbox atomically; reject parallel overfill and replay a duplicate issue without additional movement.
- Request a reviewed order amendment for substitutions outside approved scope. A returned or recalled item follows a linked quarantine or credit movement preserving the issue history.
- This episode models one order line, with one lot per issue. Use separate traced issue lines for multiple lots and retain cumulative authority across them.
- Import the approved order line, its signed version, product, single stock unit and authorized total through a trusted order-feed adapter. A reviewed amendment names the current predecessor and carries forward previous issues. Quarantine product or unit changes for a replacement-line reconciliation. Retain the original issuance identifiers.
- The synthetic reference adapter seeds order and lot balances independently of commands. Each issue compares the displayed balances to these records under the transaction lock, updates the two authoritative remaining amounts, records the unique supply and enqueues the inventory handoff atomically.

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

- [Medication reconciliation at admission, transfer and discharge](references/pathways/medication-reconciliation-at-transitions.json)
- [Longitudinal drug allergy and adverse reaction record](references/pathways/drug-allergy-and-adverse-reaction-record.json)
- [Inpatient antibiotic review through orders, administration and transfer](references/pathways/inpatient-antibiotic-stewardship-review.json)
- [Systemic antineoplastic therapy from cycle authorization to toxicity follow-up](references/pathways/systemic-antineoplastic-treatment-cycle.json)
- [HIV programme linkage, retention and transfer](references/pathways/hiv-programme-continuity.json)
- [Transplant candidacy, offer verification, surgery and lifelong follow-up](references/pathways/transplant-recipient-continuity.json)

## Example work

- **Complete supply.** review order → dispense balance → record pickup. Expected outcome: `completed`.
- **Shortage, partial fill and balance.** hold order → review order → dispense partial → review order → dispense balance → record pickup. Expected outcome: `completed`.

## Handoffs

- On `dispense_partial`, coordinate with `hospital-inventory`. Post only the quantity actually issued under the unique issue ID. Retain delivered and outstanding balances separately across retries.
- On `dispense_balance`, coordinate with `hospital-inventory`. Atomically persist the final movement or durably enqueue it under the inventory ownership design. Reconcile by issue ID.
- On `cancel_remainder`, coordinate with `electronic-prescribing`. Notify the prescriber which amount remains unfilled. Preserve earlier supplies and tie any replacement order to the original.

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
