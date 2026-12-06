---
name: healthcare-data-security
description: "Design, implement or audit healthcare data security in hospital software. Use for SecurityControl records, incident coordination, or tasks such as open case, dismiss alert, activate continuity."
---

# Healthcare Data Security

Inspect the existing SecurityControl model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Classify assets and data, document trust boundaries, encrypt protected data in transit and at rest, isolate key access, and maintain tested, recoverable backups.
- Protect evidence collection and transfer with provenance, access controls and retention. Retain only a minimum necessary incident summary in general operational dashboards.
- Permit urgent containment alongside care continuity under the authorized response plan. Record both time lines, including decisions during disconnected operation.
- Review the status of all notification obligations before closure. Any continuing notice must have a separately tracked, accountable case and due date.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Contain and restore.** open case → activate continuity → contain incident → assess exposure → start restore → verify recovery → close case. Expected outcome: `closed`.
- **Failed restoration retested.** open case → activate continuity → contain incident → assess exposure → start restore → record restore failure → assess exposure → start restore → verify recovery → close case. Expected outcome: `closed`.

## Handoffs

- On `start_restore`, coordinate with `offline-hospital-deployment`. Coordinate the approved restoration procedure, record receipt and tested asset version, and keep clinical continuity active if restoration fails.
- On `open_case`, coordinate with `clinical-audit-trails`. Associate access-restricted evidence with its audit correlation. Escalate delayed audit delivery via the protected local spool.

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
