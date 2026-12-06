---
name: clinical-referrals
description: "Design, implement or audit clinical referrals in hospital software. Use for Referral records, author and track referrals, or tasks such as authorize request, dispatch, retry transport."
---

# Clinical Referrals

Inspect the existing Referral model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Reevaluate purpose, participant authority, legal basis and minimum necessary records at each disclosure. A prior consent version alone is insufficient.
- On cancellation after transmission, notify every affected recipient and track acknowledgement. Supersede stale deliveries and retain any visit that has actually taken place.
- Set local follow-up deadlines with accountable queues. An outcome that reports no treatment still requires review; absence of a report must never be inferred as treatment.
- Resolve no-show against the actual booked appointment and close the loop only against the outcome the receiving team sent. Receipt, clinical acceptance, attendance and reviewed feedback are distinct evidence.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Nonattendance rebooked and outcome reviewed.** authorize request → dispatch → confirm receipt → accept request → book visit → record no show → book visit → record attendance → send outcome → close loop. Expected outcome: `completed`.
- **Rejected then rerouted.** authorize request → dispatch → retry transport → confirm receipt → decline request → reroute → dispatch → confirm receipt → accept request → record attendance → send outcome → close loop. Expected outcome: `completed`.

## Handoffs

- On `dispatch`, coordinate with `health-information-exchange`. Authorize and deliver the minimum necessary referral payload. Correlate delivery receipts, detect duplicate transmission and reconcile scope revocation before any retry.
- On `record_attendance`, coordinate with `outpatient-encounter`. Link the actual consultation at the receiving facility. Return a versioned clinical outcome when authorized.
- On `send_outcome`, coordinate with `clinical-documentation`. Forward the specific signed outcome version to the authorized referrer. Reconcile repeated sends and notify of later corrected outcomes.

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
