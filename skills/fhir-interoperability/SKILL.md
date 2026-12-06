---
name: fhir-interoperability
description: "Design, implement or audit fhir interoperability in hospital software. Use for FHIRExchange records, partner and payload, or tasks such as bind partner, validate payload, reject payload."
---

# FHIR Interoperability

Inspect the existing FHIRExchange model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Pin the FHIR release, implementation guide and terminology versions. Discover support for the chosen interaction and conditional behavior before enabling it.
- Record HTTP status, resource identity, ETag and OperationOutcome when supplied. For transactions inspect the bundle response and correlate each entry.
- Derive release and reconciliation guards from system evidence. Conditional create and version-aware update require server support and identity criteria that match the target resource.
- A lost response leaves the operation uncertain. Resolve by partner identity and logical request key before a second write. Retain evidence in the restricted exchange store.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Single verified write.** bind partner → validate payload → deliver request → confirm response. Expected outcome: `confirmed`.
- **Lost response with a committed remote record.** bind partner → validate payload → deliver request → mark uncertain → confirm by lookup. Expected outcome: `confirmed`.

## Handoffs

- On `confirm_response`, coordinate with `health-information-exchange`. Return the correlated remote interaction outcome to the exchange owner. Retry the delivery receipt independently and reconcile with the originating request key.
- On `mark_uncertain`, coordinate with `clinical-audit-trails`. Capture uncertainty and correlation without copying clinical payloads into general logs. Retry an unacknowledged audit delivery from the outbox.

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
