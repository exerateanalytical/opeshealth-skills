---
name: clinical-audit-trails
description: "Design, implement or audit clinical audit trails in hospital software. Use for AuditRecord records, delivery and integrity, or tasks such as capture event, append event, spool event."
---

# Clinical Audit Trails

Inspect the existing AuditRecord model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Record allowed and denied actions using minimum identifying data. Restrict clinical payloads, tokens, credentials and unbounded free text in audit events.
- Use append-only controls, an independently protected verifier and gap detection. Reconciliation appends explanatory records while retaining the original sequence.
- Prevent data loss on sink outage using a protected bounded spool and monitored capacity. Apply an approved downtime policy for each affected action and test it.
- Archival preserves provenance, retrieval, retention and legal hold. Keep export and access to audit evidence auditable through an independently protected path.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Child safeguarding concern, safe contact and interagency referral](references/pathways/child-safeguarding-and-safe-referral.json)

## Example work

- **Reviewed and retained.** capture event → append event → verify chain → review event → archive event. Expected outcome: `archived`.
- **Offline delivery and export.** capture event → spool event → flush spool → verify chain → review event → export evidence → archive event. Expected outcome: `archived`.

## Handoffs

- On `flag_gap`, coordinate with `healthcare-data-security`. Create a restricted incident for missing or unverifiable evidence. Confirm receipt by incident ID, preserve original evidence and reconcile gaps in a separate record.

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
