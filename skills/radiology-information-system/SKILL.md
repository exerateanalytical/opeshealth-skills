---
name: radiology-information-system
description: "Design, implement or audit radiology information system in hospital software. Use for ImagingOrder records, imaging schedule, or tasks such as schedule exam, hold exam, clear screening."
---

# Radiology Information System

Inspect the existing ImagingOrder model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Clinical acquisition clearance is derived from the applicable modality protocol and patient assessment. The requester cannot grant clearance by setting a flag.
- Retain original images, signed reports and outstanding urgent notifications when correcting patient linkage or adding a report version.
- Late addenda open a linked review episode. Partial exams carry a documented limitation. Additional acquisition requires an appropriate professional decision.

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
- [Organised screening from offer to diagnostic or programme disposition](references/pathways/preventive-screening-resolution.json)

## Example work

- **Routine signed report.** schedule exam → clear screening → acquire study → sign routine → close report. Expected outcome: `closed`.
- **Held exam with additional acquisition and urgent call.** schedule exam → hold exam → schedule exam → clear screening → acquire study → request additional images → acquire study → sign urgent → record call attempt → confirm call → close report. Expected outcome: `closed`.

## Handoffs

- On `acquire_study`, coordinate with `dicom-pacs-integration`. Match study to the actual order and reconcile missing series before considering acquisition complete.
- On `sign_urgent`, coordinate with `outpatient-encounter`. Send the versioned report and create an owned notification task. Retain pending work until receipt by a responsible clinician.
- On `request_addendum`, coordinate with `clinical-documentation`. Flag that a linked addendum is being prepared. Deliver the new signed version to prior recipients with its correction reason.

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
