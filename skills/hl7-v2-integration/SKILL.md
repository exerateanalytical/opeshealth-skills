---
name: hl7-v2-integration
description: "Design, implement or audit hl7 v2 integration in hospital software. Use for HL7Message records, quarantine desk, or tasks such as receive message, accept to inbox, quarantine message."
---

# HL7 v2 Integration

Inspect the existing HL7Message model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Keep original-mode and enhanced-mode acknowledgments separate. In enhanced mode distinguish commit acceptance from application outcomes and honor the negotiated ACK conditions.
- Use transactional intake and the partner-specific duplicate key. When the control ID repeats with different content, quarantine both references for review. A matching duplicate may reuse only the recorded stage-appropriate outcome.
- For an applied event with a failed ACK delivery, retransmit the acknowledgment without applying the clinical event again. Apply mapping corrections via a linked replay with owner approval.
- Configure inbound message size, supported character sets, escape handling, sender identities and routing against partner fixtures before enabling an interface.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Enhanced acknowledgment after durable intake.** receive message → accept to inbox → apply business event → settle ack. Expected outcome: `confirmed`.
- **Acknowledgment transmission outage.** receive message → accept to inbox → apply business event → record ack outage → resend ack. Expected outcome: `confirmed`.

## Handoffs

- On `apply_business_event`, coordinate with `admission-discharge-transfer`. For an ADT interface, dispatch the mapped event by facility and encounter. Record application acceptance separately from transport ACK, quarantine inconsistent movement, and reconcile before replay.
- On `reject_message`, coordinate with `clinical-audit-trails`. Persist the rejection reason, sender scope and correlation key. Reconcile missing audit receipts independently of the clinical message.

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
