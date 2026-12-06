---
name: surgical-theatre
description: "Design, implement or audit surgical theatre in hospital software. Use for ProcedureCase records, theatre list, or tasks such as schedule case, start urgent case, receive case."
---

# Surgical Theatre

Inspect the existing ProcedureCase model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Check patient, site, procedure and consent under the facility-approved theatre policy. Record evidence and authorized exception separately; an urgency flag alone supplies no consent.
- Document counts, specimens, equipment concerns and clinical follow-up at sign-out. A receiving signature does not close related safety incidents.
- When the checklist system is offline, preserve actual care and contemporaneous paper evidence. Reconcile later without backdating an electronic attestation.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Anaesthetic assessment, monitored recovery and onward transfer](references/pathways/anaesthesia-and-post-anaesthetic-recovery.json)
- [Donor referral, independent authorization and traceable disposition](references/pathways/organ-donation-coordination.json)
- [Transplant candidacy, offer verification, surgery and lifelong follow-up](references/pathways/transplant-recipient-continuity.json)

## Example work

- **Safety hold resolved.** schedule case → receive case → hold case → resolve hold → confirm sign in → complete time out → record procedure → record sign out → accept recovery. Expected outcome: `recovered`.
- **Urgent case still verified.** start urgent case → confirm sign in → complete time out → record procedure → record sign out → accept recovery. Expected outcome: `recovered`.

## Handoffs

- On `record_sign_out`, coordinate with `nursing-workflows`. Assign postoperative tasks with accountable receiving team. Reconcile count or specimen discrepancy tasks independently from patient handover.
- On `accept_recovery`, coordinate with `inpatient-management`. Update care ownership after actual transfer to recovery. Keep the clinical episode open if onward bed movement is pending.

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
