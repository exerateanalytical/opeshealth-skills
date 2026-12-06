# Audit a hospital product across departments

Use this entry point for MEDICURIA, MEDICABRIA, OHN or another product. Resolve the actual product boundary first. A facility EMR can own a consultation. An exchange can transmit its outcome. A receiver's acknowledgment proves only the action it explicitly acknowledges.

## Map the review

Record the application revision, configuration version, deployment mode, staff roles, language, facility, client and external partners in scope. Read the target's module inventory, entry routes, service registrations, schemas, migrations, workflow policies and tests. Compare that inventory to actual journeys. A missing menu, a mocked connector or an inaccessible backend has a different evidence status from a reproduced defect.

Create a coverage register with one row per journey or handoff: initiating role and screen, source of truth, next responsible person, critical alternate paths, applicable skill, target evidence, disposition and owner. Include discovered modules beyond the list below. Mark unreviewed areas explicitly. Large reviews can use separate reports per workflow while sharing the same revision and coverage register.

| Start with the real task | Follow the handoff to its owner | Domain skills to use |
|---|---|---|
| Walk in, register or reconcile identity | Named triage queue, actual contact, emergency route and consultation disposition | Patient Registration, Master Patient Index, Clinical Triage, Outpatient Encounter |
| Place an order or sign a prescription | Collection or imaging, release, correction, clinician review or assigned follow-up, stock and receipt where applicable | Laboratory Information System, Radiology Information System, Electronic Prescribing, Pharmacy Management |
| Admit, transfer, operate or discharge | Sending ward, receiving clinician, bed status, medication and outstanding-result ownership | Admission Discharge Transfer, Inpatient Management, Nursing Workflows, Surgical Theatre, Patient Discharge |
| Record a delivery or issue a blood unit | Mother and individual newborn identities or final disposition of each unit, with documented exceptions and clinical review | Maternity Workflows, Blood Bank Management, Nursing Workflows |
| Refer to another facility or share a result | Verify identity and authorization, confirm delivery, assign responsibility, separately establish attendance, return an outcome and confirm sender review | Clinical Referrals, Health Information Exchange, FHIR Interoperability, Clinical Audit Trails |
| Purchase, supply, bill or settle | Independently verify delivery, inventory posting, matched invoice, payer decision, settlement, reversals and accounting | Hospital Inventory, Pharmacy Management, Hospital Billing, Health Insurance, Hospital Accounting |
| Work through a network outage or a shift change | Pending local work, restored service, duplicate/conflict review and the next owner's acknowledgment | Offline Hospital Deployment, Healthcare RBAC, Clinical Audit Trails, Clinical UI UX |

## Decide what to recommend

1. Open the relevant domain skill and any product profile. Treat an OHN or MEDICABRIA pattern as a candidate for another product. Determine which system owns each decision at the target facility. Document a legitimate local difference as such.
2. Trace a synthetic case through a real entry point and a durable receiver. Exercise one failure at the riskiest handoff, such as a lost reply after a committed write, a corrected result after acknowledgment or revoked consent while delivery is pending. Record exactly what executed, including unavailable components.
3. Use the shared workflow audit guide and report format. For each fault, identify the violated contract, the smallest reliable correction, authority, state, recovery, required evidence and operational owner. Clinical thresholds, emergency privileges and payment policy changes require the relevant accountable reviewer.
4. When the mandate includes implementation, change the owning application, bind the repair to a revision, and run the same failed case against it. Record adjacent workflow regressions and any migration of open records. In an audit-only engagement deliver an implementation-ready proposed flow and keep the finding open.
5. Summarize each journey as confirmed, proposed, passed, awaiting evidence or inapplicable with a reason. Provide distinct results for the reference model, application tests, live integration and facility acceptance. Identify the exact remaining dependency for each open item.

## An example task

Audit the referral journey in this checkout. Follow a lost reply after submission, a receiving facility that declines, and a patient who never attends. Show which side owns each next action, when the referring clinician sees it, and which evidence closes the loop. Produce one finding per independent cause and a coverage register for the checks that could actually run.

## Find the workflow the product forgot

Start at the facility's service inventory, then read the [clinical coverage assessment](clinical-coverage.md). For each applicable service, ask who is still waiting if no next event occurs. Include patients who never return, a report that never arrives, a receiving team that never accepts, a changed medication list that never reaches the next clinician, and a restricted contact route. Give each unresolved path a named owner. Apply the [hospital safety pathways](hospital-safety-pathways.json), [continuity pathways](continuity-pathways.json), [acute specialties](acute-specialty-pathways.json) and [programme and specialty services](programme-specialty-pathways.json) even when the application has no menu for the service. An omitted service discovered this way is an audit question until the target's responsibilities and available evidence are established.

Work outward from a failing outcome. Compare the current path with the official source and the facility's signed policy. Consult the [OPES repository evidence](repository-evidence.md) for a tested way to implement the needed behavior. State which part can transfer, what assumptions break in the new setting, and the smallest experiment that could disprove it. If the target falls short, specify an improved path including pending work, responsible role, accepted receipt and a patient-visible outcome where appropriate. Re-run the same interrupted journey before and after repair, including an unrelated patient or order as a control.

For a missing diagnostic result use the [portable order surveillance check](expected-results-check.md) with a complete synthetic target extract. Queue receipts prove only the work they actually represent. Follow onward clinical decisions to their appropriate endpoint in the full journey.
