# Audit and improve a healthcare workflow

Use this procedure when reviewing a target build, proposing a better flow, or verifying a repair. Start at the staff or patient entry point. Finish where the receiving person can act on a durable result.

## Establish the target

Record the product, exact revision or deployment identifier, facility and tenant assumptions, environment, role, and reviewed entry points. State which app, service, device, partner or policy lies outside the review. For MEDICURIA, inspect the selected facility's on-premise and downtime paths. For a SaaS or exchange product, trace tenant and cross-facility boundaries separately. Retrieve the target's actual role grants, enabled feature configuration and policy version when available. Treat an unavailable dependency as a named evidence gap.

If a screenshot identifies MEDICURIA but the deployed build is unknown, use `"product": "MEDICURIA", "revision": null` in the target and in the screenshot evidence. Use `null` for an unidentified product as well. These targets support an evidence gap or provisional improvement. Record what to obtain, for example the deployment's build ID and handler trace for the same synthetic case. Replace the missing identity only when evidence establishes it. A mutable branch name or the word `unknown` cannot establish a build.

Use this skill's local workflow, permissions, screens, handoffs and scenarios as starting points. Consult a product profile only where its product and policy apply. Fill in a workflow trace from the target's own source, fixtures, observed operation or build-matched tests.

| Capture for each step | Questions to answer |
|---|---|
| Role and entry | Who can initiate it? Which patient, encounter, order, ticket or transfer does this instance concern? |
| State and decision | What durable state exists before the command? What authorization, current version, consent or approved policy permits the transition? |
| Effect and receiver | What changes in one transaction? Who receives the work, can decline it, owns it until acceptance, and records actual completion? |
| Visible outcome and evidence | What will the next user see after refresh, interruption or transfer to another device? Which source line, stored event, queue row, receipt or executed test supports the claim? |

Inspect the path through UI, command handler, persistence, outgoing event and receiving queue wherever they are relevant. Record disagreement between displayed state and server state. Distinguish a notification, delivery receipt, business acceptance and completed care. Use synthetic inputs and redact identifying values from output.

## Check what the receiving user can see

Use the checks that affect the workflow being audited.

| Workflow | Replay and inspect |
|---|---|
| Calendar due date, timed appointment or day-based worklist | Establish which field represents a calendar day and which represents an instant. Compare the submitted value, database type/value, API response, worklist cell and detail screen. A follow-up due on 5 December should still display 5 December to its owner after saving in a positive UTC offset, reading in a negative offset and restarting the service. For a timed appointment, compare the same instant in each facility's intended time zone. Exercise midnight and a month boundary. If a booking opens the next day's list, return to the earlier list before checking a recovery patient who remains under care there. [MEDICURIA date replay](https://github.com/exerateanalytical/opeshealth-skills/tree/main/examples/medicuria-target-audit#nine-specialty-cases-and-the-follow-up-date-shown-to-staff) · [OpenAPI date format](https://spec.openapis.org/registry/format/date) · [FHIR R4 primitive types](https://hl7.org/fhir/R4/datatypes.html#primitive) |
| Isolation across patients or facilities | Put legitimate comparable work in both scopes. Each authorized user should retrieve their own record, while the other scope's identifier stays absent from list, filtered search and detail. Repeat after another test or visit has populated the second scope. Keep an independently observed initial count when testing changes in stock, orders or follow-ups. [Two-clinic prescription replay](https://github.com/exerateanalytical/opeshealth-skills/tree/main/examples/medicabria-outpatient-visit#verify-isolation-with-two-populated-clinics) |
| Outreach after a contact or consent change | Queue a synthetic reminder while the recipient is authorized. Change one contact or disclosure grant before dispatch. At the sender inspect the queued operation and its owner. At the channel inspect the actual addressed recipient and accepted or withheld outcome. Preserve the deadline and alternate contact task when delivery is withheld. Record who reviewed an uncertain or late receipt. A configured test channel can demonstrate its own behavior. Identify the actual recipient resolver and normal connector separately. [Protected contact replay](https://github.com/exerateanalytical/opeshealth-skills/blob/main/examples/medicuria-target-audit/protected-contact.md) |

## Decide what the evidence supports

1. Write the expected outcome and its authority. Cite a section, version, URL or controlled local decision and explain the exact applicability. Label an approved facility policy, existing interface contract, published standard or proposed design separately. A confirmed defect requires an applicable adopted rule or contract. A design suggestion alone supports a proposed improvement. Resolve conflicting rules through the accountable owner. Keep patient safety logic and locally adopted clinical thresholds with clinical governance.
2. Write the observed outcome, which product and revision produced it, how it was obtained, and its limits. Label source inspection, a test run, an archived report, an observed operation, a design document and missing evidence separately. A green test in OHN can inform a MEDICURIA comparison. Evidence for a MEDICURIA pass must come from the MEDICURIA build under review.
3. Assign one status per check. Use **confirmed-defect** for an actual contradiction supported on the target, **evidence-gap** for an unresolved question with a named next check, and **proposed-improvement** for a better design without evidence of a current defect. Use **pass** only for the scoped claim supported by target execution or observation. Use **not-applicable** with the scope-specific reason. Reserve **verified-fix** for a demonstrated before-and-after repair.
4. Judge severity by consequences and recoverability. Record the affected user or receiver, whether work is lost or misleading, the likely reach and the availability of recovery. Use critical for credible serious harm or irreversible widespread loss, high for material loss of continuity or unauthorized disclosure, moderate for recoverable wrong work, and low for limited friction. Use unassessed until consequences can be qualified. State what evidence supports the confidence level separately from severity.

## Design the replacement

For a defect or improvement, name the owner and write the replacement flow as ordered transitions. Give each transition its starting state, actor, command, guard, resulting state and durable effect. Identify the authoritative writer and the receiver. Treat a pattern in another product as a candidate. Reproduce one beneficial behavior and challenge one unsafe assumption against an independent source and approved local policy. When both applications share a fault, design a replacement and name the observable event that would prove it works. Preserve the behaviors that already protect patients. Cite the relevant standard or local policy for each material decision. Label newly proposed controls as recommendations until verified on the target.

Select exception cases that can change this particular outcome. For each, assign an owner and a recoverable state. Explain any material exclusions.

| When applicable | Require a concrete outcome |
|---|---|
| Wrong identity, denied access, withdrawn consent or cross-facility request | Record the scoped decision and preserve current work. Check what the caller and receiving queue can see. |
| Duplicate, stale or concurrent commands | Define the application-level operation identity and version precondition. A retry after a lost response returns the original outcome or a resolvable conflict. Verify the count of business effects. |
| Offline, timeout or partner unavailable | Distinguish queued, committed, delivered and acknowledged. Assign retry or operator reconciliation. Specify how the user knows what remains open. |
| Emergency or exceptional access | Apply the approved care and authorization policies separately. Name the authorized actor, reason, audit event and subsequent review where required. |
| Rejection, correction or reversal | Preserve the original version, name the superseding record and track delivery and acknowledgment by affected recipients. |
| Facility or software upgrade with open records | Explain migration, handling of historical receipts, recovery and rollback. Rehearse with representative synthetic in-flight cases. |
| Unclear or inaccessible feedback | Verify a user can identify the affected item and next action, including keyboard and assistive technology where applicable. |

Use a small synthetic regression for each material failure. Express the precondition, actor action, expected durable result and evidence to inspect. Verify a denied change leaves the record and its outgoing work unchanged. Exercise the next user's actual queue as well as the initiating user's screen. Keep changes within the user-authorized repository and scope. An audit-only request yields a correction specification and tests for the owner. When implementation is authorized, run the regression against the reviewed build, apply the repair, then run the same case and adjacent workflows on the candidate build.

## Report and close

Return the priority findings, owners and acceptance evidence first. Include applicable passing cases, unverified dependencies and exclusions so the reader can judge coverage. For structured output use [the audit report schema](audit-report.schema.json). A maintainer with the repository checkout and its Python QA dependencies can run `python -m quality.audit_guide path/to/report.json`. A single-skill consumer can validate the file with a JSON Schema Draft 2020-12 validator. The repository command also checks that declared product and build identities, local evidence references and before-and-after case identifiers agree.

For an executed check, add an `execution` object to its evidence entry. Give it a stable `test_id`, a `case_ref` identifying the fixture and expected assertion, and a `result` of `fail`, `pass` or `inconclusive`. For verified-fix, assign IDs to the failing and passing evidence entries on the target product. Set `verification.before` and `verification.after` to those IDs. Use the same regression ID and case on both builds. Cite the specific run artifacts or distinct sections within a combined report. Record residual risks. If configuration changes the outcome, include the effective configuration version in each revision identifier.

For a changed policy, identify the approval decision and its authority, policy version, product, policy category, scope and record locator. A reviewer with access must open each cited artifact, check its source and revision, compare the assertions and observations, and establish who approved which policy. The validator reads the local report. It cannot authenticate files, witnesses or signatories or confirm a deployed behavior. State which of those independent checks actually ran.

## Worked decision

A source inspection shows a queue page changes a ticket to seen as soon as a clinician presses Call. The approved policy defines seen as actual contact. Record a confirmed code defect at the inspected revision. Recommend waiting → called → seen when the clinician confirms contact against that call. On an unanswered call, return the ticket to waiting with its original priority. On a stale confirmation, preserve the current call and issue no encounter handoff. The regression starts with one waiting ticket, issues a call and checks that the receiving encounter queue is empty and that no attendance time was written. It then confirms the current call twice and checks for one encounter, one handoff and one original contact time. If only a screenshot of a Called button exists, record an evidence gap and obtain the command, persistence and receiver evidence.

## Source selection

Use the edition adopted by the target project. Identify the specific requirement and its jurisdiction or deployment scope before citing a compliance obligation.

- The 2025 SAFER Guides provide EHR self-assessment questions for areas including patient identification, result follow-up and clinician communication. Select the relevant recommended practice and identify its local owner. [ASTP/ONC SAFER Guides](https://healthit.gov/clinical-quality-and-safety/safer-guides/)
- RFC 9110 §9.2.2 defines HTTP idempotent semantics. For a clinical write, specify and test application-level duplicate-effect handling independently of the HTTP verb. [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
- NIST SSDF SP 800-218 v1.1 identifies review, testing and remediation practices for software security. Use build-specific evidence for defensive engineering findings. [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final)
- WCAG 2.2 success criteria 3.3.1 and 4.1.3 address identifying detected input errors and exposing status messages to assistive technology. Test the actual interface, including recovery. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
