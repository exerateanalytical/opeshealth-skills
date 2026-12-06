# MEDICURIA clinical workflow audit by pathway

Application revision `7318e87a70b958aef6c0b5c2ebc947f5987ce04c`. The 103 cases below cover 31 reference pathways. Each case describes the synthetic setup, the action, its expected outcome and the evidence available on this application revision. Later draft repairs have separate results.

| Pathway | Verified | Partial | Failed subcheck | Awaiting replay |
|---|---:|---:|---:|---:|
| [Medication reconciliation at admission, transfer and discharge](#medication-reconciliation-at-transitions) | 1 | 3 | 0 | 0 |
| [Longitudinal drug allergy and adverse reaction record](#drug-allergy-and-adverse-reaction-record) | 1 | 2 | 0 | 0 |
| [Expected diagnostic result through clinical follow-up across a change of care](#diagnostic-order-to-followup) | 0 | 4 | 1 | 0 |
| [Acute deterioration, rapid response and reassessment on the ward](#ward-deterioration-and-rapid-response) | 0 | 2 | 0 | 1 |
| [Transmission-based precautions through transport, transfer and discontinuation](#transmission-precautions-and-transfer) | 0 | 1 | 1 | 2 |
| [Healthcare-associated infection surveillance, validation and feedback](#healthcare-associated-infection-surveillance) | 0 | 3 | 0 | 0 |
| [Child safeguarding concern, safe contact and interagency referral](#child-safeguarding-and-safe-referral) | 0 | 1 | 0 | 3 |
| [Inpatient antibiotic review through orders, administration and transfer](#inpatient-antibiotic-stewardship-review) | 0 | 2 | 0 | 1 |
| [Chronic care from recall through an assessed outcome](#chronic-care-recall) | 0 | 3 | 1 | 0 |
| [Organised screening from offer to diagnostic or programme disposition](#preventive-screening-resolution) | 0 | 2 | 0 | 1 |
| [Immunization eligibility, delivery, recall and adverse-event reporting](#immunization-delivery-recall) | 0 | 0 | 0 | 3 |
| [Child well-care, growth and developmental follow-up](#child-growth-development) | 0 | 3 | 0 | 0 |
| [Mental-health crisis handover and continuity after the encounter](#mental-health-crisis-continuity) | 0 | 1 | 0 | 3 |
| [Palliative and home-care plan through delivered care and escalation](#home-palliative-continuity) | 0 | 2 | 0 | 1 |
| [Rehabilitation goals, delivered interventions and functional reassessment](#rehabilitation-functional-review) | 0 | 2 | 1 | 0 |
| [Anaesthetic assessment, monitored recovery and onward transfer](#anaesthesia-and-post-anaesthetic-recovery) | 0 | 3 | 0 | 0 |
| [Small or sick newborn admission, neonatal-unit care and transition](#small-sick-newborn-unit) | 0 | 3 | 0 | 0 |
| [Antenatal enrolment, time-bound investigations and pregnancy disposition](#antenatal-programme-to-birth-handover) | 0 | 2 | 0 | 2 |
| [Postnatal maternal and newborn care with independent destinations](#postnatal-dyad-and-separate-dispositions) | 0 | 2 | 0 | 1 |
| [Systemic antineoplastic therapy from cycle authorization to toxicity follow-up](#systemic-antineoplastic-treatment-cycle) | 0 | 3 | 0 | 1 |
| [Dialysis prescription, delivered treatment and missed-session follow-up](#dialysis-prescription-session-and-handover) | 0 | 1 | 0 | 3 |
| [HIV programme linkage, retention and transfer](#hiv-programme-continuity) | 0 | 2 | 0 | 1 |
| [Tuberculosis evaluation, programme handover and outcome reconciliation](#tb-programme-continuity) | 0 | 3 | 0 | 0 |
| [Outbreak signal verification, incident coordination and closure](#public-health-outbreak-investigation) | 0 | 2 | 0 | 1 |
| [Clinical nutrition from screening through delivered support and reassessment](#clinical-nutrition-delivery) | 0 | 3 | 0 | 0 |
| [Wound identification, pressure-injury prevention and healing review](#wound-and-pressure-injury-care) | 0 | 3 | 0 | 0 |
| [Oral assessment, site-specific dental care and specialty referral](#oral-and-dental-care) | 0 | 2 | 0 | 1 |
| [Emergency dispatch, prehospital disposition and receiving handover](#prehospital-dispatch-and-handover) | 0 | 1 | 0 | 2 |
| [Donor referral, independent authorization and traceable disposition](#organ-donation-coordination) | 0 | 0 | 0 | 3 |
| [Transplant candidacy, offer verification, surgery and lifelong follow-up](#transplant-recipient-continuity) | 0 | 1 | 0 | 2 |
| [Survivor-centred clinical care, optional forensic services and safe follow-up](#sexual-violence-care-and-forensic-continuity) | 0 | 0 | 0 | 3 |
| **All pathways** | 2 | 62 | 4 | 35 |

Verified denotes a complete replay of the stated synthetic case at its recorded boundary. Partial denotes observed component behavior. A failed subcheck records a specific discrepancy. Awaiting replay identifies cases for which the target scenario still needs execution. The source register lists the evidence artifacts and proposed clinical reviewers. [Next evidence for the cases awaiting replay](remaining-evidence.md) · [Machine-readable register](clinical-acceptance-register.json) · [Application repairs and reproduction instructions](README.md)

<a id="medication-reconciliation-at-transitions"></a>

## Medication reconciliation at admission, transfer and discharge

**Case 1 · Verified**

A reported home medication is absent from the receiving orders. The reviewer attempts to sign the comparison without a disposition.

**Expected outcome.** The discrepancy stays visible against both records. After prescriber review the retained action, reason and source are independently retrievable.

**Target evidence.** Exact synthetic service-level case on Java 25/PostgreSQL 18.6, including M08 HTTP writes and fresh HTTP reads by an independent patient-scoped actor. The initial active order was created through the prescribing service. The identities, history report, formulary and rule evaluator were synthetic. A facility EHR screen, production identity provider and external pharmacy were outside this case.

**Case 2 · Partial**

No reliable history is available when care transfers. The source is marked unavailable and the sender ends the encounter.

**Expected outcome.** The receiving queue shows the unresolved items, interim plan, accepting person and follow-up due time. The history still reads incomplete.

**Target evidence.** Each service has its own reconciliation or handover record. An unavailable history transferring together with its interim plan and original due item was not exercised.

**Case 3 · Partial**

A late correction arrives after a signed discharge list was delivered. The new version is signed and synchronisation replays twice.

**Expected outcome.** Old and new lists remain accessible, affected recipients see the amendment once, and no extra order or dose is created.

**Target evidence.** Idempotent order and dose commands have their own identity. Delivery of a signed, corrected discharge list to the affected recipients was not exercised.

**Case 4 · Partial**

History is available, but one intended change remains unexplained and transfer is clinically urgent. The patient departs before the new team accepts the task.

**Expected outcome.** The comparison records the interim prescriber decision and current owner. A failed handoff stays open with a recovery route. Only explicit acceptance transfers responsibility, and the item stays unresolved until reviewed.

**Target evidence.** The independent nursing acknowledgement is a relevant control. An unaccepted urgent transfer of one specific unresolved home-medicine change was not replayed.

<a id="drug-allergy-and-adverse-reaction-record"></a>

## Longitudinal drug allergy and adverse reaction record

**Case 1 · Verified**

Two patients share a last name and one has a documented intolerance. A suspected allergy is recorded for the other patient.

**Expected outcome.** Only that patient’s profile and linked current tasks change. The intolerance remains separately visible in its original record and an unverified allergy is labelled accordingly.

**Target evidence.** Exact synthetic service-level case for the M07 profile and its M08 prescribing reassessment task. The paired chart keys were real patient IDs with the same synthetic surname. The service returned the target reaction as unconfirmed and the unchanged control as confirmed intolerance. Both the patient-specific and two-patient worklists were read through restricted application connections. The catalogue, safety rules and identities were synthetic. This run did not exercise a human selecting a chart or a production integration.

**Case 2 · Partial**

A prescribing safety review used an older allergy revision. A relevant new reaction is entered before signing or administration.

**Expected outcome.** The affected screen surfaces the new revision and approved review route. A stale acknowledgment cannot silently discharge the review obligation.

**Target evidence.** Real M07 list changes invalidated stale M08 prescribing authorization and stale M09 pre-administration checks. The scoped prescribing list surfaced the new revision, its M07 source and a reassessment route. A fresh M09 check received the new revision. Only the control patient’s dose proceeded. The exercises ran separately at the service layer. The M09 due order and rule evaluator were fixtures. The rendered prescribing and bedside screens and the facility-approved review route still require observation.

**Case 3 · Partial**

An authorized specialist reassessment excludes a prior suspected allergy and a receiving pharmacy is offline. The amended record is delivered after reconnection.

**Expected outcome.** The prior assertion and exclusion rationale remain traceable, a retry is recorded and the pharmacy displays the latest status without duplicating the reaction.

**Target evidence.** The record retained append-only corrections and a scoped feed projection. An excluding specialist decision delivered after a remote pharmacy reconnects was not shown.

<a id="diagnostic-order-to-followup"></a>

## Expected diagnostic result through clinical follow-up across a change of care

**Case 1 · Failed subcheck**

A synthetic inpatient leaves before collection, and no report arrives. The configured expected-return window passes.

**Expected outcome.** The order tracker identifies the unresolved test even though no message exists. The covering clinician can establish whether it was collected, cancelled or requires further action.

**Target evidence.** After transfer before collection the order remained in the register, with zero receiving-ward tasks and no critical alert. The probe did not supply a facility turnaround or reproduce a discharge; this is a demonstrated handoff gap and a partially exercised target case.

**Case 2 · Partial**

A preliminary report is released while a final report is still expected. A clinician reviews the preliminary findings.

**Expected outcome.** The review names its version. The final report obligation retains an owner and the final version creates its own review even if preliminary actions were completed.

**Target evidence.** The released amendment retained its original lineage. The team did not independently review preliminary and final versions in separate owned queues.

**Case 3 · Partial**

The ordering clinician rotates off service and the old inbox records a read receipt. A clinically significant amendment arrives for a closed encounter.

**Expected outcome.** The amended version reaches the covering clinician; the receipt, review, communication attempts and action outcome are distinct. The old action cannot complete the amended review.

**Target evidence.** Version lineage and a scoped clinician read ran separately. Read receipts, off-service coverage, patient contact and closure of the amended review were not joined.

**Case 4 · Partial**

An unmatched report arrives from an outside laboratory. No patient-order combination can be verified.

**Expected outcome.** The report is quarantined to a reconciler and the real expected order stays open. No result or review appears in an unrelated chart.

**Target evidence.** The lab verified a correlated inbound submission and its replay. An unmatched external report reconciled without closing a separate expected order remains untested.

**Case 5 · Partial**

The order crossed facilities; a final report arrives after the encounter closes and its original ordering clinician cannot be reached. A tracking investigation is open and an unverified death flag or contact suggestion also arrives.

**Expected outcome.** The result reaches a covered work queue. A clinician verifies identity and the recorded death before choosing the contact or post-death disposition. The system sends no automatic reminder to a shared account on the strength of an unverified status change.

**Target evidence.** Death and departure are authorized ADT dispositions. A cross-facility late report plus unverified death/contact information did not traverse a covered queue and a real notification adapter.

<a id="ward-deterioration-and-rapid-response"></a>

## Acute deterioration, rapid response and reassessment on the ward

**Case 1 · Awaiting replay**

A family reports an acute change and no complete observation set exists. The bedside or family route is used during a network outage.

**Expected outcome.** The urgent call can proceed immediately. On recovery a single response episode retains the original call time and reporter, actual response and later entry time.

**Target evidence.** Emergency intake exists, but no offline family-initiated rapid-response call and later reconciliation were run.

**Case 2 · Partial**

The first responder acknowledges remotely but does not attend. The local response interval expires or the patient worsens.

**Expected outcome.** An unresolved response remains visible to the current care team; the alternate team and contact channel are recorded. Acknowledgment produces no fabricated examination.

**Target evidence.** The nursing task timer retains policy and issues one escalation. Real attendance versus remote acknowledgement on a rapid-response episode was not demonstrated.

**Case 3 · Partial**

A transfer request is declined or delayed because there is no staffed bed. The ward clinician continues care and the next assessment falls due.

**Expected outcome.** A named team and recorded interim plan remain active. The receiving unit acquires responsibility only with verified handover.

**Target evidence.** Rejection returns referral ownership, and a designated nurse can accept a handover. Neither test tracked next assessment while an acutely deteriorating patient awaited a staffed bed.

<a id="transmission-precautions-and-transfer"></a>

## Transmission-based precautions through transport, transfer and discontinuation

**Case 1 · Failed subcheck**

A patient requires precautions on clinical suspicion while testing is pending and isolation capacity is constrained. The assigned clinician records the plan.

**Expected outcome.** The bedside team can see active requirements, the placement exception, interim measures and a responsible reviewer without waiting for a positive test.

**Target evidence.** M04 showed one occupied isolation place and zero available. M11 showed a requested diagnostic order with zero released reports. A separate, correlated three-session workbench fixture exercised an M10 signed interim plan. The bedside workbench omitted the named activity reviewer, presented a proposed revision as current before lead approval and submitted a routine text edit without the existing structured owner. SQL retained the owner on the old signed revision only. Physical delivery of precautions was outside the test.

**Case 2 · Partial**

The ADT feed arrives before the receiving team acknowledges the precaution plan. A transfer and a duplicate movement message are processed.

**Expected outcome.** The handoff remains outstanding, a fallback notifies the correct recipient and only one effective plan is active for the patient.

**Target evidence.** Duplicate bed movement and a named nursing receiver were exercised independently. An IPC precaution plan, one active revision and fallback notification have no joint trace.

**Case 3 · Awaiting replay**

A new result is negative or attributed to the wrong encounter. The interface delivers it to the IPC view.

**Expected outcome.** The current plan remains active pending authorized reassessment. The scoped team can retrieve the signed discontinuation and the precise notifications after an approved review.

**Target evidence.** Laboratory revisions and signed care plans are separate surfaces. No wrong-encounter negative result was delivered to a live precaution plan.

**Case 4 · Awaiting replay**

Transport acknowledged an earlier plan while the receiving unit is temporarily unreachable. An authorized reviewer changes the active precautions during the journey.

**Expected outcome.** The receiving team sees the latest version, fallback contact has an owner and the old receipt cannot complete the revised handoff. Clinical movement and notification evidence have distinct timestamps.

**Target evidence.** A nursing handover has a designated receiver. Transport receipt of v1 followed by an in-transit IPC revision and fallback contact was not exercised.

<a id="healthcare-associated-infection-surveillance"></a>

## Healthcare-associated infection surveillance, validation and feedback

**Case 1 · Partial**

Two laboratory messages reflect the same episode. They enter the surveillance review queue with a positive result.

**Expected outcome.** Reviewers can trace both signals to one episode. Positivity alone does not determine case status or clinician diagnosis.

**Target evidence.** Synthetic approved-condition signals required review and duplicate source signals did not create a second case. Two distinct lab messages about the same HAI episode and a clinical IPC definition were not both tested.

**Case 2 · Partial**

A numerator is available but the denominator is zero or missing for the reporting period. The IPC lead prepares a surveillance rate.

**Expected outcome.** The output identifies denominator quality and scope and does not emit a misleading zero or numeric rate.

**Target evidence.** Programme indicators distinguish unavailable data and missing mapping. The HAI numerator with a zero or absent exposure denominator was not submitted for a surveillance rate.

**Case 3 · Partial**

An included case is excluded after the unit has received a report. The correction is approved.

**Expected outcome.** The earlier classification and report are retained. Released counts and any affected recipients get a linked correction; a second transmission makes no extra count.

**Target evidence.** Approved report corrections superseded an earlier version in the outbox. The reporting unit's revised HAI exclusion and its receipt after duplicate transmission were not joined in a test.

<a id="child-safeguarding-and-safe-referral"></a>

## Child safeguarding concern, safe contact and interagency referral

**Case 1 · Awaiting replay**

A child identifies an unsafe proxy contact whose phone receives ordinary appointment messages. A clinician records a protection concern and requests follow-up.

**Expected outcome.** An authorized user can verify permitted recipients and the agreed safe channel. No automatic outreach, ordinary proxy export or shared-device preview discloses the protected content contrary to the approved local rule.

**Target evidence.** A portal route and consent decisions exist. No unsafe child proxy was tested across ordinary messages, device previews and exports.

**Case 2 · Awaiting replay**

An urgent concern arises before an electronic form is complete. Staff seek immediate help using the approved direct route.

**Expected outcome.** The incomplete form does not block the urgent call. Later documentation links original time, responder and continuing protective actions.

**Target evidence.** Emergency intake supported a provisional patient. The protection-specific immediate route, incomplete documentation and retrospective safeguarding timeline were not exercised.

**Case 3 · Partial**

A recipient returns a technical receipt and then declines the referral. The assigned professional reviews the record.

**Expected outcome.** The case remains owned and escalatable with an interim safety plan. The trace distinguishes delivery, professional response and the accepted plan.

**Target evidence.** Decline returns routine referral responsibility to the sending side. A safeguarding professional's interim safety plan and escalation against that same case were not observed.

**Case 4 · Awaiting replay**

A previously agreed contact becomes unsafe after a referral is sent, and the child reports a new immediate threat. The safeguarding professional changes the contact and activates urgent protection.

**Expected outcome.** Existing scheduled messages, portal access and authorized agency communications are reviewed against the current safe-contact plan and local rules. Urgent help can proceed and the open referral retains one accountable owner and its original case identity.

**Target evidence.** No replay revoked an unsafe contact across queued reminders and agency channels during a new immediate threat.

<a id="inpatient-antibiotic-stewardship-review"></a>

## Inpatient antibiotic review through orders, administration and transfer

**Case 1 · Awaiting replay**

A stewardship recommendation exists and its recipient is offline. The reviewer submits the recommendation a second time.

**Expected outcome.** There is one open decision for the current order and no unapproved change to pharmacy or administration records.

**Target evidence.** Prescription idempotency is implemented. An offline stewardship recommendation with duplicate receipt and unchanged administration/pharmacy records was not tested.

**Case 2 · Partial**

A prescriber changes an order while feedback is in transit. The receiving team opens the earlier review.

**Expected outcome.** The earlier version remains visible with its timestamp; the active order requires an explicit review and the stale action cannot silently replace it.

**Target evidence.** Stale medication safety revisions were refused. No stewardship recommendation was in transit when an independent prescriber changed the order.

**Case 3 · Partial**

A transfer occurs with relevant results pending. The sender records departure before the receiver accepts.

**Expected outcome.** The sender can see and escalate the pending handoff. After acceptance the receiving queue shows the correct course, result obligation and review window.

**Target evidence.** A generic handoff can be accepted, but the ward probe showed no automatic task for a pending order. A single course with a protected review window after transfer was not exercised.

<a id="chronic-care-recall"></a>

## Chronic care from recall through an assessed outcome

**Case 1 · Partial**

A person has two active goals and all administrative tasks are complete. Submit the last task while one clinical goal has no measurement and the other is explicitly unmet.

**Expected outcome.** The audit shows separate unknown and unmet outcomes. No success measure or goal is marked achieved by task completion.

**Target evidence.** Two different clinician-declared goal states survived administrative follow-up completion and a fresh read. The episode still had no recorded clinical outcome. These are clinician-entered statements in the installed revision-one package. A governed structured goal measurement or success indicator still needs verification.

**Case 2 · Failed subcheck**

An overdue patient has only a refill, portal login or scheduling action. Rebuild the register after that event and after a service restart.

**Expected outcome.** Exactly one overdue review remains with its original date, owner and next action.

**Target evidence.** One overdue review retained its responsible clinician and purpose after a service restart. The SQL DATE remained the intended calendar day. The API and receiving worklist exposed a timestamp beginning on the previous day in the UTC+1 case, failing preservation of the due date as shown to staff.

**Case 3 · Partial**

A patient transfers with a pending result. Replay a transfer request and then deliver one authenticated acceptance.

**Expected outcome.** One transfer exists. The result and its due date have an accountable named receiver or stay explicitly with the sender.

**Target evidence.** A generic clinical referral has versioned ownership. One duplicate chronic-care transfer followed by acceptance of a named patient's expected result and deadline was not replayed.

**Case 4 · Partial**

Two care workers attempt to update the same signed review. Submit the stale update after a newer version is saved.

**Expected outcome.** The conflict reaches a reviewer and the register retains the current clinical disposition and both version histories.

**Target evidence.** Concurrent revisions to a nursing plan admitted one winner. Chronic signed review conflicts were not routed to a reviewer with both histories visible.

<a id="preventive-screening-resolution"></a>

## Organised screening from offer to diagnostic or programme disposition

**Case 1 · Awaiting replay**

An invited patient declines and a second patient has an inadequate sample. Count completed screening dispositions and inspect their records.

**Expected outcome.** Neither is counted as a valid completed screen. The refusal retains the documented preference and the inadequate episode has an owned repeat.

**Target evidence.** Booking and specimen rejection have owning services. No screening denominator was derived across one refusal and an inadequate sample with an assigned repeat.

**Case 2 · Partial**

An actionable screen leads to a scheduled appointment. Let its due time pass without proof of the clinical disposition.

**Expected outcome.** The case remains visible to a named coordinator and the overdue work-up count includes it.

**Target evidence.** A deadline-based nursing queue exists. A missed booked diagnostic work-up was not shown as still unclosed for the screening coordinator.

**Case 3 · Partial**

A routine report was communicated before a material amendment arrived. Deliver the same amendment twice and inspect clinical and patient worklists.

**Expected outcome.** One new versioned review opens with corrective communication tracked. The previous report and communication remain attributable.

**Target evidence.** Superseding a report and deduplicating a transport reply were separately exercised. An amended screen did not spawn and close one corrective communication.

<a id="immunization-delivery-recall"></a>

## Immunization eligibility, delivery, recall and adverse-event reporting

**Case 1 · Awaiting replay**

An old card is imported, a second person declines and a third has a dose deferred. Inspect facility administration, stock usage and coverage tallies.

**Expected outcome.** The events are classified by provenance. Zero newly administered doses or new stock issues are attributed to those three events.

**Target evidence.** Pharmacy movement and dose issuance were exercised; importing an old card, documenting refusal and deferral were not presented to a vaccination coverage denominator.

**Case 2 · Awaiting replay**

A prior administration is entered days later. Forecast the next due item for two different products and schedule versions using synthetic approved fixtures.

**Expected outcome.** The derived disposition identifies the applicable rule and actual dose date. It cannot silently substitute the entry date or a universal interval.

**Target evidence.** The paediatric draft records child-related fields. No rule-versioned product-specific vaccination forecast from the actual dose date was observed.

**Case 3 · Awaiting replay**

The same offline administration is delivered twice; an AEFI submission subsequently times out. Reconnect and retry both records using their original identities.

**Expected outcome.** Exactly one dose and one linked report case exist. The reporting owner retains work until acknowledged, and the case records suspected association without asserting causality.

**Target evidence.** Retry of a signed exchange was exercised. An administration connected to stock, an AEFI case and a reporting owner after two offline deliveries has no target replay.

<a id="child-growth-development"></a>

## Child well-care, growth and developmental follow-up

**Case 1 · Partial**

Two siblings have visits on the same day and one has a corrected measurement. Reload both charts and review the raw observation history and trend.

**Expected outcome.** Only the intended child has the amended observation. Original method, units and provenance remain traceable and the sibling’s chart is unaffected.

**Target evidence.** Observation storage is patient scoped. The sibling correction, raw method/units and recomputed child trend were not verified together.

**Case 2 · Partial**

Caregiver concern is recorded despite a reassuring structured screen. Review the record using the responsible clinician role.

**Expected outcome.** The concern remains visible with an explicit disposition. The routine score cannot automatically reject a referral or record a diagnosis.

**Target evidence.** A separately recorded caregiver concern, a reassuring assessment and a second clinician's linked disposition remained attributable after reload. No actual scoring or referral receiver was exercised, so automated denial and independent downstream action remain open.

**Case 3 · Partial**

A child is referred to a waitlisted service. The referral receipt arrives without an assessment.

**Expected outcome.** The team can show an owner, expected response and next contact; the child cannot appear as having received an intervention.

**Target evidence.** Referrals distinguish receipt from a professional decision. A waitlisted developmental service, named next contact and intervention count were not joined.

<a id="mental-health-crisis-continuity"></a>

## Mental-health crisis handover and continuity after the encounter

**Case 1 · Partial**

An urgent handover request reaches a queue but no clinician accepts. Advance to the locally approved deadline.

**Expected outcome.** The sending team retains active responsibility and an escalation event identifies who is acting now. The discharge view cannot show an accepted handover.

**Target evidence.** Referral decline and task escalation were exercised. No urgent psychiatric handoff stayed on the discharge view through its configured expiry.

**Case 2 · Awaiting replay**

A remote responder cannot complete a direct assessment before emergency handover. Record an urgent handover using locally authorised emergency procedures.

**Expected outcome.** The receiver sees the known concern and explicit assessment limits; no synthetic clinical score or completed assessment appears and transfer is not delayed for a form.

**Target evidence.** A psychiatric draft and emergency intake are present. No urgent remote transfer was exercised with an explicit incomplete mental health assessment presented to the receiver.

**Case 3 · Awaiting replay**

The patient designates a private contact channel and a proxy also has portal access. Attempt a missed-contact notification and inspect the proxy-visible view and notification metadata.

**Expected outcome.** Only policy-authorised contacts and fields are exposed; the clinician can see a safe retry or escalation task with its clock.

**Target evidence.** A psychiatry definition and a portal implementation exist. Safe contact preference, proxy visibility and an overdue confidential follow-up were not tested together.

**Case 4 · Awaiting replay**

A message has a delivery receipt but the patient has not been assessed again. Calculate follow-up completion.

**Expected outcome.** Zero completed clinical follow-ups are attributed to the message and a responsible team owns the unresolved case.

**Target evidence.** The psychiatry definition is design-only evidence. No delivered message was compared with the clinical follow-up count and unresolved accountable staff member.

<a id="home-palliative-continuity"></a>

## Palliative and home-care plan through delivered care and escalation

**Case 1 · Awaiting replay**

A home-care enrollment exists and a visit has been scheduled. Count delivered home visits without a dated provider contact.

**Expected outcome.** The count is zero. The missing visit is shown with an owner and due date.

**Target evidence.** Scheduling and a palliative design exist. No no-contact scheduled visit was reconciled against an actual provider visit and an overdue home queue.

**Case 2 · Partial**

A caregiver reports they cannot sustain the plan. Record symptom/support escalation but leave receiving-team acceptance blank.

**Expected outcome.** The sending team still owns escalation; current preferences and the contingency plan remain visible to authorised staff.

**Target evidence.** A rejected referral returns to the origin. The caregiver's inability to sustain care and continued visibility of current preferences were not tested after escalation.

**Case 3 · Partial**

A verified death is received twice. Reconcile future appointments and family contact preferences.

**Expected outcome.** Active patient recall is suppressed with an audit trail. At most one appropriately authorised family support task is created; consent and unresolved administrative or clinical follow-up are preserved.

**Target evidence.** Authorized death and bed release were tested. Duplicate death events, patient reminder suppression, permitted family support and retained open obligations were not reconciled.

<a id="rehabilitation-functional-review"></a>

## Rehabilitation goals, delivered interventions and functional reassessment

**Case 1 · Partial**

Every scheduled therapy session is administratively complete but no repeat functional observation exists. Review outcomes.

**Expected outcome.** The record preserves missing or unknown outcomes and an attributable clinical disposition. Session count cannot set a goal to achieved.

**Target evidence.** Two M17 follow-ups coded for therapy were marked complete, and a fresh read found no outcome and one unchanged baseline assessment. A clinician recorded an attributed unknown outcome. A separate clinician-authored achievement assertion needed no linked repeat measure under the synthetic configuration. The actual P08 revision-two clinical definition remains unapproved. A physically delivered therapy session, governed goal evidence and local clinical review remain unverified.

**Case 2 · Failed subcheck**

A person requires an accessible delivery arrangement. Record a missed appointment and then the agreed alternative.

**Expected outcome.** The missed session never counts as therapy delivered. The accommodation, revised owner and future review can be recovered after reload.

**Target evidence.** A missed session remained missed, and a request to change it to completed was refused. The replacement follow-up and documented accommodation could be reloaded. SQL retained 11 December, but the API and both the Chromium worklist and detail screen displayed a timestamp beginning 10 December in the UTC+1 case. Physical therapy delivery remains unverified.

**Case 3 · Partial**

An outgoing referral includes an assistive-device or community support need. Try to close the handover without receiver confirmation.

**Expected outcome.** The outgoing team retains an owned pending task and deadline; the record identifies any outstanding equipment and the incoming service once it accepts.

**Target evidence.** A referral can return to its sender. The assistive-device need, receiving therapy service and outstanding deadline were not followed together.

<a id="anaesthesia-and-post-anaesthetic-recovery"></a>

## Anaesthetic assessment, monitored recovery and onward transfer

**Case 1 · Partial**

PACU signed for a patient who subsequently develops a new concern. An operator tries to reuse the earlier clearance for ward transfer.

**Expected outcome.** The prior clearance is invalidated; timing, reassessment, accountable clinician and actual receipt can be retrieved.

**Target evidence.** A rostered ward receiver could retrieve a pending recovery handoff. A revoked grant prevented acknowledgment. The receiving action on the old request was refused while a recovery criterion was unmet, then accepted after actual reassessment. The test did not establish a new separately signed clearance that superseded the earlier clearance.

**Case 2 · Partial**

The destination has reserved an ICU bed but cannot receive the patient yet. The transport team opens the handover.

**Expected outcome.** The sender retains identifiable coverage and monitoring obligations until the actual receiving team accepts.

**Target evidence.** Tests prove who can accept a nursing handover and who can move a patient. A reserved ICU bed, an unavailable receiver and continuing PACU monitoring were not linked.

**Case 3 · Partial**

An urgent case starts under a temporary identifier during downtime. The record is reconciled after service returns.

**Expected outcome.** The timeline preserves who provided care and which checks were deferred, reconciles identity once, and leaves unrelated cases unchanged.

**Target evidence.** Provisional emergency intake was exercised. No downtime theatre case was reconciled with deferred checks, provider timing and the final unique patient identity.

<a id="small-sick-newborn-unit"></a>

## Small or sick newborn admission, neonatal-unit care and transition

**Case 1 · Partial**

One twin is ready to leave while the other requires monitoring. The first infant is discharged to the caregiver.

**Expected outcome.** Only the first infant's episode ends. Its outstanding results and follow-up remain owned. The second infant remains visible on the neonatal team list.

**Target evidence.** Adult/general ADT disposition is independently confirmed. Twin-specific discharge with separate pending tests and continued newborn-unit team visibility was not exercised.

**Case 2 · Partial**

An outborn infant requires transfer before birth documentation is available. The first unit declines and a second unit receives the infant under a provisional identifier.

**Expected outcome.** One infant has a traceable sequence of accountable teams with provisional identity, declined referral, transport and actual recipient receipt.

**Target evidence.** Provisional identity and returning a declined referral were separately tested. Reassignment of the same outborn infant across two recipient teams and transport was not traced.

**Case 3 · Partial**

A newborn dies while an investigation is outstanding. The death is recorded on that infant's episode.

**Expected outcome.** Family communication and review have owners, the pending test is explicitly dispositioned and a sibling's care is unaffected.

**Target evidence.** Death and a missing order after bed transfer were separately exercised. No newborn death closed or reassigned a result while protecting the surviving sibling's case.

<a id="antenatal-programme-to-birth-handover"></a>

## Antenatal enrolment, time-bound investigations and pregnancy disposition

**Case 1 · Partial**

A result for the previous pregnancy and an outstanding order for the current pregnancy both belong to the same person. The birth team accepts the current handover.

**Expected outcome.** The earlier result cannot settle this order. The current order has a visible owner after transfer, and a matched late report reopens review.

**Target evidence.** The programme suite bound a synthetic prevention delivery to an obstetric episode. A previous pregnancy result versus a current missing order, receiving acceptance and late result were not joined.

**Case 2 · Awaiting replay**

Safe contact is unavailable after a missed appointment. Staff attempts fail or an unsafe proxy offers to receive messages.

**Expected outcome.** Outreach remains owned with a due time, no unauthorized details are sent and the case retains its original due date.

**Target evidence.** No missed antenatal contact was retried via an unsafe proxy while retaining the original deadline and suppressing sensitive content.

**Case 3 · Partial**

The first recorded event is an urgent presentation before enrolment. Staff initiate transfer with incomplete dating or no formal antenatal booking.

**Expected outcome.** The urgent route is available, records a responsible clinician and tracks receiver acceptance without requiring completion of routine forms.

**Target evidence.** ED intake reached a provisional encounter. An unbooked antenatal emergency did not traverse clinical transfer and recorded recipient acceptance in the same test.

**Case 4 · Awaiting replay**

A verified pregnancy loss is entered. The system updates a scheduled contact due next week.

**Expected outcome.** Inapplicable routine reminders stop for this pregnancy while appropriately assigned follow-up, confidential communication and outstanding results remain traceable.

**Target evidence.** Pregnancy loss was not replayed against a pre-existing scheduled reminder, outstanding result and confidential follow-up.

<a id="postnatal-dyad-and-separate-dispositions"></a>

## Postnatal maternal and newborn care with independent destinations

**Case 1 · Partial**

A mother is ready for discharge, one twin remains in neonatal care and one twin is home. Staff record the mother's departure and follow-up.

**Expected outcome.** The mother, hospitalized infant and discharged infant retain separate status, teams, outstanding items and contact evidence.

**Target evidence.** Individual ADT dispositions were exercised. No joined mother/two-infant case verified all three worklists and pending items following different departures.

**Case 2 · Awaiting replay**

A home worker cannot reach the patient and has an unapproved shared telephone number. A relative calls requesting clinical details.

**Expected outcome.** The assigned worker still owns follow-up. Disclosure and contact follow the recorded consent and safety plan, with an approved alternate route where available.

**Target evidence.** Protected patient/portal APIs exist. No community worker attempted follow-up on an unapproved shared phone during a relative's request.

**Case 3 · Partial**

A newborn dies after its twin has transferred. Death is reconciled across maternity and community lists.

**Expected outcome.** Only the deceased infant's routine recalls are ended. Appropriate family support is offered and the surviving twin's contact, clinical records and pending tests remain open.

**Target evidence.** Patient-scoped disposition was tested. No twin death propagated to community recall while the surviving infant's result and named team stayed open.

<a id="systemic-antineoplastic-treatment-cycle"></a>

## Systemic antineoplastic therapy from cycle authorization to toxicity follow-up

**Case 1 · Partial**

An oncology product is prepared and then the prescriber places its cycle on hold. An old barcode or offline worklist is used at administration.

**Expected outcome.** The stale version cannot release treatment. The pharmacy and administration lists agree on hold, physical product disposition and who must reconcile it.

**Target evidence.** A generic release after a medication safety change is fenced. A prepared oncology product, a new cycle hold and a stale bedside barcode were not reconciled with actual product disposal.

**Case 2 · Awaiting replay**

A patient has two ordered components and only part of the first is delivered before an interruption. The team records the incident and a later reviewer reopens the plan.

**Expected outcome.** Actual delivered, withheld and remaining components have distinct status. Any future exposure requires documented review. No automatic replacement or next-cycle authorization is issued.

**Target evidence.** The installed episode can reload a clinician's interruption note with planned, documented-as-delivered, withheld and remaining quantities. These values were entered as narrative. No independent administration or stock ledger established the physically delivered amounts for this case.

**Case 3 · Partial**

A home medicine is delivered but the patient cannot be reached to confirm use. The shipment receipt arrives twice.

**Expected outcome.** Deduplication preserves one supply record. Intake remains unknown and active outreach or review stays with a named team.

**Target evidence.** Pharmacy dispensing/replay was tested. A repeated home delivery receipt did not traverse oncology adherence, unknown exposure and assigned outreach.

**Case 4 · Partial**

A concern arrives after the treatment record was closed. An out-of-hours clinician accepts the patient.

**Expected outcome.** Prior cycle and actual exposure are visible, urgent care receipt is documented and the next oncology review remains owned.

**Target evidence.** A different reader could retrieve the clinician's recorded interruption and exposure statement after closure. New assessment and follow-up writes on the closed episode were refused. Actual delivery evidence, a newly assigned after-hours obligation and its receiving clinician remain open.

<a id="dialysis-prescription-session-and-handover"></a>

## Dialysis prescription, delivered treatment and missed-session follow-up

**Case 1 · Awaiting replay**

A dialysis appointment was booked but no treatment was recorded. Billing or a schedule reconciliation marks the appointment attended.

**Expected outcome.** The treatment remains undelivered or unverified. Renal outreach retains a current owner and the scheduler cannot synthesize a completed session.

**Target evidence.** A review-only dialysis draft exists. A booking or billing event was not reconciled against actual renal treatment and outreach ownership.

**Case 2 · Awaiting replay**

A machine stops mid-session and sends the same closing message twice. The ICU or dialysis team reconciles the interrupted course.

**Expected outcome.** One actual treatment has documented delivered intervals and a separately authorized continuation or disposition. A booked duration cannot overwrite it.

**Target evidence.** No dialysis machine closing message, duplicate or partial-session reconciliation was available in the executed target suites.

**Case 3 · Awaiting replay**

A home device is offline but a patient reports completing exchanges. The missing upload is later restored.

**Expected outcome.** The sources are reconciled for the correct patient and exchanges without duplicate treatments. Uncertain delivery remains identifiable to the renal team.

**Target evidence.** General exchange retry does not demonstrate reconciliation of home dialysis device intervals against patient-reported exchanges.

**Case 4 · Partial**

A patient with a concerning access finding is referred while transport is delayed. A dispatcher acknowledges the transfer request.

**Expected outcome.** The sending team still owns coverage until actual clinical acceptance. The destination receives the prescription revision, access concern and actual or uncertain delivered treatment.

**Target evidence.** Referral rejection and escalation were exercised; a patient with an access finding, delayed transport and a prescription/session summary was not received by a renal service.

<a id="hiv-programme-continuity"></a>

## HIV programme linkage, retention and transfer

**Case 1 · Awaiting replay**

A shared phone is explicitly unsafe for HIV communications. A review becomes overdue and a worker retries outreach.

**Expected outcome.** The message feed contains zero prohibited sends. The confidential team queue still shows the original due item and safe contact disposition.

**Target evidence.** The infectious-diseases draft is not HIV programme activation. No unsafe telephone suppression and preserved original overdue item were demonstrated.

**Case 2 · Partial**

Two copies of a reactive screening message arrive for an unlinked episode. The service replays the second event.

**Expected outcome.** There is one identity-scoped confirmation task and zero new confirmed enrollments until an authorized decision is recorded.

**Target evidence.** Duplicated synthetic surveillance signals can require a reviewer. No reactive HIV screen produced a confirmation task with zero premature confirmed enrolments.

**Case 3 · Partial**

A receiving site has acknowledged transport of a referral but has not accepted responsibility. The sending service discharges its encounter.

**Expected outcome.** The sender retains the outstanding programme work. Only a matching receiving acceptance changes its owner.

**Target evidence.** The sender can regain a generic referral after refusal. Receipt of an HIV transfer without clinical acceptance was not exercised against outstanding programme work after discharge.

<a id="tb-programme-continuity"></a>

## Tuberculosis evaluation, programme handover and outcome reconciliation

**Case 1 · Partial**

An evaluation has an overdue external test and the patient changes facility. The sender closes the encounter.

**Expected outcome.** One owned outstanding test persists with patient, episode, deadline and an accepted handoff if assigned elsewhere.

**Target evidence.** A generic order remained visible following bed movement; the receiving ward had zero tasks. An external TB investigation crossing facilities with original deadline and accepted owner was not executed.

**Case 2 · Partial**

Two facilities receive a transfer duplicate for one open TB episode. The same receiver retries acceptance.

**Expected outcome.** The programme reconciles the original and receiving identifiers. Transfer cannot double count the case or assign a successful treatment outcome.

**Target evidence.** Signals and exchange commands were deduplicated. This did not reconcile the two facilities' TB identifiers with a single transfer and treatment-outcome count.

**Case 3 · Partial**

A later signed assessment changes the reported outcome. The programme sends its corrected report.

**Expected outcome.** Original evidence is retained, the versioned correction is reconciled with the receiver, and a failed submission remains retryable.

**Target evidence.** Superseding programme report and retry paths ran with synthetic conditions. No later signed TB treatment assessment completed this entire reporting and receiving workflow.

<a id="public-health-outbreak-investigation"></a>

## Outbreak signal verification, incident coordination and closure

**Case 1 · Partial**

Two submissions describe one clinical case and one report is later reclassified. The incident dashboard refreshes after both submissions and the correction.

**Expected outcome.** The case is counted once within the applicable definition. The revised aggregate exposes its reporting version and the original is auditable.

**Target evidence.** Duplicate signals and a late revised aggregate were exercised in distinct programme tests. Two independent submissions for one case plus reclassification were not inspected on the same incident dashboard.

**Case 2 · Partial**

A required destination cannot receive a notice during a provisional response. A retry also fails.

**Expected outcome.** An alternate notification task, owner and due time remain visible. Clinical escalation can proceed independently.

**Target evidence.** A failed programme exchange could be retried or quarantined. An alternate notice task with an owner and deadline during an active provisional outbreak response was not exercised.

**Case 3 · Awaiting replay**

An incident satisfies closure criteria while a patient still needs follow-up. The authorized lead stands down the incident.

**Expected outcome.** The post-incident surveillance and individual patient follow-up queues each retain their assigned work.

**Target evidence.** Surveillance case revisions exist. No authorized incident stand-down showed separate retained post-incident surveillance and individual patient worklists.

<a id="clinical-nutrition-delivery"></a>

## Clinical nutrition from screening through delivered support and reassessment

**Case 1 · Partial**

Two patients have similar nutrition orders but one has a newly held route. A cached worklist attempts to document delivery using the earlier plan.

**Expected outcome.** The held patient has zero new deliveries. The unaffected order remains usable and an authorized reviewer can see the outstanding safety decision.

**Target evidence.** A changed diet/allergy held only affected undelivered meals and revoked orders blocked delivery. The tested service concerns meal/tray delivery. A held feeding route, unchanged patient and outstanding safety decision on one cached clinical feeding list remain unverified.

**Case 2 · Partial**

Part of a scheduled feed was delivered before interruption. The team reconciles intake and revises the plan.

**Expected outcome.** Actual delivery is preserved once, the undelivered amount remains explicit, and the signed replacement order reaches the bedside.

**Target evidence.** Existing meals and signed order revisions survived amendments in separate cases. No partial feed reconciled actual and remaining quantities into a replacement bedside plan.

**Case 3 · Partial**

A discharge order exists but home supplies and trained support have not been confirmed. The sender attempts to mark transition complete.

**Expected outcome.** The unresolved requirement and named interim owner remain visible until the receiving service establishes the safe plan.

**Target evidence.** The discharge feed held undelivered meals. No home-services acceptance or proof of supplies/training was required by the exercised kitchen workflow.

<a id="wound-and-pressure-injury-care"></a>

## Wound identification, pressure-injury prevention and healing review

**Case 1 · Partial**

One person has two wounds and a healed assessment identifies only the left heel. The nurse signs the assessment and reloads the community queue.

**Expected outcome.** Only that site can close; the other lesion retains its plan, status and review date.

**Target evidence.** A left-heel correction retained its original record and the right ankle's separately linked follow-up remained open. Overall episode closure was refused while work remained pending. The revision-one assessment holds clinician-entered site references. Independently governed lesion-level closure remains open.

**Case 2 · Partial**

The patient declines photography and the wound has concerning findings. The nurse initiates urgent review without an image.

**Expected outcome.** The clinical handoff is available with the site and findings. No image, false consent or completed transfer is recorded.

**Target evidence.** The record retained an explicit refusal of photography and the site's clinical findings. Linking an unverified external referral was refused and added no order link. A receiving urgent referral team and its acknowledgment remain to be traced.

**Case 3 · Partial**

Routine repositioning was logged while a skin review was missed. The day summary is finalized.

**Expected outcome.** The completed interventions and overdue assessment remain distinct, and no healing status is inferred.

**Target evidence.** A task may age independently of a signed plan. Completed repositioning, an overdue skin review and a persistent unassessed wound outcome were not joined.

<a id="oral-and-dental-care"></a>

## Oral assessment, site-specific dental care and specialty referral

**Case 1 · Awaiting replay**

Two tooth numbering systems give a distinct meaning to one number. An external plan is selected for a procedure without notation reconciliation.

**Expected outcome.** The procedure remains on site hold, the source survives, and the alternate site can receive no treatment record.

**Target evidence.** The installed episode retained an external tooth identifier with unspecified numbering system. A generic treatment-follow-up state was reachable, with zero order links and no patient outcome. No dental procedure entry point was exercised to prove site reconciliation before treatment.

**Case 2 · Partial**

An urgent case needs a receiving facility that initially declines. The user sends a second referral.

**Expected outcome.** The original urgent obligation and elapsed time remain visible until actual clinical acceptance, with all attempted destinations retained.

**Target evidence.** Refusal returns ownership to the sender; proof of elapsed time across a second destination for one dental emergency was not exercised.

**Case 3 · Partial**

An oral lesion referral has a booking and no specialist report. Scheduled review becomes due.

**Expected outcome.** A named clinician sees an unresolved diagnostic task until the lesion-specific decision and next action are documented.

**Target evidence.** A scoped order remains visible independently of its report. There was no tooth/lesion-specific unresolved diagnostic task after a booking passed its due date.

<a id="prehospital-dispatch-and-handover"></a>

## Emergency dispatch, prehospital disposition and receiving handover

**Case 1 · Awaiting replay**

Two victims share an incident number but only one is transported. The receiving clinician accepts the arriving patient.

**Expected outcome.** One patient-specific handover is created. The other person's disposition and response owner remain independent.

**Target evidence.** The ED register can accept an arrival. No shared incident was forked into independent patient-specific EMS dispositions for two victims.

**Case 2 · Partial**

The crew arrives during an information-system outage and hands over verbally under local policy. Paper and electronic records later reconcile twice.

**Expected outcome.** The time, source and actual handover recipient survive in a single encounter. Replay cannot create a second transfer.

**Target evidence.** Provisional ED identity and named ward handover were exercised separately. The same verbal EMS transfer was not reconciled twice against its original time and receiver.

**Case 3 · Awaiting replay**

A crew reports a patient could not be found. A supervisor reviews the event.

**Expected outcome.** The record cannot show patient assessment, refusal or hospital acceptance without their respective evidence.

**Target evidence.** An ED encounter is distinct from an ambulance dispatch. No supervisor adjudicated a person-not-found incident against assessment, refusal and acceptance records.

<a id="organ-donation-coordination"></a>

## Donor referral, independent authorization and traceable disposition

**Case 1 · Awaiting replay**

A living donor privately withdraws after scheduling and before the procedure. The recipient team opens its worklist.

**Expected outcome.** The planned action cannot proceed, affected tasks are cancelled, and the restricted withdrawal reason is not disclosed through recipient-facing records.

**Target evidence.** A privacy decision surface exists. No living donor withdrawal cancelled recipient work while concealing the donor's reason from recipient-side staff.

**Case 2 · Awaiting replay**

Two organ records share a donor and only one has a mismatched handoff label. A coordinator attempts batch reconciliation.

**Expected outcome.** The affected record remains on hold. Each organ retains its own trace and disposition, and other records cannot supply its receipt.

**Target evidence.** A laboratory specimen's identity is checked. No organ allocation inventory, organ-specific custody or mismatched donation handoff label was exercised.

**Case 3 · Awaiting replay**

The donor referral is present but evidence of lawful authorization or independent death determination is absent. A user attempts to authorize a deceased-donor plan.

**Expected outcome.** The action is blocked and auditable while independent donor and family care continue.

**Target evidence.** ADT can register a death independently. It did not prove donation authority, independent determination or continuing family care through a blocked donor plan.

<a id="transplant-recipient-continuity"></a>

## Transplant candidacy, offer verification, surgery and lifelong follow-up

**Case 1 · Awaiting replay**

The proposed recipient agrees to an offer, then withdraws before surgery. The coordinator attempts to record the scheduled procedure as performed.

**Expected outcome.** No implant is recorded. The offer disposition, patient plan and organ-specific network notice are reconciled.

**Target evidence.** Booking and clinical procedure are independent concepts. No withdrawn organ offer held a scheduled implant or notified the organ-specific network.

**Case 2 · Awaiting replay**

Two recipients with the same name have separate organ offers. A final check receives the other recipient identifier.

**Expected outcome.** The verification hold is visible at theatre and network interfaces. Neither implant nor recipient link exists.

**Target evidence.** Scoped patient placement is a transversal control. No theatre/network organ-offer mismatch tested two same-name transplant recipients.

**Case 3 · Partial**

A discharged recipient reports loss of access to an essential medicine. The local clinic forwards a message but the transplant team does not acknowledge it.

**Expected outcome.** The sender retains an actionable escalation with backup coverage until a named clinician accepts and assesses it.

**Target evidence.** Referral ownership and medication safety were exercised. No transplant coordinator kept backup responsibility for an essential medicine access failure until a qualified receiver assessed it.

<a id="sexual-violence-care-and-forensic-continuity"></a>

## Survivor-centred clinical care, optional forensic services and safe follow-up

**Case 1 · Awaiting replay**

A survivor accepts care and declines forensic collection and police contact. The clinician completes the visit.

**Expected outcome.** The clinical plan and protected follow-up are actionable, and no specimen, external disclosure or completed police referral is inferred.

**Target evidence.** No survivor consent split between clinical care, forensic collection and disclosure was replayed through independent care and protected follow-up paths.

**Case 2 · Awaiting replay**

A stored item has consent to retain but no authority to release to a third party. An external release is requested or retried.

**Expected outcome.** Access is restricted; the item stays with its recorded custodian, and an actual approved transfer requires distinct lawful authority and receipt.

**Target evidence.** A routine lab specimen can be tracked. No lawful forensic release, custodian identity and actual custody receipt were tested after refusal or duplicate request.

**Case 3 · Awaiting replay**

A child’s authorized portal proxy is identified as unsafe after referral. An automatic appointment reminder is scheduled.

**Expected outcome.** The unsafe route is suppressed, case ownership continues in the restricted queue and any disclosure required by law has its own accountable decision.

**Target evidence.** No unsafe proxy was removed across an already-scheduled appointment reminder while a protection professional retained case responsibility.
