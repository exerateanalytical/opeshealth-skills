---
name: electronic-prescribing
description: "Design, implement or audit electronic prescribing in hospital software. Use for Prescription records, prescription editor, or tasks such as draft regimen, flag review, clear review. Use for prescribing during a consultation and routing the signed order to pharmacy."
---

# Electronic Prescribing

Inspect the existing Prescription model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Source the regimen and terminology from the approved local formulary. Support explicit unknown allergy information and document safety decisions without inventing defaults.
- Invalidate stale safety reviews when regimen, patient context or material allergy data changes. Validate signer scope and review version transactionally at signing.
- Replacement requires a distinct signed order. Reconcile cancellation and original supplies before presenting final status. A pharmacy acceptance does not indicate dispensing or administration.
- For untransmitted signed orders, withdrawal confirmation records verified absence of downstream delivery. For transmitted versions require receipt by the destination or documented reconciliation.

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

## Example work

- **Review then full supply.** draft regimen → clear review → sign → transmit → confirm delivery → reconcile completed. Expected outcome: `fulfilled`.
- **Clarification and signed replacement.** draft regimen → flag review → draft regimen → clear review → sign → transmit → confirm delivery → request withdrawal → confirm replacement. Expected outcome: `superseded`.

## Handoffs

- On `transmit`, coordinate with `pharmacy-management`. Deduplicate transmission by signed version. A transport receipt records receipt while fill status remains separate.
- On `request_withdrawal`, coordinate with `pharmacy-management`. Queue cancellation immediately, stop new local supply where authorized and reconcile any prior or in-flight fills until confirmed.
- On `confirm_replacement`, coordinate with `clinical-audit-trails`. Link original and replacement prescriptions, approval and downstream confirmation without deleting the original.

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
