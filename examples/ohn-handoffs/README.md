# Replay OHN referral and triage handoffs

Run from a machine with an authorized checkout of Opesware-Technologies/ohn, Java 25, Maven, Python 3 and the PostgreSQL 18 server binaries for the machine. Select OHN revision `db73e020c1aad1c5e95807567615cfe336bdd6bc`. The replay verifies 55 upstream Git blobs, creates a disposable local database cluster, uses synthetic facility identities and creates separate schemas for OHN-27 and OHN-61. Run as a user permitted to initialize a local PostgreSQL cluster.

```sh
python3 examples/ohn-handoffs/replay.py /path/to/ohn --pg-bin /path/to/postgresql/18/bin
```

Use `--offline` when the Maven dependencies and plugins are cached. `--maven-settings /path/to/settings.xml` accepts an existing Maven configuration. The isolated project uses Spring Boot's 4.0.0 dependency BOM and JDBC driver 42.7.5. OHN's native Gradle project at this revision declares Spring Boot 4.1.2. The runner checks the source independently of the Maven packaging.

The run contains 28 tests. Twenty-two are unchanged upstream unit tests for the referral rules, triage lifecycle and triage scale. The six additional tests invoke the actual application services and JDBC adapters. They apply the original migrations and write durable records and outbox events. Test gateways supply synthetic identities, directory and other partner responses. The database and copied source tree are discarded after the run.

Use the [clinical interpretation and target acceptance cases](../../skills/clinical-workflow-testing/references/ohn-triage-handoffs.md) to read the results. The database tests exercise the service layer. Evidence of HTTP authorization, clinical attendance in the field and delivery to real partner systems must be collected separately. A green test deliberately verifies a documented deficiency when the receiver records local referral receipt and the sender receives no new outbox event.

## Follow the receiving facility’s decision back to the referrer

From the skills repository root, run the extended case against the same authorized OHN checkout.

```sh
python3 examples/ohn-handoffs/replay.py /path/to/ohn --pg-bin /path/to/postgresql/18/bin --notification-receipt
```

This adds `CrossOrganizationReceiptTest.destinationDecisionReachesReferrerViaRealEventHubAfterRetry` to the original 28 tests. The runner checks an additional 38 pinned Git blobs for the event mapper, published payload schemas, event hub and notifications service. It uses the original source and migrations from the OHN checkout. This example distributes the test, replay instructions and file hashes. Synthetic actors, referral identifiers and database credentials are generated for each run.

| Event in the synthetic journey | Evidence from the receiving system |
|---|---|
| Facility B records receipt of a referral from A | OHN-27 lets A query its received state. The source outbox still contains only the earlier submission event. There is no receipt event to deliver to A. |
| Facility B accepts the referral | OHN-27 emits the decision. The platform mapper transforms the original outbox record. OHN-24 validates the registered schema, stores the event and produces one pull delivery. OHN-53 consumes the pulled event. The referring staff member in A and the target patient each see one notification. The unrelated patient, an unrelated staff member and the receiving clinician have zero. |
| The hub sees the original again and then the same source ID with a changed recipient | The exact retry returns the original hub event. The changed request receives `409 source_event_conflict`. A subscriber from an unrelated organisation receives 404 on the pull attempt. |
| OHN-53 receives the same event twice, then a conflicting copy injected directly into its intake | The inbox keeps its two original notifications. OHN-53 identifies both replays by event ID and calls each a duplicate. This receiver gives the same response for changed and identical content. The OHN-24 publication check above catches the changed recipient earlier on the normal path. A repeated transport acknowledgment leaves no outstanding delivery. |

The probe passes persisted messages between the real services in-process. It uses separate schemas for OHN-27, OHN-24 and OHN-53, synthetic referral dependency responses, and a test policy allowing this event’s classification on a pull subscription scoped to the publishing facility. Clinical actors belong to distinct organizations. The hub’s cross-organization subscription switch remains off. No external contact is registered. HTTP authentication, a deployed relay or SMS provider, and standalone OPES Triage each need separate evidence.

The new notification is unread. Acceptance by the receiving facility, delivery to the referrer’s inbox, the referrer’s clinical review and patient attendance each require their own evidence. This case observes the first two. [Original probe](CrossOrganizationReceiptTest.java) · [Pinned inputs](notification-receipt-blobs.json)
