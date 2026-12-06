---
name: clinical-workflow-testing
description: "Design, implement or audit clinical workflow testing in hospital software. Use for TestScenario records, requirement and cohort, or tasks such as scope run, start run, collect pass. Use to lead a cross-module workflow audit of MEDICURIA or another hospital product, find missing clinical services, diagnose defects and verify repairs. Use for immunization, prevention, child development, mental health, rehabilitation, palliative care, medicine reconciliation, infection prevention, diagnostic follow-up, maternity and neonatal care, anaesthesia and recovery, oncology, dialysis, HIV/TB, outbreak management, nutrition, wounds, dental care, transport, transplantation and forensic care. Use to audit a bedside care plan, signed revisions, draft approval and responsibility for clinical activities."
---

# Clinical Workflow Testing

Inspect the existing TestScenario model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.

## Decisions to preserve

- Bind a rerun to the submitted fix build and a new run ID. Preserve failed attempts, even when a retry succeeds. Reproduce and disposition flaky tests.
- Use role-scoped test sessions and synthetic fixtures. Check actual resulting records and messages alongside UI appearance, including corrections and downstream acknowledgment.
- Keep cleared, failed, blocked, skipped and unexecuted evidence separate. Compute aggregate test results from the actual required cases and prevent self-approval.
- Require independent clinical sign-off for clinical content or safety-critical workflows and record the review boundary. Automated execution alone cannot supply that approval.
- Start the scoped build and fixture; for a retest require the submitted repair build and a fresh run identity. Accept only the collected pass evidence for that build. An unresolved or unidentified target must stay open.

## Use on a project

1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.
2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.
3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.
4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.

## Audit and improve a workflow

Use the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.

For a whole-product review, use the [cross-module audit procedure](references/cross-module-audit.md). Start with one patient journey and follow it across the sender and receiver. Keep a coverage register of the areas still awaiting evidence.

Start at the [clinical coverage assessment](references/clinical-coverage.md) and [repository evidence](references/repository-evidence.md). Select a [hospital safety](references/hospital-safety-pathways.json), [continuity](references/continuity-pathways.json), [acute specialty](references/acute-specialty-pathways.json) or [programme and specialty](references/programme-specialty-pathways.json) pathway. For a missing diagnostic report, run the [expected-result check](references/expected-results-check.md). For cross-facility referral and triage, consult [OHN and standalone triage handoff evidence](references/ohn-triage-handoffs.md). For offline bedside administration and outpatient synchronization, use the [Mobile Clinic handoff checks](references/mobile-clinic-handoffs.md).

For intake, consultation or dispensing, use the [outpatient visit audit](references/ambulatory-visit.md) to test the handoff to the next team, including high-census ranking and visibility, missed calls, partial supply, late results and interrupted writes.

For signed care plans, use the [bedside care-plan audit](references/bedside-care-plan.md) to trace the approved plan, pending revisions, activity owners and the receiving nurse's view.

## Example work

- **Independent acceptance.** scope run → start run → collect pass → accept evidence. Expected outcome: `accepted`.
- **Failed candidate corrected and rerun.** scope run → start run → collect failure → submit fix → start run → collect pass → accept evidence. Expected outcome: `accepted`.

## Handoffs

- On `collect_failure`, coordinate with `clinical-ui-ux`. Route a rendered UI defect to the owning screen and track acknowledgment by defect ID. Reconcile the fix by rerunning the precise workflow on the new build.
- On `accept_evidence`, coordinate with `offline-hospital-deployment`. Provide scoped evidence and exact build identity to deployment review. Confirm receipt and flag any mismatch between tested and installed revisions.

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
