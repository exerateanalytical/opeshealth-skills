# OPES Healthcare Engineering Skills

Version **3.3.6** contains 40 Claude Code skills for building and reviewing hospital software. Use them to trace a staff task from the screen and permission check through the committed record, handoff, acknowledgment and recovery path.

## Find a skill for an ordinary clinic visit

| When a staff member is… | Run this command | What the auditor follows |
|---|---|---|
| Checking in a returning or unidentified patient | `/opes-health:patient-registration` | Arrival, duplicate search, provisional identity and reconciliation. |
| Doing triage intake or calling a waiting patient | `/opes-health:clinical-triage` | First safety look, reassessment, missed call, emergency bypass and confirmed start of care. |
| Conducting the consultation | `/opes-health:outpatient-encounter` | History, findings, assessment, orders when indicated, signed plan, disposition and ownership of pending results. |
| Sending a prescription | `/opes-health:electronic-prescribing` | Review, signature, pharmacy receipt, amendments, withdrawals and reconciliation. |
| Dispensing medicines | `/opes-health:pharmacy-management` | Order verification, lot and quantity, partial fills, collection, outstanding balance and stock reconciliation. |

To audit the whole visit, start with `/opes-health:clinical-workflow-testing`. The [outpatient visit audit](skills/clinical-workflow-testing/references/ambulatory-visit.md) ties these commands together with six target cases. The sixth checks the first visible patient on a crowded list, an unanswered call and the first actual contact. It is also included inside each of the five individual skills. The [MEDICURIA pharmacy case](INTEGRATION-EVIDENCE.md#partial-dispensing-after-a-lost-acknowledgment) shows exactly what survived when an acknowledgment was lost after a four-unit handover.

The guide includes two worked handoffs from real application services. One follows an interrupted emergency registration to the receiving clinician's pending list. The other checks dispensing on both the prescribing and inventory sides after a partial fill loses its acknowledgment. For interfacility workflows, the installed triage, referral and exchange skills also trace the distinction between a facility recording receipt, a clinician accepting the referral, and the referrer reading the outcome. [Intake repair](https://github.com/opeshealth/medicuria/pull/542) · [Pharmacy probe](examples/medicuria-target-audit/AuditRealPartialRelease.java) · [OHN receiver evidence](examples/ohn-handoffs/)

The doctor’s desk example shows how correct row ordering can coexist with clinically misleading totals. It checks the MEDICABRIA desk’s Waiting, Urgent and Immediate counters against the entire authorized census. The OPES Triage profile also follows an externally reported reading into an OpesCare chart, with separate checks for consent to send, permission to read and clinical review. [Doctor’s desk replay](examples/medicabria-doctor-desk/) · [Triage receiving guide](skills/clinical-triage/references/ohn-triage-handoffs.md#a-reading-from-opes-triage-in-the-opescare-chart)

The [MEDICABRIA same-visit audit](examples/medicabria-outpatient-visit/) follows a single patient from triage through the signed consultation note, linked prescription, pharmacist verification, stock issue and recorded follow-up contact. It also checks that a second patient stays in triage, a retried issue deducts stock once and a recorded issue leaves physical collection unverified.

The shared audit procedure now covers how to preserve clinical calendar days across time zones, confirm each clinic can see its own work while other records remain inaccessible, and trace permission changes all the way to an outbound clinical reminder. [Shared audit procedure](skills/clinical-workflow-testing/references/audit-workflow.md#check-what-the-receiving-user-can-see) · [Specialty case results](examples/medicuria-target-audit/README.md#nine-specialty-cases-and-the-follow-up-date-shown-to-staff)

The nursing, inpatient, clinical documentation and workflow testing skills include a [bedside care-plan audit](skills/nursing-workflows/references/bedside-care-plan.md). It follows a routine edit through approval and a fresh bedside read, checking the effective revision and the person responsible for each activity.

## Clinical coverage

Start with the services a facility delivers and the clinical outcome each one owes the patient. The library includes 31 source-mapped clinical reference pathways. The first 15 cover previously missing or fragmented journeys. They include workflows for transitions of medication care, allergies, diagnostic follow-up, ward deterioration, infection prevention, antibiotic stewardship, child safeguarding, chronic care, screening, immunization, child development, mental-health crisis continuity, palliative home care and rehabilitation. Each path links its authority, local decisions, accountable roles, failure cases and observable acceptance criteria. The next 16 pathways cover anaesthesia and recovery, neonatal, antenatal and postnatal care, oncology, dialysis, HIV, TB, outbreak investigation, nutrition, wounds, dental care, prehospital transport, organ donation, transplant recipients, and sexual-violence care. Each adopting facility verifies its service scope, clinical policy, accountable staff and real application behavior.

- [MEDICURIA audit by pathway, including all 103 case results and remaining checks](examples/medicuria-target-audit/coverage.md)
- [The next record, receiver or facility observation needed for each of the 35 MEDICURIA cases awaiting replay](examples/medicuria-target-audit/remaining-evidence.md)
- [Clinical coverage and target audit cases](skills/clinical-workflow-testing/references/clinical-coverage.md)
- [Hospital safety pathways](skills/clinical-workflow-testing/references/hospital-safety-pathways.json) and [continuity of care pathways](skills/clinical-workflow-testing/references/continuity-pathways.json)
- [Acute specialties](skills/clinical-workflow-testing/references/acute-specialty-pathways.json) and [programme and specialty services](skills/clinical-workflow-testing/references/programme-specialty-pathways.json)
- [Working patterns and counterexamples from health repositories](skills/clinical-workflow-testing/references/repository-evidence.md)
- [Runnable audit for overdue diagnostic orders](skills/clinical-workflow-testing/references/expected-results-check.md)

## Audit MEDICURIA or another hospital product

Open the target checkout and give Claude the following prompt.

```text
/opes-health:clinical-workflow-testing Audit this checkout at its current commit. Build a service coverage register. Show any service we deliver for which the software has no safe journey. Trace a test order that never produces a report after transfer, and a chronic care plan whose tasks are finished but whose patient goal is unassessed. Inspect both teams’ worklists and durable outcomes. Compare each failure with local policy and an independent clinical source. List confirmed defects, evidence gaps and applicable passing checks. For every defect give the corrected workflow, accountable roles, exception paths, migration implications and an acceptance test. Return the coverage register and a JSON audit report.
```

For a narrower review, start with the matching domain skill. Every skill includes the audit procedure and JSON report schema. The command below validates the structure and consistency of a report using the skills repository and its QA dependencies.

```sh
python -m quality.audit_guide path/to/report.json
```

[Cross-module audit procedure](skills/clinical-workflow-testing/references/cross-module-audit.md) · [MEDICURIA target audit](examples/medicuria-target-audit/) · [103-case MEDICURIA register](examples/medicuria-target-audit/clinical-acceptance-register.json) · [Example finding reproduced against the MEDICURIA referral client](examples/medicuria-referral-retry/report.json)

## OPES product workflows

| Product | Claude skill | What to trace |
|---|---|---|
| OPES Triage | [Clinical Triage](skills/clinical-triage/SKILL.md) | Department intake, first safety look, routine settlement, nurse queue and vitals, emergency bypass, missed calls, confirmed clinician contact and attributed external readings received by OpesCare. |
| MEDICABRIA / Mobile Clinic | [Outpatient Encounter](skills/outpatient-encounter/SKILL.md) | Patient and staff journeys across facility worklists, diagnostics, pharmacy, billing, mobile offline writes and handovers. The skill includes an index of the reviewed workflows. |
| OHN / OPES Health Network | [Health Information Exchange](skills/health-information-exchange/SKILL.md) | Identity, consent, patient access, referrals, transfer, corrected results, critical-result readback and recovery across facilities. The profile identifies observed behavior and proposed corrections. |

For example, ask `/opes-health:clinical-triage` to trace two same-priority OPES tickets when the later patient pays first. Ask `/opes-health:outpatient-encounter` to trace a MEDICABRIA nurse's offline write through reauthentication and a server refusal. Use the source labels and acceptance checks in each profile to decide what the target application still needs to demonstrate.

## Install

Run these commands in the application repository where you use Claude Code. These commands pin the tested 3.3.5 release. Git commit pins require Claude Code 2.1.324 or later.

```sh
claude plugin marketplace add 'exerateanalytical/opeshealth-skills#0a94e645005678f6d4f4c3d1937ad7fa920594be' --scope project
claude plugin install opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

For a local checkout, offline use, upgrades and single-skill installation, see [INSTALL.md](INSTALL.md).

Example prompt for a developer working on an EMR:

```text
/opes-health:laboratory-information-system Trace a rejected specimen from collection through recollection, release of the replacement result and acknowledgment by the ordering team. Use synthetic records. Show the state and the responsible role after each action, then exercise the correction path.
```

## Contents

- [Clinical skills and complete inventory](skills/) · [Machine-readable manifest](manifest.json)
- [OpenAPI 3.1.1 reference API](contracts/openapi.json) · [Shared engineering requirements](ENGINEERING-CONTRACT.md)
- [Release audit](AUDIT.md) · [Product implementation evidence](INTEGRATION-EVIDENCE.md) · [Changes and migration](CHANGELOG.md)

Every skill includes a concise instruction file, a branching workflow, a typed field dictionary, role-specific forms, command and event schemas, handoff responsibilities, runnable scenario paths and references to official sources. A hospital can adapt the role names, protocols and service boundaries to its deployment.

## Skill directory

### Clinical workflows

- [Patient Registration](skills/patient-registration/SKILL.md) — Known patient.
- [Master Patient Index](skills/master-patient-index/SKILL.md) — Uncertain homonyms remain distinct.
- [Clinical Triage](skills/clinical-triage/SKILL.md) — Emergency on arrival.
- [Outpatient Encounter](skills/outpatient-encounter/SKILL.md) — Consultation only.
- [Emergency Department](skills/emergency-department/SKILL.md) — Immediate care without registration.
- [Inpatient Management](skills/inpatient-management/SKILL.md) — Ward discharge.
- [Nursing Workflows](skills/nursing-workflows/SKILL.md) — Observed and performed.
- [Admission Discharge Transfer](skills/admission-discharge-transfer/SKILL.md) — Admission.
- [Clinical Documentation](skills/clinical-documentation/SKILL.md) — Draft returned and signed.
- [Surgical Theatre](skills/surgical-theatre/SKILL.md) — Safety hold resolved.
- [Intensive Care](skills/intensive-care/SKILL.md) — Monitoring outage and restoration.
- [Maternity Workflows](skills/maternity-workflows/SKILL.md) — Repeated antenatal encounters and birth.
- [Clinical Referrals](skills/clinical-referrals/SKILL.md) — Nonattendance rebooked and outcome reviewed.
- [Patient Discharge](skills/patient-discharge/SKILL.md) — Planned discharge.

### Diagnostics, medicines and clinical knowledge

- [Laboratory Information System](skills/laboratory-information-system/SKILL.md) — Routine result to ordering team.
- [Radiology Information System](skills/radiology-information-system/SKILL.md) — Routine signed report.
- [DICOM PACS Integration](skills/dicom-pacs-integration/SKILL.md) — Storage commitment and retrieval.
- [Pharmacy Management](skills/pharmacy-management/SKILL.md) — Complete supply.
- [Medication Administration](skills/medication-administration/SKILL.md) — Administered and documented.
- [Electronic Prescribing](skills/electronic-prescribing/SKILL.md) — Review then full supply.
- [Blood Bank Management](skills/blood-bank-management/SKILL.md) — Routine issue and traced outcome.
- [Clinical Decision Support](skills/clinical-decision-support/SKILL.md) — Independent approval and suspension.
- [Clinical Terminology](skills/clinical-terminology/SKILL.md) — Complete multi-page expansion.

### Hospital operations

- [Hospital Billing](skills/hospital-billing/SKILL.md) — Partial then paid.
- [Health Insurance](skills/health-insurance/SKILL.md) — Straight adjudication.
- [Hospital Accounting](skills/hospital-accounting/SKILL.md) — Balanced posting and close.
- [Hospital Inventory](skills/hospital-inventory/SKILL.md) — Two issues deplete a lot.
- [Hospital Asset Management](skills/hospital-asset-management/SKILL.md) — Fault and failed verification.
- [Hospital Workforce](skills/hospital-workforce/SKILL.md) — Routine rotation and separation.
- [Hospital Quality Management](skills/hospital-quality-management/SKILL.md) — Independent verification.

### Engineering and interoperability

- [FHIR Interoperability](skills/fhir-interoperability/SKILL.md) — Single verified write.
- [HL7 v2 Integration](skills/hl7-v2-integration/SKILL.md) — Enhanced acknowledgment after durable intake.
- [Health Information Exchange](skills/health-information-exchange/SKILL.md) — Verified delivery and receipt.
- [Clinical UI UX](skills/clinical-ui-ux/SKILL.md) — Keyboard and clinical review both pass.
- [Healthcare RBAC](skills/healthcare-rbac/SKILL.md) — Approved scoped grant expires.
- [Healthcare Data Security](skills/healthcare-data-security/SKILL.md) — Contain and restore.
- [Clinical Audit Trails](skills/clinical-audit-trails/SKILL.md) — Reviewed and retained.
- [Offline Hospital Deployment](skills/offline-hospital-deployment/SKILL.md) — Planned offline upgrade.
- [Synthetic Patient Data](skills/synthetic-patient-data/SKILL.md) — Verified isolated cohort lifecycle.
- [Clinical Workflow Testing](skills/clinical-workflow-testing/SKILL.md) — Independent acceptance.

## Reproduce the release checks

Use the pinned QA dependencies in [INSTALL.md](INSTALL.md). From the repository root run:

```sh
python -m quality.publish --check
python validate.py
python quality/check_openapi.py
python model_tests.py
python -m quality.test_product_workflows
python -m unittest quality.test_audit_guide quality.test_clinical_pathways quality.test_expected_results quality.test_consultation_queue
python -m quality.test_wire
claude plugin validate . --strict
```

The first command detects stale generated files. The model tests use temporary SQLite databases to exercise actual transactions, replay and concurrent writers. The wire test serves the documented requests on loopback with disposable synthetic grants. Deployment adapters supply patient identity resolution, authoritative transactions, consent, network integrations, clinical policy and local approval.

## Maintain a skill

Edit its `references/module.json`, then run `python -m quality.publish` and repeat the checks. An action declares its ID, valid source states, destination state, permitted role and required fields. A screen declares its user, visible fields, supported actions and interaction guidance. A scenario declares its initial-to-outcome action sequence. The publisher derives the views in the skill directory and the central OpenAPI document from those definitions. Keep a human review for medical content and real-world exceptions. See the [release audit](AUDIT.md) for the evidence boundary.
