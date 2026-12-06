---
name: medication-administration
description: "Design, implement or audit medication administration in hospital software. Use for Administration records, medication administration record, or tasks such as verify, hold, administer."
---

# Medication Administration

Inspect the existing Administration model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Model one administration occurrence or infusion course. Validate time order, quantity, units, rates and device settings using approved order data and professionally verified device or bedside records. Resolve overlapping segments before deriving a total.
- Enforce a unique administration per occurrence from all devices and downtime imports. Unknown or unobserved administration requires reconciliation with supporting evidence.
- Treat verification and eligibility as server-derived, including a final check when signing. New clinical decisions and subsequent occurrences require current orders.
- Preserve who observed the actual event and who recorded it, including offline documentation and corrected event times. Never reconstruct missed doses from scheduling data.
- Claim the facility-issued occurrence identifier once across all recording devices, actors and records when recording an administration, infusion start, refusal, omission or cancellation. Later documentation, infusion segments and amendments retain the claimed identity. A subsequent clinically authorized occurrence uses its own identifier.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Medication reconciliation at admission, transfer and discharge](references/pathways/medication-reconciliation-at-transitions.json)
- [Longitudinal drug allergy and adverse reaction record](references/pathways/drug-allergy-and-adverse-reaction-record.json)
- [Inpatient antibiotic review through orders, administration and transfer](references/pathways/inpatient-antibiotic-stewardship-review.json)
- [Immunization eligibility, delivery, recall and adverse-event reporting](references/pathways/immunization-delivery-recall.json)
- [Systemic antineoplastic therapy from cycle authorization to toxicity follow-up](references/pathways/systemic-antineoplastic-treatment-cycle.json)

## Example work

- **Administered and documented.** verify → administer → record followup → close episode. Expected outcome: `closed`.
- **Held then refused.** verify → hold → document refusal → escalate omission → close episode. Expected outcome: `closed`.

## Handoffs

- On `document_refusal`, coordinate with `nursing-workflows`. Notify the current care owner of the refused occurrence using the local medication policy. Track acknowledgment and retain the original history.
- On `hold`, coordinate with `electronic-prescribing`. Notify the responsible prescribing team if order review is required. Distinguish a held occurrence from discontinuation of the order.
- On `append_correction`, coordinate with `clinical-audit-trails`. Audit the referenced original, amended record, approving actor and reason, and reconcile notifications.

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
