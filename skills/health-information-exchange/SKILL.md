---
name: health-information-exchange
description: "Design, implement or audit health information exchange in hospital software. Use for ExchangeRequest records, identity hold queue, or tasks such as request exchange, hold identity, match subject."
---

# Health Information Exchange

Inspect the existing ExchangeRequest model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Establish reciprocal participant trust and verify identity in both the requesting and receiving context. Minimize the package to the authorized data classes.
- Reevaluate authorization on every new disclosure, including retry after confirmed absence. For queued transmissions fence the actual send against revocation according to the approved exchange agreement.
- Record effective revocation and stop subsequent disclosures. Historical disclosures remain auditable. Handle recipient notification under the agreement.
- Model sent, received, accepted, treated and closed separately in the relevant downstream clinical workflow. A transport receipt records receipt only.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Example work

- **Verified delivery and receipt.** request exchange → match subject → authorize scope → commit disclosure → accept receipt. Expected outcome: `receipt_recorded`.
- **Revocation between authorization and release.** request exchange → match subject → authorize scope → deny exchange. Expected outcome: `denied`.

## Handoffs

- On `hold_identity`, coordinate with `master-patient-index`. Ask an identity steward to resolve the scoped patient candidate. Correlate the adjudication or continue the hold. Never send data while the match is unresolved.
- On `commit_disclosure`, coordinate with `clinical-audit-trails`. Record participant, subject reference, purpose, authority, released revision and decision time. Acknowledge by delivery key and replay only a missing audit event.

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
