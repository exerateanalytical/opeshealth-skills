---
name: clinical-ui-ux
description: "Design, implement or audit clinical ui ux in hospital software. Use for ClinicalScreen records, task walkthrough, or tasks such as scope task, prepare candidate, record accessibility."
---

# Clinical UI UX

Inspect the existing ClinicalScreen model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Use the existing design tokens and approved Lucide icons. Render priority, held, signed and corrected status with text or another redundant cue.
- On each patient switch invalidate stale requests and clear wrong-patient drafts and detail panes safely. Confirm patient context again for clinically consequential writes.
- Test equal-name synthetic patients, loading, offline, stale, empty, denied and error states. Preserve drafts according to the facility's privacy controls. Announce changing queue results without stealing focus.
- Exercise the shortest workflows with clinicians using keyboard, touch and zoom. Count task errors and record exactly which routes and states were reviewed.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Keyboard and clinical review both pass.** scope task → prepare candidate → record accessibility → accept task. Expected outcome: `reviewed`.
- **Wrong-context finding goes through rework.** scope task → prepare candidate → record accessibility → open finding → submit revision → record accessibility → accept task. Expected outcome: `reviewed`.

## Handoffs

- On `open_finding`, coordinate with `clinical-workflow-testing`. Queue the affected screen revision and failing steps for regression. Require a linked rerun on the fixed build and reconcile unacknowledged assignments.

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
