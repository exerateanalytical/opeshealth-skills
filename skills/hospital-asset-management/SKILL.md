---
name: hospital-asset-management
description: "Design, implement or audit hospital asset management in hospital software. Use for Asset records, asset register, or tasks such as register asset, commission, relocate."
---

# Hospital Asset Management

Inspect the existing Asset model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Preserve serial identifiers and service history across transfers. Link preventive schedules and overdue work to the asset.
- Make the unavailable flag visible to scheduling. Require an authorized release after work, with testing appropriate to that device.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Fault and failed verification.** register asset → commission → remove from service → record repair → fail test → record repair → pass test. Expected outcome: `available`.
- **Retire unserviceable unit.** register asset → commission → remove from service → retire asset. Expected outcome: `retired`.

## Handoffs

- On `remove_from_service`, coordinate with `hospital-quality-management`. Notify quality if the equipment fault is incident-related. Keep the device unavailable until engineering signs handback.
- On `retire_asset`, coordinate with `hospital-accounting`. Send asset identifier and approved retirement; reconcile fixed-asset register and ledger with the disposal receipt.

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
