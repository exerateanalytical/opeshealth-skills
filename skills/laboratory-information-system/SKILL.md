---
name: laboratory-information-system
description: "Design, implement or audit laboratory information system in hospital software. Use for LabOrder records, specimen collection, or tasks such as collect, reject, recollect."
---

# Laboratory Information System

Inspect the existing LabOrder model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Preserve each rejected specimen and its reason. A replacement receives a new identity and collection time.
- Validate units, method, reportable ranges and critical-result rules against the laboratory's approved version. Failed quality control prevents affected analytes from release.
- Track outstanding critical communications by report version even while an amendment is being prepared. A transport receipt alone cannot close this task.
- Treat this chart as one report episode. A correction to a closed episode starts a linked amendment episode retaining the original signature, notifications and result values.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Expected diagnostic result through clinical follow-up across a change of care](references/pathways/diagnostic-order-to-followup.json)
- [Transmission-based precautions through transport, transfer and discontinuation](references/pathways/transmission-precautions-and-transfer.json)
- [Healthcare-associated infection surveillance, validation and feedback](references/pathways/healthcare-associated-infection-surveillance.json)
- [Inpatient antibiotic review through orders, administration and transfer](references/pathways/inpatient-antibiotic-stewardship-review.json)
- [Organised screening from offer to diagnostic or programme disposition](references/pathways/preventive-screening-resolution.json)
- [Antenatal enrolment, time-bound investigations and pregnancy disposition](references/pathways/antenatal-programme-to-birth-handover.json)
- [HIV programme linkage, retention and transfer](references/pathways/hiv-programme-continuity.json)
- [Tuberculosis evaluation, programme handover and outcome reconciliation](references/pathways/tb-programme-continuity.json)
- [Outbreak signal verification, incident coordination and closure](references/pathways/public-health-outbreak-investigation.json)

## Example work

- **Routine result to ordering team.** collect → accession → record observations → release routine → close. Expected outcome: `closed`.
- **Recollection followed by critical result acknowledgment.** collect → reject → recollect → accession → record observations → release critical → retry contact → acknowledge critical → close. Expected outcome: `closed`.

## Handoffs

- On `release_routine`, coordinate with `outpatient-encounter`. Deliver the signed result with order and report version. Reconcile failed deliveries against the results inbox.
- On `release_critical`, coordinate with `clinical-documentation`. Create an owned communication task and record recipient acknowledgment. Reassign overdue work under laboratory policy.
- On `amend_report`, coordinate with `clinical-documentation`. Flag the superseded version and keep it retrievable. Repeat delivery and notification for the replacement as required.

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
