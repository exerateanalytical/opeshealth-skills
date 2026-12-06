# OpesCare partner receipt

This test follows one synthetic OPES Triage Observation from the OpesCare partner endpoint into the patient’s record and a second facility’s clinician chart. It runs inside the private `opeshealthsystems/opescare-backend` application at `e37b6c74f135a8fd20025fc60b624f4af2a06b34`. It reads the JSON example from that checkout’s integration guide at runtime and substitutes the synthetic patient’s Health ID. [Pinned integration guide](https://github.com/opeshealthsystems/opescare-backend/blob/e37b6c74f135a8fd20025fc60b624f4af2a06b34/docs/integrations/OPES_TRIAGE_INTEGRATION.md)

| Check | Measured result |
| --- | --- |
| Partner authentication | The Connect client-credentials endpoint issued a bearer token for the synthetic sending facility with the Observation write scope. |
| Receipt and replay | Initial POST and identical retry both returned 201 and the same generated resource ID. The replay returned the idempotency cache hit header. Changing the value under the original key returned 409. |
| Matching and consent | An existing unrelated patient without a sending-facility grant and an unknown Health ID both returned 404 with the same `not-found` issue. Two patients and one target Observation remained. |
| Patient chart | The target’s authenticated mobile record returned the POST’s resource ID, original 112/min reading (LOINC 8867-4), partner name, sending facility and `partner_reported` provenance. The unrelated patient saw zero readings. The three facility, triage and patient-entered vital tables remained empty. |
| Receiving clinician | A clinician with an appointment saw a restricted chart until the target granted the receiving facility the chart read scopes. The authorized tab then displayed the original value, partner and facility. A clinician-specific partner-read audit entry existed. The same clinician received 404 for the unrelated patient’s chart. |

## Reproduce in a disposable application and database

Start in this example directory. Use an authorized OpesCare checkout containing the pinned revision, PHP with the target’s Composer extensions including PDO PostgreSQL, Composer, and a local PostgreSQL installation with `initdb`, `pg_ctl` and `createdb` on PATH. Run as a non-root user. The native tests use Laravel’s `RefreshDatabase`, which rebuilds their database. The commands create a fresh private cluster and a database named `opescare_test` with no network listener.

```bash
set -eu
: "${OPESCARE_SOURCE:?Set this to your authorized local OpesCare checkout}"
example_dir=$(pwd)
revision=e37b6c74f135a8fd20025fc60b624f4af2a06b34
umask 077
work=$(mktemp -d)
mkdir -p "$work/app" "$work/socket"
git -C "$OPESCARE_SOURCE" archive "$revision" | tar -x -C "$work/app"
cp "$example_dir/PartnerReceiptTraceTest.php" "$work/app/tests/Feature/Fhir/"

unset DATABASE_URL DB_URL DB_READ_HOST_1 DB_READ_HOST_2 APP_CONFIG_CACHE PGSERVICE
export PGHOST="$work/socket" PGPORT=5432 PGUSER=postgres
initdb -D "$work/db" -U "$PGUSER" --auth-local=trust --auth-host=reject >/dev/null
pg_ctl -D "$work/db" -l "$work/postgres.log" \
  -o "-k '$PGHOST' -p $PGPORT -c listen_addresses=''" -w start
trap 'pg_ctl -D "$work/db" -m fast -w stop >/dev/null' EXIT
createdb opescare_test
export APP_ENV=testing DB_CONNECTION=pgsql DB_DATABASE=opescare_test
export DB_HOST="$PGHOST" DB_PORT="$PGPORT" DB_USERNAME="$PGUSER" DB_PASSWORD=''
export CACHE_STORE=array SESSION_DRIVER=array QUEUE_CONNECTION=sync MAIL_MAILER=array
export APP_KEY="base64:$(php -r 'echo base64_encode(random_bytes(32));')"
export JWT_PRIVATE_KEY_PATH="$work/app/storage/keys/receipt_private.pem"
export JWT_PUBLIC_KEY_PATH="$work/app/storage/keys/receipt_public.pem"
cd "$work/app"
mkdir -p bootstrap/cache storage/framework/{cache/data,sessions,views} storage/logs
composer install --no-interaction --prefer-dist --no-scripts
php artisan opescare:jwt-keys
php vendor/bin/phpunit tests/Feature/Fhir/FhirIngestTest.php \
  tests/Feature/Chart/PartnerReadingsTest.php tests/Feature/Fhir/PartnerReceiptTraceTest.php
```

The local replay used PHP 8.4.28, the pinned Composer lock and PostgreSQL 18.6. The unchanged upstream suites passed 33 tests and 152 assertions. The joined test passed 41 assertions. The upstream hosted run stopped before migrations and tests because `bootstrap/cache` was absent or unwritable. [Upstream CI job](https://github.com/opeshealthsystems/opescare-backend/actions/runs/42691897055/job/129413479816)

The test creates synthetic identities, consent rows and an appointment through the application’s models. The mobile tests use the application’s patient token helper and the staff web session uses Laravel’s authenticated-user test helper. The receiver executes its own routes, authorization, database writes, chart rendering and audit. The standalone OPES Triage sender, live transport, user sign-in, patient consent screens, clinician acceptance and deployed systems remain unverified.
