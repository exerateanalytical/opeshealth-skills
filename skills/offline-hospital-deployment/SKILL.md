---
name: offline-hospital-deployment
description: "Design, implement or audit offline hospital deployment in hospital software. Use for Deployment records, offline release console, or tasks such as verify media, reject media, prove recovery."
---

# Offline Hospital Deployment

Inspect the existing Deployment model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Inventory local DNS, time, identity, keys, storage, power, peripherals and backups. Test clinical entry points with WAN disconnected and avoid requiring external activation for established care.
- Rehearse restore on an isolated target. Protect current writes and downtime records before choosing rollback or forward recovery. Record version-specific limits of destructive migrations.
- Serialize migration attempts by facility and deployment ID. Resume only from a recorded checkpoint after crash or restart, checking database state before repeating operations.
- Verify order/result continuity and deduplicate buffered messages after service restoration. Have the facility service owner accept the recovered build against recorded recovery and data-loss objectives.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Planned offline upgrade.** verify media → prove recovery → apply migration → pass local checks → accept release. Expected outcome: `accepted`.
- **Partial migration and validated recovery.** verify media → prove recovery → record partial migration → restore checkpoint → verify restored site. Expected outcome: `recovered`.

## Handoffs

- On `pass_local_checks`, coordinate with `clinical-workflow-testing`. Request independent essential-workflow review on the exact installed build, record acknowledgment and preserve any unresolved downtime case for reconciliation.
- On `reject_media`, coordinate with `healthcare-data-security`. Quarantine the candidate and deliver the integrity event with the bundle revision. Reconcile any missed alert without retrying the rejected installation.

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
