---
name: health-information-exchange
description: "Design, implement or audit health information exchange in hospital software. Use for ExchangeRequest records, identity hold queue, or tasks such as request exchange, hold identity, match subject. Use for OHN (OPES Health Network) workflows covering patient identity, consent, referrals, clinical results and accountable exchange across facilities."
---

# Health Information Exchange

Inspect the existing ExchangeRequest model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Establish reciprocal participant trust and verify identity in both the requesting and receiving context. Minimize the package to the authorized data classes.
- Reevaluate authorization on every new disclosure, including retry after confirmed absence. For queued transmissions fence the actual send against revocation according to the approved exchange agreement.
- Record effective revocation and stop subsequent disclosures. Historical disclosures remain auditable. Handle recipient notification under the agreement.
- Model sent, received, accepted, treated and closed separately in the relevant downstream clinical workflow. A transport receipt records receipt only.
- Bind a committed disclosure to its recorded authorization basis. Match receipts, missing-receipt decisions and absent-delivery reconciliation to the current delivery ID. A new authorized delivery after confirmed absence has a new ID.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

Follow a referral decision from the source outbox into the named recipient's worklist with the [OHN referral and triage handoff cases](references/ohn-triage-handoffs.md).

## Additional clinical pathways to audit

Use these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.

- [Tuberculosis evaluation, programme handover and outcome reconciliation](references/pathways/tb-programme-continuity.json)
- [Outbreak signal verification, incident coordination and closure](references/pathways/public-health-outbreak-investigation.json)

## OHN (OPES Health Network)

Use the [product workflow profile](references/ohn.json) for patient identity, consent, referrals, clinical results and accountable exchange across facilities. Find a workflow by its ID below. Follow each action from its allowed starting state, identify the responsible role and apply its checks. Read the source labels to distinguish implementation, tests, design, owner policy and recommended corrections. An entry marked proposed is an acceptance target. Replay the scenarios on the target build with synthetic records and capture both ends of each handoff.

- `patient-index-reconciliation` — Resolve duplicate patient identities and verify reversal
- `consent-and-revocation` — Determine and withdraw cross-facility permission
- `patient-mediated-record-access` — Request, use and revoke temporary chart access
- `emergency-access-review` — Grant bounded emergency access and independently review use
- `record-location` — Find authorized source records and recover stale pointers
- `network-referral` — Submit a referral and distinguish receipt from clinical completion
- `referral-receipt-notification-target` — Notify the sender of a receipt independently of receiving care
- `closed-loop-referral-target` — Audit receiving decisions, attendance and counter-referral independently of notice delivery
- `outreach-referral` — Follow an outreach referral under an active facility partnership
- `care-transfer-delivery` — Confirm a receiving organization and deliver a handover once
- `clinical-document-delivery` — Register an exchange document and authorize access at delivery
- `versioned-result-correction` — Publish and reconcile an amended diagnostic report
- `critical-result-readback` — Notify a responsible clinician and record critical-result read-back
- `network-event-recovery` — Deliver a network event and reconcile failed subscriptions
- `interoperability-resource-quality` — Quarantine and release a source-owned resource version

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
