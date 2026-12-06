# Clinical coverage and standards assessment

## Decide what the product must support

Ask which services the facility actually delivers, which partners deliver the rest, and who retains responsibility until the partner accepts a referral. Use the facility service list, orderables, active queues, protocols, after-hours cover, downtime registers and interviews with staff and patients. Sample an ordinary and an interrupted journey at each relevant boundary. Include a patient who cannot use a portal or be reached privately. Record any applicable service missing from this inventory. An empty software menu is not evidence that the service is out of scope.

For each journey record service and facility, initiating event, affected patient group, last clinically meaningful outcome, accountable owner, local authority and version, hazard if omitted, current evidence, next acceptance case, residual risk and next reviewer. Distinguish a missing path in the skill from a demonstrated fault on the target. Assign one of the following target dispositions: demonstrated on named build; failed on named build; partly evidenced; applicable and untested; outside this facility's scope with a reason. A successful happy-path demo does not settle an interrupted journey.

For outpatient services, start with the [visit from intake to follow-up](ambulatory-visit.md). Follow one ordinary consultation without an order and one interrupted dispensing or diagnostic handoff.

## What the 3.1.0 inventory could actually support

| Journey in the baseline | What was present | Where the evidence stopped |
|---|---|---|
| Registration, triage and initial contact | Identity review, reassessment, emergency bypass, missed call, actual contact | Replay local queue ordering, a provisional identity, care after a missed call and after-hours cover. A booking or message has a narrower meaning than examination. |
| Diagnostics and follow-up | Collection, rejection, recollection, critical readback, amended results, late outpatient review and handoffs | An assigned pending order did not establish surveillance when an expected report never arrived. Reconcile the order register against independent receiver evidence. |
| Medication use | Prescribing, dispensing, medication administrations, infusion changes, a discharge reconciliation step | The transition between two settings needed a sourced medication history, discrepancy resolution and recipient review of changes. A clinician opening a chart cannot establish allergy-history verification. |
| Inpatient deterioration and discharge | Nursing concerns, shift handoff, ICU monitoring, planned and unplanned discharge | A patient or family concern, unacknowledged rapid-response call and reassessment after intervention needed an accountable path. |
| Surgery and maternity | Theatre verification, sign-in, time-out, sign-out, recovery handoff; antenatal encounters, delivery, newborn identity, urgent handoff | These are real strengths. A received recovery handoff does not demonstrate recovery monitoring or ward discharge readiness. A birth linkage does not demonstrate sick-newborn care. [WHO surgical checklist](https://www.who.int/docs/default-source/patient-safety/9789241598590-eng.pdf) |
| Longitudinal and community care | Enrollment, appointments, period review, missed visit escalation and community assessment in the MEDICABRIA profile | Tasks and visits alone did not establish independently assessed goals, completed diagnostic resolution, vaccine history reconciliation or delivery of care at home. |
| Infection, safety and safeguarding | Professional roles, emergency transfer, consent and audit capabilities in multiple domains | Technical access controls alone did not establish patient precautions across transfer, consent-sensitive protection referrals or safe follow-up contacts. |
| Referral and exchange | Sender/receiver states, refusal, no-show, feedback, exchange consent and corrections | Patient matching, actual attendance, local clinical action, downtime recovery and continuity after decline still need evidence at the target. |

For the corrections added to the library, open the [hospital pathways](hospital-safety-pathways.json) and [continuity pathways](continuity-pathways.json). Each names the baseline gap, official sources, proposed transitions, accountable roles, exception scenarios and acceptance evidence. Select the path that fits the target's service model. A screening service, for example, needs an invitation denominator, informed choice, diagnostic resolution after an abnormal screen, and re-entry into recall. A generic lab inbox cannot demonstrate those outcomes.

## Specialty pathways added after the 3.2.0 audit

All sixteen named gaps now have dedicated reference pathways. Use the IDs below in the two collections or open an individual pathway from a related domain skill. Each pathway records the 3.2.0 gap, sources and applicability, accountable roles, allowed transitions, interrupted journeys and target acceptance cases. An example passing in the reference model still needs a target implementation and institution-specific clinical acceptance.

### Acute specialties

[Open the acute specialties collection](acute-specialty-pathways.json)

| Pathway | Starting point in the target |
|---|---|
| Anaesthetic assessment, monitored recovery and onward transfer (`anaesthesia-and-post-anaesthetic-recovery`) | PACU signed for a patient who subsequently develops a new concern. An operator tries to reuse the earlier clearance for ward transfer. |
| Small or sick newborn admission, neonatal-unit care and transition (`small-sick-newborn-unit`) | One twin is ready to leave while the other requires monitoring. The first infant is discharged to the caregiver. |
| Antenatal enrolment, time-bound investigations and pregnancy disposition (`antenatal-programme-to-birth-handover`) | A result for the previous pregnancy and an outstanding order for the current pregnancy both belong to the same person. The birth team accepts the current handover. |
| Postnatal maternal and newborn care with independent destinations (`postnatal-dyad-and-separate-dispositions`) | A mother is ready for discharge, one twin remains in neonatal care and one twin is home. Staff record the mother's departure and follow-up. |
| Systemic antineoplastic therapy from cycle authorization to toxicity follow-up (`systemic-antineoplastic-treatment-cycle`) | An oncology product is prepared and then the prescriber places its cycle on hold. An old barcode or offline worklist is used at administration. |
| Dialysis prescription, delivered treatment and missed-session follow-up (`dialysis-prescription-session-and-handover`) | A dialysis appointment was booked but no treatment was recorded. Billing or a schedule reconciliation marks the appointment attended. |

### Programmes and other specialties

[Open the programmes and other specialties collection](programme-specialty-pathways.json)

| Pathway | Starting point in the target |
|---|---|
| HIV programme linkage, retention and transfer (`hiv-programme-continuity`) | A shared phone is explicitly unsafe for HIV communications. A review becomes overdue and a worker retries outreach. |
| Tuberculosis evaluation, programme handover and outcome reconciliation (`tb-programme-continuity`) | An evaluation has an overdue external test and the patient changes facility. The sender closes the encounter. |
| Outbreak signal verification, incident coordination and closure (`public-health-outbreak-investigation`) | Two submissions describe one clinical case and one report is later reclassified. The incident dashboard refreshes after both submissions and the correction. |
| Clinical nutrition from screening through delivered support and reassessment (`clinical-nutrition-delivery`) | Two patients have similar nutrition orders but one has a newly held route. A cached worklist attempts to document delivery using the earlier plan. |
| Wound identification, pressure-injury prevention and healing review (`wound-and-pressure-injury-care`) | One person has two wounds and a healed assessment identifies only the left heel. The nurse signs the assessment and reloads the community queue. |
| Oral assessment, site-specific dental care and specialty referral (`oral-and-dental-care`) | Two tooth numbering systems give a distinct meaning to one number. An external plan is selected for a procedure without notation reconciliation. |
| Emergency dispatch, prehospital disposition and receiving handover (`prehospital-dispatch-and-handover`) | Two victims share an incident number but only one is transported. The receiving clinician accepts the arriving patient. |
| Donor referral, independent authorization and traceable disposition (`organ-donation-coordination`) | A living donor privately withdraws after scheduling and before the procedure. The recipient team opens its worklist. |
| Transplant candidacy, offer verification, surgery and lifelong follow-up (`transplant-recipient-continuity`) | The proposed recipient agrees to an offer, then withdraws before surgery. The coordinator attempts to record the scheduled procedure as performed. |
| Survivor-centred clinical care, optional forensic services and safe follow-up (`sexual-violence-care-and-forensic-continuity`) | A survivor accepts care and declines forensic collection and police contact. The clinician completes the visit. |

For a whole-facility review, reconcile this index with services actually offered, including services provided by partners after hours. Where the facility refers out, verify that a named receiver accepts responsibility and that an unresolved referral returns to an owner. Keep unavailable equipment, staffing, policies, partner endpoints and untested application behaviors visible in the coverage register.

## What an industry-standard claim would require

Assess three claims separately. A published authority may support a process; a standard may specify tests for a particular product interface; an institution may accept clinical risk for a specific deployed build. Record each authority, edition, clause or practice, geographic scope, local adaptation, owner, test result and scope of the conclusion. Label OPES-prescribed software states, role names and negative tests as engineering design choices.

For example, WHO describes medication reconciliation during transitions, ASTP/ONC recommends tracking expected test orders, and WHO's immunization digital adaptation kit provides a software-neutral programme model. Compare the workflow to those sources and the adopted local policy. Verify the real UI, identity, persisted record, receiving queue, signed decision and recovery in the target environment. An interoperability claim additionally needs the named exchange profile, version, validator and partner tests. [WHO medication transitions](https://www.who.int/publications/i/item/WHO-UHC-SDS-2019.9) · [ASTP/ONC SAFER guide](https://healthit.gov/resources/2025-safer-guide-test-results-reporting-and-follow-up/) · [WHO immunization DAK](https://www.who.int/publications/i/item/9789240099456)

For deployment, identify hazards, mitigations, clinical owners, residual risks, incident reporting and monitoring after rollout. NHS England's DCB0129 and DCB0160 distinguish supplier and deploying-organisation responsibilities within their scope. For Cameroon, start with the responsible national programme and facility, including the edition and effective date of each protocol. The national digital health strategy supplies planning context. Record who approves schedules, referral routes, escalation times, medicines lists, safeguarding disclosures and language/access needs for that facility. [NHS England clinical risk management standards](https://www.england.nhs.uk/long-read/national-review-of-clinical-risk-management-standardsdcb0129-and-dcb0160-supporting-information/) · [Cameroon National Digital Health Strategic Plan 2026–2030](https://biblio-minsante.cm/items/425af781-d79c-459e-8779-6f9bbe7ad2be)
