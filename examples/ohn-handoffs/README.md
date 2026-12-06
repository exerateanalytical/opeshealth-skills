# Replay OHN referral and triage handoffs

Run from a machine with an authorized checkout of Opesware-Technologies/ohn, Java 25, Maven, Python 3 and the PostgreSQL 18 server binaries for the machine. Select OHN revision `db73e020c1aad1c5e95807567615cfe336bdd6bc`. The replay verifies 55 upstream Git blobs, creates a disposable local database cluster, uses synthetic facility identities and creates separate schemas for OHN-27 and OHN-61. Run as a user permitted to initialize a local PostgreSQL cluster.

```sh
python3 examples/ohn-handoffs/replay.py /path/to/ohn --pg-bin /path/to/postgresql/18/bin
```

Use `--offline` when the Maven dependencies and plugins are cached. `--maven-settings /path/to/settings.xml` accepts an existing Maven configuration. The isolated project uses Spring Boot's 4.0.0 dependency BOM and JDBC driver 42.7.5. OHN's native Gradle project at this revision declares Spring Boot 4.1.2. The runner checks the source independently of the Maven packaging.

The run contains 28 tests. Twenty-two are unchanged upstream unit tests for the referral rules, triage lifecycle and triage scale. The six additional tests invoke the actual application services and JDBC adapters. They apply the original migrations and write durable records and outbox events. Test gateways supply synthetic identities, directory and other partner responses. The database and copied source tree are discarded after the run.

Use the [clinical interpretation and target acceptance cases](../../skills/clinical-workflow-testing/references/ohn-triage-handoffs.md) to read the results. The database tests exercise the service layer. Evidence of HTTP authorization, clinical attendance in the field and delivery to real partner systems must be collected separately. A green test deliberately verifies a documented deficiency when the receiver records local referral receipt and the sender receives no new outbox event.
