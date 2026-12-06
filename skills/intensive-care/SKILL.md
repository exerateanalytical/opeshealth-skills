---
name: intensive-care
description: "Design, implement or audit intensive care in hospital software. Use for ICUEpisode records, monitoring timeline, or tasks such as accept referral, decline referral, activate monitoring."
---

# Intensive Care

Inspect the existing ICUEpisode model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Never synthesize missing bedside values. Preserve device time, measurement time, ingestion time, patient binding and units; quarantine observations with uncertain attribution.
- Alarm settings and response intervals belong to approved devices, clinical protocols and accountable staff. A feed or UI is not independently validated as a bedside alarm.
- Where the state describes electronic monitoring availability, bedside care continues independently. Late/out-of-order readings may add history but must never replace the latest reading by receipt time alone.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Acute deterioration, rapid response and reassessment on the ward](references/pathways/ward-deterioration-and-rapid-response.json)
- [Anaesthetic assessment, monitored recovery and onward transfer](references/pathways/anaesthesia-and-post-anaesthetic-recovery.json)
- [Small or sick newborn admission, neonatal-unit care and transition](references/pathways/small-sick-newborn-unit.json)
- [Dialysis prescription, delivered treatment and missed-session follow-up](references/pathways/dialysis-prescription-session-and-handover.json)
- [Donor referral, independent authorization and traceable disposition](references/pathways/organ-donation-coordination.json)

## Example work

- **Monitoring outage and restoration.** accept referral → activate monitoring → report interruption → record fallback → verify restoration → review course → initiate handover → receive handover. Expected outcome: `handed_over`.
- **Transfer deferred and resumed.** accept referral → activate monitoring → initiate handover → defer transfer → activate monitoring → initiate handover → receive handover. Expected outcome: `handed_over`.

## Handoffs

- On `report_interruption`, coordinate with `nursing-workflows`. Create an accountable task for the approved fallback monitoring method. Prompt human contact if the electronic route is unavailable.
- On `receive_handover`, coordinate with `inpatient-management`. Confirm transfer of clinical responsibility and reconcile location with ADT. Retain the ICU episode and observation provenance.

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
