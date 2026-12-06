# OPES Healthcare Engineering Skills

Version **3.0.0** contains 40 Claude Code skills for building and reviewing hospital software. Use them to trace a staff task from the screen and permission check through the committed record, handoff, acknowledgment and recovery path.

## OPES product workflows

| Product | Claude skill | What to trace |
|---|---|---|
| OPES Triage | [Clinical Triage](skills/clinical-triage/SKILL.md) | Department intake, first safety look, routine settlement, nurse queue and vitals, emergency bypass, missed calls and confirmed clinician contact. |
| MEDICABRIA / Mobile Clinic | [Outpatient Encounter](skills/outpatient-encounter/SKILL.md) | Patient and staff journeys across facility worklists, diagnostics, pharmacy, billing, mobile offline writes and handovers. The skill includes an index of the reviewed workflows. |

For example, ask `/opes-health:clinical-triage` to trace two same-priority OPES tickets when the later patient pays first. Ask `/opes-health:outpatient-encounter` to trace a MEDICABRIA nurse's offline write through reauthentication and a server refusal. Use the source labels and acceptance checks in each profile to decide what the target application still needs to demonstrate.

## Install

Run these commands in the application repository where you use Claude Code. The command pins the audited 3.0.0 release. This Git commit pin requires Claude Code 2.1.324 or later.

```sh
claude plugin marketplace add 'exerateanalytical/opeshealth-skills#5cf5b0200102ecea28b9c264ff1987f069bae99e' --scope project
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
python -m quality.test_wire
claude plugin validate . --strict
```

The first command detects stale generated files. The model tests use temporary SQLite databases to exercise actual transactions, replay and concurrent writers. The wire test serves the documented requests on loopback with disposable synthetic grants. Deployment adapters supply patient identity resolution, authoritative transactions, consent, network integrations, clinical policy and local approval.

## Maintain a skill

Edit its `references/module.json`, then run `python -m quality.publish` and repeat the checks. An action declares its ID, valid source states, destination state, permitted role and required fields. A screen declares its user, visible fields, supported actions and interaction guidance. A scenario declares its initial-to-outcome action sequence. The publisher derives the views in the skill directory and the central OpenAPI document from those definitions. Keep a human review for medical content and real-world exceptions. See the [release audit](AUDIT.md) for the evidence boundary.
