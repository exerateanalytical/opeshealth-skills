---
name: emergency-department
description: "Design, implement or audit emergency department in hospital software. Use for EmergencyVisit records, emergency arrivals, or tasks such as activate response, accept arrival, assess."
---

# Emergency Department

Inspect the existing EmergencyVisit model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Accept unidentified emergency presentations. Independent clinical response remains available when records, network or payment services are unavailable.
- Track each bedside intervention as an attributed event. Never infer care from an order, timestamp advance or model transition.
- Use a locally authorized verifying professional. Recording a verified death, certification of cause, custody transfer, notifications and physical bed release are distinct responsibilities. Never infer death from inactivity or an absent patient.
- The emergency team owns boarding and failed transfers until the receiving team formally takes responsibility.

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
- [Mental-health crisis handover and continuity after the encounter](references/pathways/mental-health-crisis-continuity.json)
- [Emergency dispatch, prehospital disposition and receiving handover](references/pathways/prehospital-dispatch-and-handover.json)
- [Survivor-centred clinical care, optional forensic services and safe follow-up](references/pathways/sexual-violence-care-and-forensic-continuity.json)

## Example work

- **Immediate care without registration.** activate response → record urgent care → assess → observe → discharge. Expected outcome: `discharged`.
- **Admission delayed and reassessed.** accept arrival → assess → request admission → revoke admission request → assess → request admission → accept ward handover. Expected outcome: `admitted`.

## Handoffs

- On `request_admission`, coordinate with `inpatient-management`. Return the accepted admission or explicit pending-capacity status. The emergency team retains ownership until bedside handover.
- On `transfer_out`, coordinate with `clinical-referrals`. Register the receiving service and return acknowledgement. Track an unsuccessful transfer on the emergency board until resolved.
- On `discharge`, coordinate with `patient-discharge`. Deliver the authorized plan, outstanding results ownership and follow-up. Reconcile failed delivery with an assigned task.
- On `verify_death`, coordinate with `clinical-documentation`. File the signed verification with the correct encounter. Certification of cause and notifications follow local authority. Reconcile any rejected identity link before release to downstream parties.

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
