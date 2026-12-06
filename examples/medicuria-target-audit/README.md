# MEDICURIA patient journey audit

The clinical implementation reviewed was [opeshealth/medicuria at 7318e87](https://github.com/opeshealth/medicuria/tree/7318e87a70b958aef6c0b5c2ebc947f5987ce04c). The proposed referral repair is [draft PR 537](https://github.com/opeshealth/medicuria/pull/537). A separate broken triage regression fixture has [draft PR 538](https://github.com/opeshealth/medicuria/pull/538). Both use synthetic inputs. Neither draft establishes deployment or clinical acceptance.

## Coverage of the 103 clinical acceptance cases

Open the [readable audit by pathway](coverage.md) to see all 103 cases, including which checks remain outstanding. Each entry gives the expected result and the observed boundary. Regenerate it from the register with `python3 examples/medicuria-target-audit/render_coverage.py`.

The [case-by-case register](clinical-acceptance-register.json) reproduces the exact inputs, actions and expected outcomes for all 103 canonical cases across 31 pathways. On the pinned target, two cases met their full synthetic service-level expectations, 62 have an exercised component, 35 await replay, and four contain a failed subcheck. The four involve a laboratory handoff after transfer, two specialty follow-ups affected by the same calendar-date defect, and the active bedside precaution plan's named reviewer. [Bedside case](bedside-care-plan.md) The [next-evidence index](remaining-evidence.md) names the missing record, receiving team or external observation for each awaiting case. Each row identifies its clinical boundary and points to a specific test method, source file or runnable probe. Code and form availability alone do not establish that the hospital can deliver that service.

Additional native runs passed 76 nutrition tests, 69 programmes tests and 75 further clinical-core tests covering allergies, medication reconciliation, observations and nursing. The default specialty suite passed 23 cases and skipped three opt-in tests. In four additional PostgreSQL runs, all three then passed, with typed records exercised under two database owners. The register separates these repeats. It also identifies which specialty packages appear as design-only definitions.

## What ran

The workbench and browser-facing tests used Node 24.22.3. The application services used Java 25.0.5.1 and PostgreSQL 18.6 on loopback. A disposable clinical database received 159 checked-in migrations and runtime authorization overlays. The referral and pharmacy integration suites used separate synthetic databases. Their tests exercised service-defined, restricted database roles. Some individual cases are unit tests, some use the service directly and others use loopback HTTP. The [case inventory](results.json) identifies the suites and counts. The initial 28 web suites recorded 180 passes and one dependency-related skip. After installation, the repeated dashboard suite passed all 12 cases, including the server-rendered screen, bringing the distinct passing baseline checks to 181. The native Java suites passed 77 clinical, 72 pharmacy and 45 referral tests with zero skips. The 18 candidate web and contract checks overlap the baseline suite.

| Journey | Observed | Outstanding evidence or limitation |
|---|---|---|
| Registration and emergency intake | Scoped identity and check-in tests ran. The emergency HTTP/PostgreSQL suite and integrated triage flow exercised a provisional patient, emergency arrival and persisted case. | The facility’s configured front desk, actual queue screens and human response to an emergency were outside these runs. |
| Triage to a receiving clinician | Real application tests followed priority review, reassessment, assignment, acceptance and closure. Separate payment and consultation eligibility domain tests passed 21 and 8 assertions. The old in-memory routine journey could no longer reach closure because its assessor also tried to set clinician priority. The production guard correctly refused this action. PR 538 supplies an independent actor and explicitly checks the refusal and the corrected Java journey passed 13 assertions and recorded 14 events. | The standalone OPES Triage server is audited separately. This MEDICURIA test did not exercise the hospital’s payer integrations. A test of this fixture cannot establish a witnessed clinician encounter. |
| Consultation, documentation and worklists | The encounter worklist and note documentation cases passed on PostgreSQL; the Node suites also exercised a clinical workspace handoff for a synthetic subject. | Signing a note alone does not prove a requested investigation or onward referral was performed. These suites used independent fixtures. |
| Diagnostic order, specimen, result, report and critical notice | Laboratory suites exercised service methods, HTTP, a restricted doctor read, verification, reporting, critical notification and relay behavior. The separate two-ward probe deliberately omitted one report. | A timed, accepted chase for the order that produced no report could not be shown in the tested worklists. See below. |
| Prescription, release and dispensing | The pharmacy suite included real inventory and release operations, scoped database integration, loopback HTTP, and an M13 release adapter against an actual M08 harness. | An external patient, prescriber or pharmacy interface was not involved. An independently witnessed physical handover requires facility evidence. |
| Inpatient admission, transfer and discharge | ADT tests checked ward privileges, admission authority, consent, transfer refusal/recovery, independently confirmed disposition and bed release. Exercised outcomes included authorized discharge, departure against advice and death. | A committed bed movement does not identify the clinician who accepted every outstanding result. Downstream discharge instructions, patient understanding and actual follow-up need their own checks. |
| Referrals and lost replies | The original TypeScript client produced two command keys for one clinical intent. The candidate reuses the first key, preserves only opaque intent metadata in the browser, detects conflicting edits, checks server-derived identity scope and reconciles or retires the key atomically. Reconciliation racing the original and actor isolation ran against PostgreSQL. | A draft PR, a fresh browser installation and clinical release are distinct milestones. Validate simultaneous sign-in changes, clinical handover across two independently administered sites, and worklist outcomes when a device or browser profile is lost. |

## One patient, two wards, two orders and one missing report

The [Java probe](AuditTransferredOrder.java) uses the actual lab and bed services with the upstream project's synthetic laboratory fixture. It configures one synthetic test with different proposer and reviewer identities, places an inpatient, creates two distinct orders for the same patient and encounter, collects and verifies the control order and releases its report. A bed move commits to a different ward. A separately scoped clinician then reads the outstanding order, released reports, specimen worklist and critical alert register. A nursing reader opens the receiving ward’s own encounter task list.

| Observation on the target build | Result |
|---|---|
| Bed change committed | Yes |
| Expected orders, released control reports, reports for the outstanding order | 2, 1, 0 |
| Outstanding order visible in the scoped order register | Yes |
| Outstanding order on the received-specimen bench | No |
| Open critical-result alerts for this patient's restricted reader | 0 |
| Open nursing tasks for this encounter in the receiving ward | 0 |
| Named receiver accepted a deadline-bound chase for that missing result | Unverified |

The bench is intended for received specimens. Critical alerts are raised for eligible result events. The material finding is that neither normal exclusion initiated or evidenced a chase for this patient on the tested paths. The cross-module probe uses the existing bed-movement service with synthetic fixtures. The ADT privilege and consent gates were separately exercised in upstream suites. The clock offset in the fixture is arbitrary. No facility-approved expected turnaround, external scheduler, phone handover or live notification consumer was supplied. An application-wide assertion about every hospital’s follow-up process would exceed this evidence. [Proposed correction and acceptance](expected-result-repair.md)

## One missing home medication and an independent prescriber

[Medication reconciliation case 1](AuditMedicationReconciliation.java) exercised the pinned M08 clinical-core application on a real PostgreSQL 18.6 instance, with a history preparer, a separate reviewing prescriber and a third patient-scoped read-only actor. The receiving encounter already had one authorized formulary order. The history comparison included the other drug reported at home and the actual prescribed order with its reference. The home drug was absent from the receiving orders.

The prescriber attempted confirmation with no resolved disposition and received HTTP 409 with `unresolved_lines`. The independent reader could still retrieve both records, the unresolved discrepancy and the order reference. The prescriber returned the comparison for correction, then confirmed the replacement after review. A fresh read recovered the original comparison, the reviewer, the reported drug, its source, the retained STOP action and the full rationale. The receiving order list still contained exactly its original order.

The probe used the actual medication HTTP handler, scoped PostgreSQL transactions and normal application decision logic. The synthetic fixture supplied identities, a formulary resolver and a rule evaluator. This is an API-level result. The rendered EHR screen and the usability of its controls require separate observation.

## An allergy update in two patients with the same surname

Two synthetic patients shared a surname and each had an active medication order. One had a confirmed intolerance. A clinician recorded an unconfirmed allergy for the other patient. M07 returned the two distinct types and verification statuses. The first patient’s change placed exactly one active order on the M08 reassessment list and identified the changed allergy input. The control profile and order details matched the pre-change reads. A session scoped only to the control patient saw zero reassessment items. This met all predicates of the first allergy case at the application service layer. [Paired-chart probe](AuditSimilarNameAllergy.java)

For the second case, a prescribing assessment predated the reaction. The subsequent authorization returned `stale_revision` and produced zero authorization rows for that draft. A fresh assessment observed the new revision. In a separate M09 exercise, an actual M07 update followed a bedside check. M09 refused the old check both with the old revision and with a substituted current revision. Zero target dose records were written. A new check referenced the new revision, and the unaffected control’s check could still proceed. M09 used its native fixture for ordered doses, eligibility and medication content. The rendered prescribing and bedside screens and the local review route still need observation. [Bedside probe](AuditBedsideAllergy.java)

## Rehabilitation follow-up completion and clinical outcomes

At the pinned baseline, two synthetic therapy-purpose follow-ups were completed through the M17 specialty HTTP API. On a separate read, the patient’s episode still had its initial functional assessment, no outcome and a status of `TREATMENT_FOLLOWUP`. A read-only user’s attempt to close returned 403. A clinician’s closure with an empty outcome returned 422. A separate clinical reviewer recorded `UNKNOWN` with the reason that there was no repeat functional observation. An independent read preserved both fields, the closing clinician and the close time. The second patient’s episode was unchanged.

In a separate episode with only a baseline assessment, the reviewer explicitly entered `ACHIEVED`. The service stored that declaration without requiring a linked repeat observation. No automatic achievement appeared in either case. A qualitative assessment, patient report or formal measure can support a clinical judgment according to local practice. The compatibility record does not establish which evidence the facility requires or whether the reviewer had that evidence outside the record.

The run used seven upstream specialty migrations, signed synthetic JWTs, the restricted runtime role, a two-patient directory fixture and a test-only configuration for the existing rehabilitation code. The application operated its revision-one compatibility workflow. The P08 revision-two design at this revision is marked clinically unapproved. Administrative follow-up records do not establish physical therapy delivery. This leaves the canonical case partially replayed. [Rehabilitation probe](AuditRehabilitationReview.java)

To reproduce, configure the disposable PostgreSQL environment in the pinned repository’s M17 specialty CI workflow. The test recreates the entire specialty schema, so use a new database dedicated to this test. Set `PROBES` to this example directory and run from the MEDICURIA root. Select the named method to avoid also running the inherited authentication tests. [Upstream M17 test environment](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/.github/workflows/m17-specialty-ci.yml)

```sh
cp "$PROBES/AuditRehabilitationReview.java" services/specialty-core/src/test/java/org/medicuria/specialty/
cd services/specialty-core
MEDICURIA_M17_PG_TEST=1 mvn -B -ntp '-Dtest=AuditRehabilitationReview#completedFollowupsLeaveUnmeasuredFunctionUnchanged' test
```

## Nine specialty cases and the follow-up date shown to staff

Six authenticated HTTP tests exercised nine chronic care, rehabilitation, wound, child-development, oncology and dental cases using the seven upstream M17 migrations, a two-patient directory fixture and PostgreSQL. The code checks a second patient's unchanged episode and reopens records with a separate reader. It also stops and restarts the specialty web context over the same database. Five cases gained partial evidence and two revealed the same clinical-calendar discrepancy. In two other cases, narrated chemotherapy quantities and a tooth identifier in unspecified notation could be retrieved. Actual drug delivery and the dental procedure gate still require their own traces. [Test](AuditSpecialtyEpisodeCases.java) · [Case outcomes](coverage.md)

In UTC+1, one overdue chronic review remained assigned to its original clinician. A direct database query returned the intended date, 5 December. The captured HTTP response and the actual Chromium worklist and detail screen showed a timestamp beginning 4 December. A separate rehabilitation follow-up persisted 11 December, while its response and both Chromium screens showed a timestamp beginning 10 December. The six-case probe verifies retention of the underlying date and clinical records. Use a separate strict display comparison to verify the required date string at each receiver.

The [MEDICURIA repair](https://github.com/opeshealth/medicuria/pull/543) was tested separately on current main's revision `038186a`. The three clinical date fields return ISO calendar days while event timestamps retain their original instant semantics. It also restores the current request sequencing, client call and scoped proxy contracts needed to load the worklist. Two connected Chromium journeys followed the real specialty handler through a loopback HTTPS transport to Spring and PostgreSQL. The chronic and rehabilitation worklists and details displayed 5 December and 11 December respectively. A different facility saw an empty list and received 404 for either target detail, a reader without the specialty permission received 403, and a missing staff session received 401. The normal external staff token exchange was replaced by a synthetic test issuer. The signed native class passed four tests in each of Los Angeles, UTC and Douala. [Repair at its tested head](https://github.com/opeshealth/medicuria/tree/2ce319e5668d4e34614477e2815e1b5057ad9412) · [Dedicated hosted check](https://github.com/opeshealth/medicuria/actions/runs/47718072949)

Use a new empty PostgreSQL database and the upstream M17 integration test settings linked above. From a disposable MEDICURIA checkout at the audited commit, copy the original test to the package indicated below. Set `PROBES` to this example directory. The upstream test harness recreates its clinical schema.

```sh
cp "$PROBES/AuditSpecialtyEpisodeCases.java" services/specialty-core/src/test/java/org/medicuria/specialty/
cd services/specialty-core
MEDICURIA_M17_PG_TEST=1 mvn -B -ntp '-Dtest=AuditSpecialtyEpisodeCases#chronicGoalsAndOverdueReview+missedTherapyAndAccessibleReplacement+twoWoundsAndPhotoDeclined+caregiverConcernAndProfessionalDisposition+interruptedCycleAndLateConcern+ambiguousToothNotation' test
```

## A delayed partial-fill acknowledgment across two real services

The prescribing and pharmacy services at `7318e87` use different databases and record different facts. A three-unit synthetic order was issued as one unit and then two under two release tickets. The prescribing service recorded the first handover, and the loopback proxy dropped its reply. Pharmacy returned `m08Confirmed=false`. The second fill completed. Two retries of the original confirmation then recovered its receipt. Database reads showed exactly one one-unit and one two-unit handover, each tied to the original actor and ticket. Pharmacy retained a matching recipient, acknowledgment and single stock movement for each fill. A further unit was refused and the second patient's prescription still had zero fills. The tests used synthetic stock, identities, issuer and orders. Physical collection requires independent evidence. [Original probe](AuditRealPartialRelease.java)

To reproduce, use a disposable checkout of the pinned MEDICURIA source, Java 25, PostgreSQL 18.6 and the two-database setup, restricted roles, migrations, classpath and environment from the upstream M13 workflow. Place `AuditRealPartialRelease.java` in `services/pharmacy-core/src/test/java/org/medicuria/pharmacy/`. Within `services/pharmacy-core`, run the command below. Individual test JVMs isolate the upstream fixture's process lifecycle. The new case and fourteen unchanged cross-service tests passed with zero skips. [Pinned M13 setup](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/.github/workflows/m13-pharmacy-gated-ci.yml)

```sh
mvn -B -ntp -DreuseForks=false '-Dtest=ReleaseAuthorityRealM08PgIntegrationTest,AuditRealPartialRelease#aLostFirstConfirmationDoesNotMoveOrReassignEitherFill' test
python3 ../../tools/assert_surefire_ran.py target/surefire-reports ReleaseAuthorityRealM08PgIntegrationTest AuditRealPartialRelease
```

## Reproduce the probes

Use a disposable MEDICURIA checkout pinned to the revision above. Follow the repository’s [laboratory integration workflow](https://github.com/opeshealth/medicuria/blob/7318e87a70b958aef6c0b5c2ebc947f5987ce04c/.github/workflows/m11-laboratory-gated-ci.yml) to initialize a synthetic clinical database. Use its restricted role, the normal runtime overlays and the MEDICURIA_CC test environment values. The Java probe writes synthetic records through those services. The supplied test fixture also uses an admin connection to seed the synthetic organization and role authority. Keep all connections pointed at the disposable instance.

Run from the MEDICURIA clinical-core module with Java 25 and Maven available. Set PROBES to the absolute path of this example directory. The transferred-order probe uses the synthetic laboratory fixture; the reconciliation probe uses the synthetic medication fixture. The paired allergy probe uses the medication fixture and the bedside probe uses the dose administration fixture. All connect only to the disposable clinical database.

```sh
mvn -B -ntp test-compile dependency:build-classpath -Dmdep.outputFile=target/it.cp -Dmdep.includeScope=test
CLASSPATH_TEST="target/test-classes:target/classes:$(cat target/it.cp)"
PROBE_CLASSES="$(mktemp -d)"
javac -cp "$CLASSPATH_TEST" -d "$PROBE_CLASSES" "$PROBES/AuditTransferredOrder.java" "$PROBES/AuditMedicationReconciliation.java" "$PROBES/AuditSimilarNameAllergy.java" "$PROBES/AuditBedsideAllergy.java"
java -cp "$PROBE_CLASSES:$CLASSPATH_TEST" org.medicuria.laboratory.AuditTransferredOrder
java -cp "$PROBE_CLASSES:$CLASSPATH_TEST" org.medicuria.medication.AuditMedicationReconciliation
java -cp "$PROBE_CLASSES:$CLASSPATH_TEST" org.medicuria.medication.AuditSimilarNameAllergy
java -cp "$PROBE_CLASSES:$CLASSPATH_TEST" org.medicuria.doseadministration.AuditBedsideAllergy
```

The [M16 Java/PostgreSQL CI](https://github.com/opeshealth/medicuria/actions/runs/47696481424), [M16 web CI](https://github.com/opeshealth/medicuria/actions/runs/47696481351) and [module acceptance integrity](https://github.com/opeshealth/medicuria/actions/runs/47696481419) passed on the reviewed PR 537 revision. Repository-wide checks on that revision also reported failures in unrelated coverage, dependency auditing, dashboard/navigation assertions, document rendering and Java jobs missing the existing HikariCP dependency from the compiler classpath. Follow the current PR checks for their status. PR 538 also updates both M03 workflow runners to compile against the application’s declared dependencies. Their earlier invocations had stopped during compilation before reaching the repaired clinical fixture. On the new revision, the local discovery runner passed 272 invocations across 16 entry points (263 parameterized cases). Both it and the focused behavior runner reached the repaired triage case. The same revision passed [hosted M03 discovery](https://github.com/opeshealth/medicuria/actions/runs/47697300724), [hosted M03 behavior and privacy regressions](https://github.com/opeshealth/medicuria/actions/runs/47697300757) and [module acceptance integrity](https://github.com/opeshealth/medicuria/actions/runs/47697300708).

Seven checks failed on the captured PR 537 revision.

| GitHub job | Failing step |
|---|---|
| [P07 longitudinal-domain tests](https://github.com/opeshealth/medicuria/actions/runs/47696481384) | Compile and test individual M04–M06 domain operations |
| [Previously unwired tests](https://github.com/opeshealth/medicuria/actions/runs/47696481408) | Every top-level test is wired or listed |
| [Certification evidence](https://github.com/opeshealth/medicuria/actions/runs/47696481393) | Dependency audit |
| [Foundation](https://github.com/opeshealth/medicuria/actions/runs/47696481471) | Java scope-policy unit tests |
| [Unified hospital documents](https://github.com/opeshealth/medicuria/actions/runs/47696481592) | Audit 376 structured forms and canonical print proofs |
| [Platform navigation and form save](https://github.com/opeshealth/medicuria/actions/runs/47696481601) | Existing command and navigation contracts and save regressions |
| [Printable hospital documents](https://github.com/opeshealth/medicuria/actions/runs/47696481382) | Audit 304 routes and 608 viewports and generate sample PDFs |
