---
name: synthetic-patient-data
description: "Design, implement or audit synthetic patient data in hospital software. Use for SyntheticScenario records, cohort verification, or tasks such as define cohort, generate records, validate cohort."
---

# Synthetic Patient Data

Inspect the existing SyntheticScenario model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Create entirely fictitious identity, contact and narrative data. Disable email, SMS, claims and external clinical delivery at the destination.
- Pin seed, date, locale, configuration, software release and terminology version. Verify reproducibility by canonical output digest, excluding explicitly identified volatile run metadata.
- Cover attended and unattended visits, partial workups, conflicting identities, corrected results and medication refusal using synthetic events. Validate chronology and referential integrity at import.
- Load transactionally with a cohort-scoped idempotency key. Scope deletion to owned rows, verify dependent records, and preserve an audit receipt with counts.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Verified isolated cohort lifecycle.** define cohort → generate records → validate cohort → load fixture → reconcile import → remove fixture. Expected outcome: `removed`.
- **Chronology repair and regeneration.** define cohort → generate records → hold cohort → generate records → validate cohort → load fixture → reconcile import → remove fixture. Expected outcome: `removed`.

## Handoffs

- On `reconcile_import`, coordinate with `clinical-workflow-testing`. Provide cohort revision, deterministic identities and scenario coverage for each test run. Record the run's fixture acknowledgment and retain fixtures while referenced.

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
