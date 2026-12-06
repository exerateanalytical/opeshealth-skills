# Can a completed task change a patient’s goal?

Run the six synthetic control cases against the HealthCore quickstart service at commit `399ab037a13deb11d11707111b8b98a3578bbcdb`. Supply a checkout of the [HealthCore repository](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features). The script verifies the upstream Java source against Git blob `9519e6c1f1996626cfadce262168b1c26b8380ed`. It requires Python 3.8+ and Java 21 with the `jdk.compiler` module. Run from this skill repository’s root.

```bash
python3 examples/healthcore-care-goals/probe.py /path/to/healthcore-checkout
```

The first run compiles the unmodified service. Four of six clinical expectations pass. Completing every task changes both an unassessed goal and an explicitly unmet goal to achieved. The other controls cover a partial task list, a previously achieved goal, recorded task completion and an unrelated patient. A separate check observes two overdue tasks before completion and zero afterwards. No clinical measurement is submitted. The two previously assessed goal states are seeded directly in memory because this revision exposes no goal assessment API.

The second run compiles a temporary copy with the blanket goal update removed. All six expectations and the overdue check pass. This comparison tests one repair hypothesis. Full remediation also requires a clinician-authorised goal assessment with evidence, identity and time, and verification through the host application. In both runs the script uses the service’s own in-memory implementation, supplies an explicit facility and clinician, and leaves the optional external audit logger disabled. Spring, HTTP, authentication, database durability and deployed clinical behaviour require separate checks.

The command exits successfully only when both runs reproduce the expected failure sets and overdue counts. Only the temporary directory receives generated sources and compiled classes.

## Can an authorised clinician record and retrieve a goal assessment?

The default branch at `399ab037a13deb11d11707111b8b98a3578bbcdb` and the repair base at `bc9b2da58b80c003361f25c00d7ec253ee69a591` expose four care-plan operations. They enrol a patient, complete a task, evaluate care gaps and list a patient’s plans. Draft #46 at `e4b3a64cbaa8fc9eb0a26629e2770ad551932551` corrects the task-completion inference. It adds no clinical assessment operation. Its task endpoint accepts an optional clinician ID as a request parameter. The host has an authenticated request configuration, but these routes provide no scoped permission to assess a specific patient’s goal. [Repair](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/pull/46) · [Candidate HTTP routes](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/e4b3a64cbaa8fc9eb0a26629e2770ad551932551/healthcore-quickstart-host/src/main/java/com/opeshealth/healthcore/quickstart/web/CarePlanPathwayController.java)

The quickstart service allocates the plan and goal identifiers in a per-instance map. The EMR starter separately writes a post-discharge plan. Its durable `hc_care_plans` record contains a patient, facility, goal summary, follow-up date and plan status. The reviewed sources supply no link between this row and the quickstart goal IDs, and no individual goal assessment history. [Quickstart service](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/e4b3a64cbaa8fc9eb0a26629e2770ad551932551/healthcore-quickstart-host/src/main/java/com/opeshealth/healthcore/quickstart/service/CarePlanPathwayService.java#L143) · [EMR schema](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/bc9b2da58b80c003361f25c00d7ec253ee69a591/healthcore-starter-emr-clinical/src/main/resources/db/changelog/emr/001-emr-clinical.xml#L138) · [Discharge writer](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/bc9b2da58b80c003361f25c00d7ec253ee69a591/healthcore-starter-emr-clinical/src/main/java/com/opeshealth/healthcore/emr/service/EmrClinicalWorkflowService.java#L629)

To check the lifetime of those identifiers, point the following command at #46’s candidate checkout.

```sh
python3 examples/healthcore-care-goals/probe_lifetime.py /path/to/healthcore-candidate
```

The first JVM enrolled one synthetic patient, found zero plans for an unrelated patient and confirmed that completing the tasks left the original goals unchanged. The second JVM started the same service class and queried the same patient. It found zero plans. The identifier file used by the test serves only as the comparison record and supplies no data to the service. On this candidate the command exits 1 and reports `fresh_process_plans=0`. Exit 0 requires recovery of the original plan and goal identities. The check compiles the exact candidate blob and uses the isolated framework substitutes described above. [Two-process check](GoalLifetimeCheck.java)

### Host build on the exact repair tree

Run these commands at the HealthCore repository root with Java 25 and Maven. The first exits during patient-portal test compilation, before the host test can start. `PatientPortalServiceTest.java` at lines 55 and 82 references an unavailable `findByFacilityIdAndPatientId(UUID, UUID)` and an unavailable `PortalScope.VIEW_RESULTS`. The second reaches host compilation. `CarePlanPathwayService.java` at line 163 reads the private `PatientService.DEFAULT_FACILITY_ID`. Other failures include the missing Spring Boot actuator health package in `PostgresHealthCoreDiagnosticsIndicator.java` at line 12 and missing Flyway classes in `FlywayMultiDbMigrationConfiguration.java` at line 13. [Patient-portal test](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/e4b3a64cbaa8fc9eb0a26629e2770ad551932551/healthcore-starter-patient-portal/src/test/java/com/opeshealth/healthcore/portal/PatientPortalServiceTest.java#L55) · [Host goal service](https://github.com/exerateanalytical/resuseable-emr-ehr-hie-features/blob/e4b3a64cbaa8fc9eb0a26629e2770ad551932551/healthcore-quickstart-host/src/main/java/com/opeshealth/healthcore/quickstart/service/CarePlanPathwayService.java#L163)

```sh
mvn -B -ntp -pl healthcore-quickstart-host -am -Dtest=CarePlanTaskCompletionTest -Dsurefire.failIfNoSpecifiedTests=false test
mvn -B -ntp -pl healthcore-quickstart-host -am -Dmaven.test.skip=true compile
```

### Proposed clinical flow and acceptance criteria

The product and clinical owners must identify the authoritative store for stable plan and goal identities and approve the existing or new permission for assessing goals within the practitioner’s patient and facility scope. No production role or cross-facility privilege has been selected in this example.

1. The clinician opens one patient’s active plan and selects an individual goal. The server verifies the signed identity, current authority, care relationship, facility, patient and goal before showing or recording an assessment. A synthetic clinician scoped to a different patient or facility must receive no goal data and cause no change.
2. The reviewer records the outcome and its basis, with observation time, recording time and accountable author. The facility defines which evidence is acceptable for each goal. It can include an applicable measurement, a clinician’s qualitative finding or an attributable patient report. Preserve unknown or unassessed, unmet and achieved as distinct results. An explicit patient report can support a judgment when the approved rule permits it.
3. Append an assessment against the exact goal revision. Preserve earlier assessments and references during correction. Protect against stale edits and use a stable operation identity so a retry creates one assessment. A second authorised reader must retrieve the same outcome, evidence, author and times after a full process restart.
4. Complete every administrative task on a separate unassessed or unmet goal and verify that its clinical outcome is unchanged. Check an independently assessed achieved goal retains its judgement. Repeat with an unrelated patient and verify that patient’s record is unchanged.
5. For pre-repair records, preserve the original state and provenance where an authorised export or source record still exists. Reconcile a legacy goal to a durable goal only with a verified patient, facility, plan and goal match. A missing in-memory identifier, a completed task list or a similar goal description cannot establish that a patient achieved or failed a goal. Route unresolved matches and legacy automatic achievements to a named clinical reviewer. Record any new judgment as an attributed assessment or correction with its evidence.

These are acceptance criteria for a future implementation. The current probe demonstrates the corrected task behaviour and the remaining persistence gap.
