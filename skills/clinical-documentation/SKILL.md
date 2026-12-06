---
name: clinical-documentation
description: "Design, implement or audit clinical documentation in hospital software. Use for ClinicalNote records, clinical note editor, or tasks such as start draft, open signed amendment, save draft. Use to audit a bedside care plan, signed revisions, draft approval and responsibility for clinical activities."
---

# Clinical Documentation

Inspect the existing ClinicalNote model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- A signed document is immutable. Create a separate linked correction action for a signed error. Retain original attributed content subject to applicable access and correction policy.
- Before publishing, verify recipient authority and the exact signed content version. For wrong-chart content route to records/privacy review and reconcile all earlier deliveries without indiscriminate redistribution.
- Specify local authorized authors and cosignature requirements. A silent auto-save is never an attestation.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

For signed care plans, use the [bedside care-plan audit](references/bedside-care-plan.md) to trace the approved plan, pending revisions, activity owners and the receiving nurse's view.

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Child safeguarding concern, safe contact and interagency referral](references/pathways/child-safeguarding-and-safe-referral.json)
- [Oral assessment, site-specific dental care and specialty referral](references/pathways/oral-and-dental-care.json)
- [Donor referral, independent authorization and traceable disposition](references/pathways/organ-donation-coordination.json)
- [Survivor-centred clinical care, optional forensic services and safe follow-up](references/pathways/sexual-violence-care-and-forensic-continuity.json)

## Example work

- **Draft returned and signed.** start draft → save draft → submit for attestation → request revision → save draft → submit for attestation → sign record → publish version → confirm release. Expected outcome: `released`.
- **Amend a previously signed note.** open signed amendment → sign amendment → publish version → retry recipient → confirm release. Expected outcome: `released`.

## Handoffs

- On `publish_version`, coordinate with `health-information-exchange`. Disclose only to authorized participants for the applicable purpose. Deliver predecessor and new version identifiers for corrections and retain per-recipient receipts.
- On `sign_amendment`, coordinate with `clinical-audit-trails`. Append attestation metadata and predecessor linkage. Verify content hash separately and avoid copying narrative into debug logs.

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
