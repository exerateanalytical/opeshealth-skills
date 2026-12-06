---
name: healthcare-rbac
description: "Design, implement or audit healthcare rbac in hospital software. Use for PermissionGrant records, grant and privilege review, or tasks such as request grant, approve grant, deny grant."
---

# Healthcare RBAC

Inspect the existing PermissionGrant model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Bind requester, principal and approver identifiers to server-side records. Require an independent approving identity distinct from the beneficiary and request author.
- Recheck scope, credential, purpose and grant expiry at every protected endpoint. Apply equivalent authorization to search, export, bulk actions and backgrounds jobs.
- Emergency access is available only through an approved mechanism with limited scope, explicit expiry and auditable reason. Expiry and revocation must take effect even when review is pending.
- Enforce immediately at authoritative decision points. Revoke tokens or use short-lived credentials and versioned policy checks as appropriate, and reconcile stale downstream grants.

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
- [Survivor-centred clinical care, optional forensic services and safe follow-up](references/pathways/sexual-violence-care-and-forensic-continuity.json)

## Example work

- **Approved scoped grant expires.** request grant → approve grant → activate grant → expire access. Expected outcome: `expired`.
- **Denied grant.** request grant → deny grant. Expected outcome: `denied`.

## Handoffs

- On `approve_grant`, coordinate with `hospital-workforce`. Bind privilege verification to the staff credential revision. Invalidate or restrict grants when tenure or privilege changes and reconcile missed notifications.
- On `activate_emergency_access`, coordinate with `clinical-audit-trails`. Write an urgent review task and access audit with reason and expiry. Preserve the independent review obligation past grant expiry and retry missed notifications.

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
