# OPES Healthcare Engineering Skills release audit

Reviewed on 6 and 7 December 2026. The version-specific evidence below covers the engineering library, its reference adapter and selected target application workflows. Tests used synthetic records.

## Signed bedside care plans in 3.3.6

Three staff sessions and independent database reads established which approval was in effect and when the assigned activity owner was lost. Four skills now include a bedside procedure for retaining responsible people or teams across revisions, preserving signed history and verifying the receiving nurse's current view. [Audit and scope](examples/medicuria-target-audit/bedside-care-plan.md)

## Cross-clinic isolation, clinical dates and outbound contact in 3.3.5

The specialty replay retained clinician ownership and a durable SQL date while exposing a different calendar day on the actual receiving screens. A separate two-clinic pharmacy case showed why each clinic's own prescription belongs in an isolation test. Reminder checks identified the unavailable scheduling channel and the separate authority required to resolve a patient contact. [Specialty audit](examples/medicuria-target-audit/coverage.md) · [Pharmacy control](examples/medicabria-outpatient-visit/#verify-isolation-with-two-populated-clinics)

## Clinical worklists and externally reported observations in 3.3.4

The extended desk checker compares observed counters with the independent population the label promises. The worked replay exercises a correct FIFO first page with three incorrect counts. The OpesCare receiver review traces the distinction between authorization to submit, permission to view and an accountable clinical review. [Application evidence](INTEGRATION-EVIDENCE.md#verification-of-release-334) · [Repeat the queue comparison](examples/medicabria-doctor-desk/)

## Cross-service clinical handoffs in 3.3.3

The connected MEDICURIA intake, partial pharmacy confirmation and OHN referral examples each compare an independently persisted sender and receiver on synthetic records. Each records the actor, amount or case identity, response-loss boundary, retry outcome and an applicable control. The worked examples distinguish staff acceptance from attendance, and recorded pharmacy handover from physical collection. [Clinical application evidence](INTEGRATION-EVIDENCE.md#verification-of-release-333)

## High-census consultation queues and paired allergy records in 3.3.2

The sixth ambulatory case exercises two common errors in a long queue. An early row limit can hide an eligible patient, and a missed call can incorrectly remove that patient or mark them seen. The procedure compares every page with an independently ranked, permission-filtered census, then traces an unanswered call and a later confirmed first contact across two sessions. This is a portable target test. A current facility policy, synthetic census and observations from the application under review supply its expected ordering and actual result. [Outpatient visit guide](skills/clinical-workflow-testing/references/ambulatory-visit.md)

The MEDICURIA baseline hid an eligible high-priority patient at depth 203 and undercounted hidden rows in a restricted view. The ranking candidate passed both new native regressions, including one with the assigned room at position 61. The missed-call repair has separate HTTP/database and browser evidence. The baseline non-demo emergency-intake entry point returned HTTP 503. [Target evidence and limits](INTEGRATION-EVIDENCE.md#verification-of-release-332)

Two MEDICURIA patients with the same synthetic surname kept distinct allergy profiles and prescribing review tasks. The register now includes a complete replay of that scenario and a service-level replay of stale prescribing and bedside decisions. The affected screens and local review route remain open in the second case. [Patient-journey evidence](examples/medicuria-target-audit/README.md#an-allergy-update-in-two-patients-with-the-same-surname)

## Pharmacy handover in 3.3.1

The outpatient guide asked whether the first partial issue retained its own pickup receipt. On 3.3.0 the pharmacy reference could attach a pickup receipt only to the final issue. In the corrected flow an authorized operator can acknowledge an earlier partial issue by its own identity after the remaining order has moved on. Check the stock ledger, remaining authorized balance, per-issue receipt and order state separately. The [target pharmacy probe](examples/medicuria-target-audit/PartialDispenseAuditTest.java) exercises the product side of the four-plus-six case.

## Clinical coverage in 3.3.0

The sixteen specialty services listed as open in 3.2.0 now have dedicated source-mapped pathways. They add 276 distinct source-state/action transitions, 125 replay scenarios and 51 target acceptance probes. Combined with the first expansion, the 31 clinical reference pathways cover 447 transitions, 204 scenarios and 103 target checks. The publisher includes the applicable pathways in 23 individual domain skills. The library still has 40 installable skills. The [service index](skills/clinical-workflow-testing/references/clinical-coverage.md) identifies the initiating case, scope and responsible reviewers.

The [103-case MEDICURIA register](examples/medicuria-target-audit/clinical-acceptance-register.json) preserves the original setup, action and expected result for each target case and documents the observed evidence and its limits.

The [OHN handoff evidence](skills/clinical-workflow-testing/references/ohn-triage-handoffs.md) distinguishes querying a recorded receipt from notifying the originating team, and calling a ticket from actual consultation. The [integration evidence](INTEGRATION-EVIDENCE.md) records tests in the owning products and links to proposed repairs. Target acceptance checks are specifications until the named behavior has been observed on the identified application revision.

## Clinical scope in 3.2.0

The 3.1.0 package checks proved properties of the modeled workflows. They could all pass while an applicable clinical service had no model. A review of the actual actions, product profiles and independent clinical sources identified six missing end-to-end models and nine fragmented ones. The 15 new reference pathways carry explicit baseline findings, source applicability, expected owners and clinical exceptions. A replay checks that the scenarios can follow their declared transitions. Each acceptance probe names an observation to collect on the application. The [coverage assessment](skills/clinical-workflow-testing/references/clinical-coverage.md) records additional services still awaiting dedicated pathways and how to decide local applicability.

The 15 pathways contain 171 source-state/action edges, 79 replay scenarios and 52 proposed checks to run on target applications. Twenty domain skills carry the relevant pathways locally for single-skill use. See the [release totals](VALIDATION.txt).

The repository scan surveyed 73 distinct accessible repositories across three connected accounts. Eight were empty. The nonempty trees were screened for health-related services and workflows, and selected implementations, tests and CI runs received a closer review. The [reusable controls and counterexamples](skills/clinical-workflow-testing/references/repository-evidence.md) distinguish evidence from source, archived CI, synthetic execution and proposed repairs. This review supplies engineering guidance. Formal conformance, clinical validation at a hospital and measured patient outcomes each require their own evidence.

On the actual HealthCore care-plan service, four of six synthetic goal assertions passed. The service reached an unsupported achieved status both for an unassessed goal and an explicitly unmet goal. A temporary candidate removing the automatic goal change passed all six with the same test inputs. Both versions correctly removed the completed tasks from the overdue list. The [service probe](examples/healthcore-care-goals/README.md) records the dependency substitutes and the application boundaries still to verify.

The [overdue-order check](skills/clinical-workflow-testing/references/expected-results-check.md) can detect a silently dropped synthetic order even when all delivered reports appear normal. The tool tests a specific assertion about a complete target evidence extract. Follow-up clinical action and the accuracy of the extraction require independent observation.

## Prior results

In 3.1.0 the library includes a target-product audit procedure, a report checker and a worked finding from a pinned application. Each recommendation records who owns the change, a sequence of guarded steps, exception recovery and what evidence would verify closure. Regression checks cover unrelated evidence, mismatched revisions, delivery and referral record identity, and current product behavior versus a proposed correction. [Target evidence](INTEGRATION-EVIDENCE.md) · [Audit report checks](quality/test_audit_guide.py) · [Reference adapter regressions](quality/test_workflow_evidence.py)

The 3.0.0 product comparison identified missing branded workflows and three defects in the synthetic reference adapter. A queue call had counted as clinical contact, two outstanding orders could share one follow-up obligation, and a late-result callback could close against an unrelated result. Targeted regression tests now cover the corrected behavior, rejected writes and historical records. The product profiles also have separate policy checks for routine settlement, emergency access and offline recovery. [Migration and behavior changes](CHANGELOG.md) · [Reference adapter regressions](model_tests.py) · [Product policy regressions](quality/test_product_workflows.py)

| Question | Evidence and conclusion |
| --- | --- |
| Are all 40 installable? | Claude Code 2.1.332 validated the plugin in strict mode, installed it from a local marketplace into a fresh project, reported it enabled and listed all 40 names. The installed skill files matched the source. [Installation](INSTALL.md) |
| Can every modeled state be reached and exited appropriately? | The package validator checks every module for reachable states and a path to a declared outcome. The suite executes every declared source-state/action combination, including loops and returns. [Structural results](VALIDATION.txt) · [Test suite](model_tests.py) |
| Are data, roles, screens and interfaces named precisely? | Every action identifies required typed fields and an owner. Every human action appears on a role-matched screen. Internal actions have an explicit service owner. Each form gives validation, command eligibility and resulting state. Every handoff names a receiving skill and the receiving team's responsibility. [Manifest](manifest.json) |
| Are published contracts usable offline? | The OpenAPI 3.1.1 reference covers 40 command endpoints. The independent spec validator loads all 80 command and event JSON Schemas and resolves their references offline. The publisher checks every generated file against its authored source. [API](contracts/openapi.json) · [Independent check](quality/check_openapi.py) |
| Can a caller actually exercise the wire contract? | The loopback test submits real HTTP requests to all 40 route templates and checks success, replay, authentication failure, cross-record denial, invalid payload and stale version. It uses a disposable synthetic adapter with test-only grants. [Wire tests](quality/test_wire.py) |
| Do transaction failures leave partial state? | SQLite tests exercise two independent writers, optimistic version checks, isolation by record and facility, persistence after restart, rollback on outbox failure and receiver deduplication after acknowledgment loss. [Executed tests](MODEL-TEST-RESULTS.txt) |
| Was anything checked against hospital software? | Eight unmodified upstream MEDICURIA tests passed on a pinned commit for clinical context handoff and laboratory settings. The pharmacy code and PostgreSQL test design received a separate source review. [Implementation evidence and permalinks](INTEGRATION-EVIDENCE.md) |

## Defects caught during release testing

| Reproduction | Implemented result |
| --- | --- |
| Review the result of one of two outpatient orders and attempt to close the encounter. | Closure requires every order to have a reviewed result or an assigned follow-up. The same result version cannot clear two different orders. |
| Refuse handover of a nursing task during an unresolved escalation. | Refusal restores the appropriate escalation or reassessment state. The outstanding concern stays visible to the original owner. |
| Withdraw a signed discharge before physical departure. | The withdrawal must identify the signed summary. Both the clinical-documentation and admission/discharge/transfer workflows receive the recall. |
| Retry the same physical pharmacy supply under a different command key or from a second workflow record. | The scoped business identifier prevents a duplicate issue. Trusted stock and prescription-line balances are checked and updated in the same transaction as the event. |
| Acknowledge pharmacy pickup using an earlier partial supply, another record’s issue or an unknown receipt. | Only this record’s committed final supply can complete pickup. An exact acknowledgment replay is side-effect-free. |
| Change command payload, role or purpose while replaying a receipt. | Authorization and request identity are rechecked. A denied replay leaves the record, outgoing notifications and committed effects intact. |
| Use a different aggregate to record the same medication occurrence or blood issue receipt again. | Scoped effect identifiers reject the duplicated physical occurrence in the tested administration and issue paths. |
| Supply an invalid timezone offset, a malformed URI escape or an identifier with a trailing newline. | The typed command contract and reference validation reject the malformed input. |

## Scope that requires evidence from an adopter

| Decision | Accountable reviewer and evidence |
| --- | --- |
| Facility clinical approval | The hospital medical director and the responsible clinical services review the actual deployed protocols, staff privileges, medication and blood policies, critical-result procedures and downtime process. Record a facility, protocol version, named reviewers, date and decision. |
| Cameroon configuration | The adopting organization verifies locally approved tariffs, payer agreements, professional credentials, treatment and consent rules, records retention, reporting obligations, terminology licenses and applicable accounting regime. The library supplies software contracts and source mappings. |
| End-to-end product or partner acceptance | Exercise representative records on the target application with its actual identity provider, database, laboratory, pharmacy, ADT, imaging and exchange adapters. Capture sender/receiver evidence, retries, race outcomes, version handling and failover. |
| Human usability and accessibility | Clinical staff and accessibility reviewers execute representative work on the rendered application using its supported devices, language, keyboard, screen reader and network conditions. |
| Live model response quality | The native Claude Code installation and inventory were exercised without model authentication. Any claim about reasoning quality on a live Claude model requires a configured, authorized model session and representative tasks. |
| Facility release or standards certification | Attach the approval and partner conformance results to the exact application build and policy package. No hospital sign-off, blanket standards certification or connection to live patient data is recorded here. |

A stated outcome in the reference statechart may lead to a later correction, return or reopening. Execute any new facility pathway against real business ownership and signed policy before incorporating it. The repository's runnable checks use only synthetic records.
