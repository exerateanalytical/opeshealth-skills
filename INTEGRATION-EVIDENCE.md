# Product workflow evidence

## OPES Triage and MEDICABRIA in release 3.0.0

The OPES Triage public check-in, patient guide and queue documentation support the phone, kiosk and assisted ticket journeys. The engineering profile labels the owner's settlement-before-routine-vitals policy separately from the public product description. The OHN-60 proposal describes design intent. OHN-61 provides related implementation evidence. [Public check-in](https://triage.opesware.com/check-in) · [OPES Triage FAQ](https://triage.opesware.com/faq?lang=en) · [Triage workflow and source categories](skills/clinical-triage/references/opes-triage.json)

At OHN revision `db73e020c1aad1c5e95807567615cfe336bdd6bc`, the archived Java build reports recorded 56 passing tests across payment (11), core queues (17), care flow (10), clinical triage (9) and public access (9). The reviewed cases include a mismatched ledger receipt, delayed payment restoring an eligible patient's arrival order, protection of an already-called ticket, and first-look and emergency access. These reports came from the related OHN implementation. The exact standalone OPES Triage server build and its authenticated staff workflow remain unverified.

The MEDICABRIA comparison used the Mobile Clinic application at revision `cb0641ee54771ca025578b1ea855781bb4425f34`. Four upstream mobile suites ran with the application's locked dependencies and Jest/Expo configuration. The run passed 27 clinical-flow tests, 10 handoff tests, 10 offline-integrity tests and six offline-queue tests, with zero failures or skips. The test sources, dependencies from the application tree and configuration used in that run were verified against their Git blob hashes. Other workflow mappings identify source implementation or inspected test definitions. This run used synthetic inputs, without a physical device, hospital backend or payment provider. [MEDICABRIA workflow profile](skills/outpatient-encounter/references/medicabria-mobile-clinic.json)

The release validator traces product scenarios through named actions and allowed states, checks the declared outcomes, and requires evidence for every step. Dedicated regressions check the different payment rules in the two products and require server confirmation for an offline write. The machine-readable totals are recorded alongside the generic hospital contracts. [Validation totals](VALIDATION.txt) · [Product policy checks](quality/test_product_workflows.py)

Claude Code 2.1.332 also installed the GitHub release in a fresh isolated project. Its inventory showed all 40 skills, and all 403 installed files matched the source under `skills/` byte for byte. In a second isolated project, the CLI upgraded a pinned 2.0.0 installation in place, reported version 3.0.0 and recorded the new payload's exact commit in its project installation entry. [Audited payload](https://github.com/exerateanalytical/opeshealth-skills/tree/5cf5b0200102ecea28b9c264ff1987f069bae99e) · [Pinned installation and upgrade commands](INSTALL.md)

## MEDICURIA application cross-check from release 2.0.0

On 6 December 2026, eight upstream MEDICURIA tests passed against two actual application routines in an isolated directory using synthetic inputs and Node.js v24.22.3. The tests cover clinical context transfer and the laboratory settings form. A separate source review traced pharmacy reservation and handover through its Java service. The application revision for all three checks is [opeshealth/medicuria at 9975556](https://github.com/opeshealth/medicuria/tree/9975556907b711d4ba8d7dbd9fa80934666da9ad).

| Skills mapped | Check and result | Integration boundary |
|---|---|---|
| Clinical documentation, outpatient encounter, nursing workflows | Seven tests called the application’s observation-handoff functions. They verified that only patient and encounter references cross the screen boundary, the handoff is read once, later source mutation cannot change it, and invalid identifiers, expired timestamps, or a changed session invalidate it. [Implementation](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/apps/web/lib/m05/observation-handoff.ts) · [Upstream tests](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/tests/m05_to_m06_handoff.test.mjs) | A handoff between two screens is narrower than a durable assignment to a named clinician. Receiver acceptance, durable queuing and encounter completion require separate application evidence. |
| Laboratory information system | One test with four assertions exercised the actual laboratory settings proposal builder. Incomplete test definitions, critical limits with no bounds, and rejection reasons without a source were rejected. A complete synthetic test definition retained its own fields and parsed two analytes. [Implementation](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/apps/web/lib/lab/settings.ts) · [Upstream test](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/tests/m11_lab_settings.test.mjs) | A valid form proposal still needs laboratory authorization before activation. This run did not submit an order, receive a specimen, release a result or acknowledge a critical result. |
| Pharmacy management, electronic prescribing, hospital inventory | Source review traced a row lock on the order, aggregate quantity and unit checks, selection of the first eligible stock lot, separate release authorization, a documented handover, and a confirmation retry after the local stock movement. Upstream database tests explicitly cover concurrent reservations and handovers. [Reservation](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/services/pharmacy-core/src/main/java/org/medicuria/pharmacy/DispenseService.java#L119) · [Handover](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/services/pharmacy-core/src/main/java/org/medicuria/pharmacy/DispenseService.java#L314) · [Database tests](https://github.com/opeshealth/medicuria/blob/9975556907b711d4ba8d7dbd9fa80934666da9ad/services/pharmacy-core/src/test/java/org/medicuria/pharmacy/PharmacyPgIntegrationTest.java#L457) | MEDICURIA reserves a specific quantity, then requires the handover to match it. Map an authorized partial fill to its own reservation. A later supply requires a new reservation against the remaining authorization. The Java and PostgreSQL suite was inspected only. |

## Installing the plugin in MEDICURIA

On 6 December 2026, Claude Code 2.1.332 installed OPES Health 2.0.0 in a clean, shallow MEDICURIA checkout with an empty client profile. The test used the project-scoped GitHub marketplace and install commands in [INSTALL.md](INSTALL.md). The application checkout contained its existing Claude launch configuration. [MEDICURIA revision tested](https://github.com/opeshealth/medicuria/tree/52c034ac6bfcf519b8747e7b62c38dbf2358151f) · [OPES Health revision installed](https://github.com/exerateanalytical/opeshealth-skills/tree/953d95b74a64cb94f3e25cad40e63db51405d4d5)

| Check | Observed result |
|---|---|
| Installation record | The plugin was enabled at project scope. Its registry entry recorded the MEDICURIA checkout path, version `2.0.0` and commit `953d95b74a64cb94f3e25cad40e63db51405d4d5`. |
| Skill discovery and contents | Claude Code listed all 40 expected skills. All 400 files under the installed skill directories matched the pinned source byte for byte. |
| Application working tree | Git reported one new file, `.claude/settings.json`. The tracked `.claude/launch.json` matched its original Git contents. |

This check exercised installation and skill discovery. The client ran without model credentials and submitted no prompts.

## Reproducing the application tests

From the pinned MEDICURIA checkout with Node.js v24.22.3, run:

```sh
node --test tests/m11_lab_settings.test.mjs tests/m05_to_m06_handoff.test.mjs
```

Both test files and their four application dependencies were verified against their Git blob hashes. The run recorded eight passes, zero failures and zero skips. The handoff tests use an in-memory synthetic session. These checks ran separately from the skills package tests. They do not establish database, browser, device, pharmacy-partner, PACS or hospital acceptance. No application deployment, hospital connection or clinical approval was part of the check.

## OPES reference-adapter regression found during the comparison

In the development build, submitting the same physical dispensing identifier under a fresh command key created two inventory notifications. The published reference adapter now reserves a physical business identifier across actors and workflow records within the tenant and facility. An exact replay returns the original result. A conflicting second operation with that identifier fails before a second supply, movement or cash receipt is committed.

The pharmacy adapter reads its opening authority from a separate trusted order feed and its stock from a separate lot feed. A single SQLite transaction verifies the signed line version, medication, unit, active order, lot eligibility and actual available balances. It records the unique supply, consumes the authorization and stock, and writes the outbox event. The adapter compares values displayed by a client against its ledgers. The displayed values cannot authorize additional units.

A signed amendment to an existing line supplies the active predecessor version and retains quantities already issued. A product or unit change requires separately reconciled replacement authority. Replaying the opening feed cannot restore stock or reactivate a cancelled version. A missed or out-of-order source notification remains the adopting application's responsibility.

Independent tests exercise concurrent final fills from separate connections, physical ID duplication across different workflow records, overfill, stale inventory, rollback after a failed inventory notification, holds, exact decimal quantities and isolation between lines, orders, units and facilities. Run them with `python -m unittest quality.test_business` from this repository. These simulations use an explicitly seeded order and lot. Facility formulary decisions, product eligibility, expiry, external reservations and a real stock or prescribing connector require their own integration evidence. [Reference business rules](quality/business.py) · [Regression tests](quality/test_business.py)
