---
name: blood-bank-management
description: "Design, implement or audit blood bank management in hospital software. Use for BloodUnit records, specimen and component custody, or tasks such as verify request, hold unit, reserve compatible."
---

# Blood Bank Management

Inspect the existing BloodUnit model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Do not encode blood-group compatibility, testing protocols or release criteria from this package. Link local transfusion service approvals and signed decisions.
- Urgent access may use an approved provisional patient identifier. A known identity mismatch, recalled unit or undocumented authorization cannot be cleared by setting an emergency flag.
- Emergency release before a specimen is available uses the separate authorized specimen-deferred flow. Preserve recipient linkage and a named follow-up task through the bedside outcome, return, adverse-event investigation and closure.
- Reconcile component/division identifiers, custody and final fate. Each return stays quarantined pending an explicit suitability decision. Maintain a separately reopenable haemovigilance case for late reactions and recalls.
- Reserve each custody issue identifier once across routine, emergency and specimen-deferred routes. Check component availability independently in the authoritative blood inventory at release to prevent a second active custody issue for the same unit under a new identifier.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

## Example work

- **Routine issue and traced outcome.** verify request → reserve compatible → issue routine → record transfusion → confirm disposition. Expected outcome: `traced`.
- **Emergency release and reaction investigation.** verify request → issue emergency → report reaction → reconcile reaction. Expected outcome: `traced`.

## Handoffs

- On `issue_routine`, coordinate with `nursing-workflows`. Track custody to the named receiving team; request final disposition and reconcile issued units without a documented outcome.
- On `issue_emergency`, coordinate with `nursing-workflows`. Transmit the emergency-release flag and pending follow-up ownership with the unit identifiers and await a custody acknowledgment.
- On `report_reaction`, coordinate with `hospital-quality-management`. Create an owned haemovigilance case with a limited disclosure and a reporting deadline from approved local policy. Retain acknowledgment and outcome.
- On `issue_with_specimen_deferred`, coordinate with `nursing-workflows`. Deliver emergency issue with component identity and follow-up owner. Verify custody and keep the deferred specimen obligation open independently of the bedside outcome.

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
