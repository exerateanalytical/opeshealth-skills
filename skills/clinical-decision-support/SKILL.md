---
name: clinical-decision-support
description: "Design, implement or audit clinical decision support in hospital software. Use for ClinicalRule records, knowledge authoring, or tasks such as author, record failure, verify."
---

# Clinical Decision Support

Inspect the existing ClinicalRule model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- This lifecycle governs publication. Runtime decision support requires a separately tested input contract; record missing or stale data and distinguish unavailable analysis from a true negative.
- Require separate author and accountable clinical reviewer; verify identities from authenticated evidence and compare the approved digest at activation. Never accept a client-provided verification flag alone.
- A recommendation is displayed for clinician review. Capture override reasons under local policy and preserve evidence and rule version without independently initiating treatment.
- Suspension invalidates cached versions across interfaces. Publish fixes as new versions; restore only a tested and still-approved version. Escalate delayed clinical notification independently of a background job.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Independent approval and suspension.** author → verify → approve → activate → review monitoring → suspend → retire. Expected outcome: `retired`.
- **Verification fails then rework.** author → record failure → author → verify → request revision → author → verify → approve → activate → retire. Expected outcome: `retired`.

## Handoffs

- On `activate`, coordinate with `electronic-prescribing`. Publish only the authorized scope and immutable version. Require deployment receipt and surface unavailable analysis to a clinician.
- On `suspend`, coordinate with `clinical-audit-trails`. Record the withdrawal evidence, notify consuming systems and reconcile their disablement receipts.
- On `author`, coordinate with `clinical-terminology`. Resolve versioned code dependencies before testing. Retain failure when the required licensed release is missing.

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
