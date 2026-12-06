---
name: patient-discharge
description: "Design, implement or audit patient discharge in hospital software. Use for DischargeSummary records, clinical discharge review, or tasks such as propose discharge, reconcile medication list, coordinate followup."
---

# Patient Discharge

Inspect the existing DischargeSummary model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- A signed summary, physical departure, financial settlement and bed turnover represent independent facts with separate owners. Settlement cannot fabricate or delay a clinical disposition.
- Reconcile actual medicine instructions and follow-up owner using locally approved content. Keep pending results tasks active after the visit closes.
- Handle unplanned departure, refusal or inability to receive instructions and transfer distinctly.
- Use a locally authorized verifying professional. Recording a verified death, certification of cause, custody transfer, notifications and physical bed release are distinct responsibilities. Never infer death from inactivity or an absent patient.
- After authorization, a readiness change emits a signed withdrawal for clinical documentation and ADT. A drafted readiness change is local. Confirm the withdrawal references the current signed version before distributing it.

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
- [Expected diagnostic result through clinical follow-up across a change of care](references/pathways/diagnostic-order-to-followup.json)
- [Inpatient antibiotic review through orders, administration and transfer](references/pathways/inpatient-antibiotic-stewardship-review.json)
- [Mental-health crisis handover and continuity after the encounter](references/pathways/mental-health-crisis-continuity.json)
- [Palliative and home-care plan through delivered care and escalation](references/pathways/home-palliative-continuity.json)
- [Rehabilitation goals, delivered interventions and functional reassessment](references/pathways/rehabilitation-functional-review.json)
- [Anaesthetic assessment, monitored recovery and onward transfer](references/pathways/anaesthesia-and-post-anaesthetic-recovery.json)
- [Small or sick newborn admission, neonatal-unit care and transition](references/pathways/small-sick-newborn-unit.json)
- [Postnatal maternal and newborn care with independent destinations](references/pathways/postnatal-dyad-and-separate-dispositions.json)
- [Clinical nutrition from screening through delivered support and reassessment](references/pathways/clinical-nutrition-delivery.json)
- [Wound identification, pressure-injury prevention and healing review](references/pathways/wound-and-pressure-injury-care.json)
- [Transplant candidacy, offer verification, surgery and lifelong follow-up](references/pathways/transplant-recipient-continuity.json)

## Example work

- **Planned discharge.** propose discharge → reconcile medication list → coordinate followup → authorize discharge → document instructions → confirm departure. Expected outcome: `departed`.
- **Readiness withdrawn after signature.** propose discharge → reconcile medication list → coordinate followup → authorize discharge → withdraw signed discharge → propose discharge → reconcile medication list → coordinate followup → authorize discharge → document instructions → confirm departure. Expected outcome: `departed`.

## Handoffs

- On `confirm_departure`, coordinate with `admission-discharge-transfer`. Record actual physical departure and release only this encounter's occupied location. Reconcile duplicate, lost and late updates with the census.
- On `document_unplanned_departure`, coordinate with `admission-discharge-transfer`. Reconcile actual location from the documented departure. Preserve ongoing results and outreach responsibilities separately.
- On `authorize_discharge`, coordinate with `clinical-documentation`. Publish the signed summary version to authorized recipients. Withdrawal triggers an amendment and downstream correction task.
- On `verify_death`, coordinate with `clinical-documentation`. File the signed verification with the correct encounter. Certification of cause and notifications follow local authority. Reconcile any rejected identity link before release to downstream parties.
- On `withdraw_signed_discharge`, coordinate with `clinical-documentation`. Append and distribute the withdrawal against the exact signed summary revision. Track each previously authorized recipient and retain failed delivery for reconciliation.
- On `withdraw_signed_discharge`, coordinate with `admission-discharge-transfer`. Cancel any planned departure attributed to this summary. Keep the occupied bed and require separate verified physical movement to change the census.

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
