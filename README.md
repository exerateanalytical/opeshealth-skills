# OPES Healthcare Engineering Skills v1.2.0

40 draft Agent Skills for hospital engineering. Copy selected directories from `skills/` into `.claude/skills/` in the target project. Each skill is self-contained. Restart or refresh Claude Code if needed. Review before installing.

Run `python validate.py` to check package structure. This is not clinical or integration validation. No third-party Python dependencies are required for package validators.

## Clinical and release status
Not clinically validated. Local clinical, legal, privacy, security and operational review required. Standards references are candidate references, not verified conformance. No production code or repository changes made.

## Inventory
- **patient-registration** — Implement, audit and test patient registration workflows for healthcare software; use when designing Patient lifecycle, permissions, screens or integration.
- **master-patient-index** — Implement, audit and test master patient index workflows for healthcare software; use when designing IdentityLink lifecycle, permissions, screens or integration.
- **clinical-triage** — Implement, audit and test clinical triage workflows for healthcare software; use when designing TriageAssessment lifecycle, permissions, screens or integration.
- **outpatient-encounter** — Implement, audit and test outpatient encounter workflows for healthcare software; use when designing Encounter lifecycle, permissions, screens or integration.
- **emergency-department** — Implement, audit and test emergency department workflows for healthcare software; use when designing EmergencyVisit lifecycle, permissions, screens or integration.
- **inpatient-management** — Implement, audit and test inpatient management workflows for healthcare software; use when designing Admission lifecycle, permissions, screens or integration.
- **nursing-workflows** — Implement, audit and test nursing workflows for healthcare software; use when designing NursingTask lifecycle, permissions, screens or integration.
- **admission-discharge-transfer** — Implement, audit and test admission discharge transfer workflows for healthcare software; use when designing ADTEvent lifecycle, permissions, screens or integration.
- **clinical-documentation** — Implement, audit and test clinical documentation workflows for healthcare software; use when designing ClinicalNote lifecycle, permissions, screens or integration.
- **surgical-theatre** — Implement, audit and test surgical theatre workflows for healthcare software; use when designing ProcedureCase lifecycle, permissions, screens or integration.
- **intensive-care** — Implement, audit and test intensive care workflows for healthcare software; use when designing ICUEpisode lifecycle, permissions, screens or integration.
- **maternity-workflows** — Implement, audit and test maternity workflows for healthcare software; use when designing MaternityEpisode lifecycle, permissions, screens or integration.
- **clinical-referrals** — Implement, audit and test clinical referrals workflows for healthcare software; use when designing Referral lifecycle, permissions, screens or integration.
- **patient-discharge** — Implement, audit and test patient discharge workflows for healthcare software; use when designing DischargeSummary lifecycle, permissions, screens or integration.
- **laboratory-information-system** — Implement, audit and test laboratory information system workflows for healthcare software; use when designing LabOrder lifecycle, permissions, screens or integration.
- **radiology-information-system** — Implement, audit and test radiology information system workflows for healthcare software; use when designing ImagingOrder lifecycle, permissions, screens or integration.
- **dicom-pacs-integration** — Implement, audit and test dicom pacs integration workflows for healthcare software; use when designing ImagingStudy lifecycle, permissions, screens or integration.
- **pharmacy-management** — Implement, audit and test pharmacy management workflows for healthcare software; use when designing Dispense lifecycle, permissions, screens or integration.
- **medication-administration** — Implement, audit and test medication administration workflows for healthcare software; use when designing Administration lifecycle, permissions, screens or integration.
- **electronic-prescribing** — Implement, audit and test electronic prescribing workflows for healthcare software; use when designing Prescription lifecycle, permissions, screens or integration.
- **blood-bank-management** — Implement, audit and test blood bank management workflows for healthcare software; use when designing BloodUnit lifecycle, permissions, screens or integration.
- **clinical-decision-support** — Implement, audit and test clinical decision support workflows for healthcare software; use when designing ClinicalRule lifecycle, permissions, screens or integration.
- **clinical-terminology** — Implement, audit and test clinical terminology workflows for healthcare software; use when designing CodeSystemVersion lifecycle, permissions, screens or integration.
- **hospital-billing** — Implement, audit and test hospital billing workflows for healthcare software; use when designing Invoice lifecycle, permissions, screens or integration.
- **health-insurance** — Implement, audit and test health insurance workflows for healthcare software; use when designing Claim lifecycle, permissions, screens or integration.
- **hospital-accounting** — Implement, audit and test hospital accounting workflows for healthcare software; use when designing Journal lifecycle, permissions, screens or integration.
- **hospital-inventory** — Implement, audit and test hospital inventory workflows for healthcare software; use when designing StockMovement lifecycle, permissions, screens or integration.
- **hospital-asset-management** — Implement, audit and test hospital asset management workflows for healthcare software; use when designing Asset lifecycle, permissions, screens or integration.
- **hospital-workforce** — Implement, audit and test hospital workforce workflows for healthcare software; use when designing StaffAssignment lifecycle, permissions, screens or integration.
- **hospital-quality-management** — Implement, audit and test hospital quality management workflows for healthcare software; use when designing Incident lifecycle, permissions, screens or integration.
- **fhir-interoperability** — Implement, audit and test fhir interoperability workflows for healthcare software; use when designing FHIRExchange lifecycle, permissions, screens or integration.
- **hl7-v2-integration** — Implement, audit and test hl7 v2 integration workflows for healthcare software; use when designing HL7Message lifecycle, permissions, screens or integration.
- **health-information-exchange** — Implement, audit and test health information exchange workflows for healthcare software; use when designing ExchangeRequest lifecycle, permissions, screens or integration.
- **clinical-ui-ux** — Implement, audit and test clinical ui ux workflows for healthcare software; use when designing ClinicalScreen lifecycle, permissions, screens or integration.
- **healthcare-rbac** — Implement, audit and test healthcare rbac workflows for healthcare software; use when designing PermissionGrant lifecycle, permissions, screens or integration.
- **healthcare-data-security** — Implement, audit and test healthcare data security workflows for healthcare software; use when designing SecurityControl lifecycle, permissions, screens or integration.
- **clinical-audit-trails** — Implement, audit and test clinical audit trails workflows for healthcare software; use when designing AuditRecord lifecycle, permissions, screens or integration.
- **offline-hospital-deployment** — Implement, audit and test offline hospital deployment workflows for healthcare software; use when designing Deployment lifecycle, permissions, screens or integration.
- **synthetic-patient-data** — Implement, audit and test synthetic patient data workflows for healthcare software; use when designing SyntheticScenario lifecycle, permissions, screens or integration.
- **clinical-workflow-testing** — Implement, audit and test clinical workflow testing workflows for healthcare software; use when designing TestScenario lifecycle, permissions, screens or integration.
## v1.2.0 audit
Run `python validate.py` and `python model_tests.py`. See AUDIT.md for remaining gates.
