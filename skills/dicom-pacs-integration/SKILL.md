---
name: dicom-pacs-integration
description: "Design, implement or audit dicom pacs integration in hospital software. Use for ImagingStudy records, ingest and commitment monitor, or tasks such as match order, hold unmatched, stage instance."
---

# DICOM PACS Integration

Inspect the existing ImagingStudy model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- A different file digest can represent an alternate transfer syntax. Preserve both inputs and compare semantic content under the documented reconciliation policy before classifying a conflict.
- Reject cross-patient or cross-study collisions until resolved. Never overwrite the retained object. Deduplicate a byte-identical replay within its verified scope without duplicating commitment work.
- An accepted storage request is distinct from a positive storage commitment for every referenced SOP instance. Track mixed success per instance, verify retrieval, and require the configured retention policy before source cleanup.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Storage commitment and retrieval.** match order → stage instance → request commitment → confirm commitment → verify retrieval. Expected outcome: `reconciled`.
- **UID conflict reviewed and rejected.** match order → stage instance → quarantine conflict → reject instance. Expected outcome: `rejected`.

## Handoffs

- On `verify_retrieval`, coordinate with `radiology-information-system`. Report study and instance availability to the modality worklist. Reconcile missing instances against acquisition evidence.
- On `approve_resolution`, coordinate with `clinical-audit-trails`. Record reviewer, decision and affected identifiers. Audit retries by correlation identifier and preserve the original representations.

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
