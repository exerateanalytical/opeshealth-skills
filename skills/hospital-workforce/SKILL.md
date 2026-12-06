---
name: hospital-workforce
description: "Design, implement or audit hospital workforce in hospital software. Use for StaffAssignment records, credential review, or tasks such as onboard, verify credential, authorize role."
---

# Hospital Workforce

Inspect the existing StaffAssignment model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Verify credentials with issuer or approved evidence before granting privileges. Evaluate expiry at assignment and clinical use. Preserve historical signatures after suspension.
- A change of role requires local approval and separate review of rota, payroll and access consequences.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Routine rotation and separation.** onboard → verify credential → authorize role → assign shift → complete shift → end assignment. Expected outcome: `ended`.
- **Credential lapses during duty.** onboard → verify credential → authorize role → assign shift → suspend privilege → assign cover → verify credential → authorize role. Expected outcome: `active`.

## Handoffs

- On `suspend_privilege`, coordinate with `healthcare-rbac`. Revoke affected privilege and stale sessions or cached decisions. Retry and alert on a missing acknowledgment. Scope other assignments individually.
- On `assign_cover`, coordinate with `nursing-workflows`. Route outstanding tasks to the replacement for acknowledgment. Preserve the outgoing worker and flag uncovered tasks to the supervisor.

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
