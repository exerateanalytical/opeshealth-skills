---
name: clinical-terminology
description: "Design, implement or audit clinical terminology in hospital software. Use for CodeSystemVersion records, source and licensing registry, or tasks such as authorize import, stage snapshot, append page."
---

# Clinical Terminology

Inspect the existing CodeSystemVersion model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Store the source coding system and version explicitly for each selectable code. A hierarchy-only grouping node may be retained without a code. Quarantine selectable entries whose source cannot be resolved; never substitute LOINC for a missing system.
- Keep WHO ICD-10, ICD-10-CM, LOINC and SNOMED CT editions as distinct identified systems. Record cross-maps, relationship and authority separately from original coding.
- Preserve expansion metadata, parameters, pagination, recursive hierarchy, inactive/abstract concepts and designations, including language/use. Offset pagination may be unsuitable for a hierarchical expansion: require a reproducible combination supported by the source.
- Stage a complete snapshot before atomically publishing. Check page sequence and content digest, reject mixed versions or conflicting retries and keep the prior snapshot available after failed imports.
- Removing an option from future entry changes versioned selectability without rewriting archived patient coding. Apply the actual license and local review to exports.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Complete multi-page expansion.** authorize import → stage snapshot → append page → append page → validate snapshot → publish snapshot → deprecate selectability → withdraw. Expected outcome: `retired`.
- **Quarantined mixed snapshot restarted.** authorize import → stage snapshot → append page → quarantine → authorize import → stage snapshot → append page → validate snapshot → publish snapshot → withdraw. Expected outcome: `retired`.

## Handoffs

- On `publish_snapshot`, coordinate with `fhir-interoperability`. Expose immutable published terminology versions and expansion metadata. Reconcile consumers by canonical, version and digest before activating.
- On `withdraw`, coordinate with `clinical-decision-support`. Identify rules pinned to the release, notify their owners and retain historical resolution subject to license. Record replacement review and receipts.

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
