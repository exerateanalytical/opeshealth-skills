---
name: hospital-quality-management
description: "Design, implement or audit hospital quality management in hospital software. Use for Incident records, incident intake, or tasks such as report incident, classify, start investigation."
---

# Hospital Quality Management

Inspect the existing Incident model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Immediate patient care and urgent notifications proceed independently of incident classification. Restrict narratives and reporter identities by purpose.
- Separate implementation from effectiveness verification. Reopen with a traceable rationale, retain the original closure and assign a new review owner.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Healthcare-associated infection surveillance, validation and feedback](references/pathways/healthcare-associated-infection-surveillance.json)
- [Outbreak signal verification, incident coordination and closure](references/pathways/public-health-outbreak-investigation.json)

## Example work

- **Independent verification.** report incident → classify → start investigation → propose action → authorize action → submit evidence → confirm effective. Expected outcome: `closed`.
- **Rework an ineffective change.** report incident → classify → start investigation → propose action → authorize action → submit evidence → reopen case → start investigation → propose action → authorize action → submit evidence → confirm effective. Expected outcome: `closed`.

## Handoffs

- On `classify`, coordinate with `hospital-asset-management`. When equipment is implicated route its identifier to engineering for immediate assessment, then track receipt without exposing the confidential narrative.
- On `confirm_effective`, coordinate with `clinical-audit-trails`. Append the closure decision and reviewer reference. Reconcile a missing audit receipt without recreating the incident.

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
