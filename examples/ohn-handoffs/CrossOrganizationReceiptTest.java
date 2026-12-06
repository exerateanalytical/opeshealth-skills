import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.opes.ohn.m24.adapters.out.persistence.JdbcOhn24Store;
import org.opes.ohn.m24.application.Commands;
import org.opes.ohn.m24.application.DeliveryService;
import org.opes.ohn.m24.application.EventService;
import org.opes.ohn.m24.application.port.Ohn24Store.Scope;
import org.opes.ohn.m24.domain.Policy;
import org.opes.ohn.m27.domain.Model.Actor;
import org.opes.ohn.m53.adapters.out.persistence.JdbcDb;
import org.opes.ohn.m53.application.IntakeService;
import org.opes.ohn.m53.application.Notifier;
import org.opes.ohn.m53.application.PeopleService;
import org.opes.ohn.m53.application.Settings;
import org.opes.ohn.m53.application.Support;
import org.opes.ohn.platform.events.Outbox;
import org.opes.ohn.platform.json.Json;
import org.opes.ohn.platform.problem.ProblemException;
import org.opes.ohn.probe.DurableFixture;
import org.opes.ohn.relay.adapters.out.schema.ClasspathContractSchemas;
import org.opes.ohn.relay.application.EnvelopeMapper;
import org.opes.ohn.relay.domain.Mapping;
import org.opes.ohn.relay.domain.OutboxRow;
import org.opes.ohn.relay.domain.Source;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

/** An in-process bridge carries persisted messages between the three independent module schemas. */
class CrossOrganizationReceiptTest {
    private static UUID uuid(Object value) {
        return UUID.fromString(value.toString());
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> object(Object value) {
        return (Map<String, Object>) value;
    }

    @SuppressWarnings("unchecked")
    private static List<Map<String, Object>> items(Map<String, Object> response) {
        return (List<Map<String, Object>>) response.get("items");
    }

    private static Support.Actor staff(Actor actor) {
        return new Support.Actor(actor.subject(), "staff", actor.jurisdiction(),
                actor.organization(), "staff_notifications");
    }

    private static Support.Actor patient(UUID id, UUID jurisdiction) {
        return new Support.Actor(id, "patient", jurisdiction, null, "patient_notifications");
    }

    private static Commands.Publish publishCommand(Map<String, Object> body, Map<String, Object> payload) {
        return new Commands.Publish(body.get("event_type").toString(), body.get("schema_version").toString(),
                Instant.parse(body.get("occurred_at").toString()), uuid(body.get("aggregate_id")),
                ((Number) body.get("aggregate_version")).intValue(), uuid(body.get("correlation_id")),
                uuid(body.get("causation_id")), body.get("data_classification").toString(), payload,
                uuid(body.get("source_system_id")), body.get("source_event_id").toString());
    }

    private static OutboxRow acceptedDecision(UUID referralId) {
        return ExchangeProbeTest.db.sql("""
                select id, event_id, event_key, event_type, payload, created_at
                from platform_outbox where event_key = ? and event_type = 'referral.accepted'
                """).param(referralId.toString()).query((row, index) ->
                    new OutboxRow(row.getLong("id"), uuid(row.getObject("event_id")),
                            row.getString("event_key"), row.getString("event_type"),
                            Json.readMap(row.getString("payload")), row.getTimestamp("created_at").toInstant(), 0)
                ).single();
    }

    @Test
    void destinationDecisionReachesReferrerViaRealEventHubAfterRetry() throws Exception {
        ExchangeProbeTest.initialize();
        var referrals = new ExchangeProbeTest();
        var subject = referrals.submitted();
        var control = referrals.submitted();
        var referrer = ExchangeProbeTest.SENDER;
        var receivingClinician = ExchangeProbeTest.RECEIVER;
        var unrelatedStaff = ExchangeProbeTest.OTHER;
        assertThat(referrer.organization()).isNotEqualTo(receivingClinician.organization());

        referrals.decide(subject, "received", 2);
        assertThat(referrals.events(subject)).containsExactly("referral.sent");
        var sourceView = ExchangeProbeTest.service.getReferral(referrer, subject);
        assertThat(ExchangeProbeTest.referral(sourceView).get("state")).isEqualTo("received");

        referrals.decide(subject, "accepted", 3);
        assertThat(referrals.events(control)).containsExactly("referral.sent");
        var schemaCatalog = new ClasspathContractSchemas();
        var payloadSchema = schemaCatalog.schemaFor("OHN-27", "referral.accepted");
        assertThat(payloadSchema).isNotNull();
        var mapper = new EnvelopeMapper(schemaCatalog, Map.of());
        var mapped = (Mapping.Ok) mapper.map(Source.parse("ohn27").source(), acceptedDecision(subject));
        assertThat(mapped.organization()).isEqualTo(receivingClinician.organization().toString());
        assertThat(mapped.jurisdiction()).isEqualTo(receivingClinician.jurisdiction().toString());

        var clock = ExchangeProbeTest.CLOCK;
        var hubDataSource = DurableFixture.migrate("24");
        var hubDb = JdbcClient.create(hubDataSource);
        var hubTx = new TransactionTemplate(new DataSourceTransactionManager(hubDataSource));
        // This synthetic policy permits the event classification on an explicit, same-source-org pull.
        var policy = Policy.of(false, "phi", 12, 5, 1, 10, 90, 1000, 10, 50, 12, 2, 60,
                false, false, "synthetic-pull-policy");
        var hubStore = new JdbcOhn24Store(hubDb, new Outbox(hubDb), clock, policy.policyVersion());
        var hub = new EventService(hubStore, policy, clock, hubTx);
        var deliveries = new DeliveryService(hubStore, hub, null, null, policy, clock, hubTx);
        var subscriber = new Scope(receivingClinician.jurisdiction(), receivingClinician.organization(),
                receivingClinician.subject(), "integration_engineer", "event_operations");
        hub.registerSchema(subscriber, new Commands.Schema("referral.accepted", "1.1.0", payloadSchema,
                "Synthetic referral fixture"), "fixture");
        var endpoint = hub.registerEndpoint(subscriber, new Commands.Endpoint(subscriber.organization(),
                "https://example.invalid/unused", "Pull only"), "fixture");
        var filter = Json.write(Map.of("organization_ids", List.of(subscriber.organization().toString()),
                "max_classification", "phi"));
        var subscription = hub.createSubscription(subscriber, new Commands.Subscription(subscriber.organization(),
                "referral.accepted", uuid(endpoint.get("id")), "pull", filter, 6), "fixture");
        var subscriptionId = uuid(subscription.get("id"));

        var inboxSource = DurableFixture.migrate("53");
        var inboxDb = JdbcClient.create(inboxSource);
        var inboxStore = new JdbcDb(inboxDb, new TransactionTemplate(new DataSourceTransactionManager(inboxSource)));
        // This case reads in-app notifications. The synthetic subjects have no external contact records.
        var settings = new Settings(false, false, 1000, false, "en", null, null, null, null, null,
                10, 5, 5, 5, 10, 1, 30, Map.of());
        var support = new Support(inboxStore, clock, settings, null, null);
        var notifier = new Notifier(support);
        var intake = new IntakeService(support, notifier);
        var people = new PeopleService(support, notifier);
        assertThat(items(people.inbox(staff(referrer), false, 50, "en"))).isEmpty();

        var original = publishCommand(mapped.body(), object(mapped.body().get("payload")));
        assertThat(original.aggregateId()).isEqualTo(subject);
        var hubEventId = hub.publishEvent(subscriber, original, "fixture").get("event_id");
        assertThat(hub.publishEvent(subscriber, original, "retry"))
                .containsEntry("duplicate", true).containsEntry("event_id", hubEventId);
        var changed = new LinkedHashMap<>(original.payload());
        changed.put("notify_principal_ids", List.of(unrelatedStaff.subject().toString()));
        assertThatThrownBy(() -> hub.publishEvent(subscriber, publishCommand(mapped.body(), changed), "changed"))
                .isInstanceOfSatisfying(ProblemException.class, e -> {
                    assertThat(e.status()).isEqualTo(409);
                    assertThat(e.error()).isEqualTo("source_event_conflict");
                });

        var wrongScope = new Scope(unrelatedStaff.jurisdiction(), unrelatedStaff.organization(),
                unrelatedStaff.subject(), "integration_engineer", "event_operations");
        assertThatThrownBy(() -> hub.pull(wrongScope, subscriptionId, 5, "fixture"))
                .isInstanceOfSatisfying(ProblemException.class, e -> assertThat(e.status()).isEqualTo(404));
        var batch = items(hub.pull(subscriber, subscriptionId, 5, "fixture"));
        assertThat(batch).hasSize(1);
        var envelope = object(batch.get(0).get("event"));
        var deliveryId = uuid(batch.get(0).get("delivery_id"));
        assertThat(envelope.get("event_id")).isEqualTo(hubEventId);
        var delivered = new IntakeService.Envelope(envelope.get("event_id").toString(),
                envelope.get("event_type").toString(), uuid(envelope.get("jurisdiction_id")),
                envelope.get("organization_id").toString(), object(envelope.get("payload")));
        assertThat(intake.intake(delivered, "poll")).containsEntry("notifications", 2);
        assertThat(intake.intake(delivered, "poll")).containsEntry("outcome", "duplicate").containsEntry("notifications", 0);

        // Inject a conflicting copy directly at the recipient service to isolate its deduplication behavior.
        var altered = new LinkedHashMap<>(delivered.payload());
        altered.put("notify_principal_ids", List.of(unrelatedStaff.subject().toString()));
        var conflictingCopy = new IntakeService.Envelope(delivered.eventId(), delivered.eventType(),
                delivered.jurisdiction(), delivered.organizationId(), altered);
        assertThat(intake.intake(conflictingCopy, "poll")).containsEntry("outcome", "duplicate").containsEntry("notifications", 0);
        assertThat(inboxDb.sql("select notifications from ohn53_event_intake where event_id = ?")
                .param(delivered.eventId()).query(Integer.class).single()).isEqualTo(2);
        assertThat(deliveries.acknowledge(subscriber, deliveryId, "fixture")).containsEntry("state", "acknowledged");
        assertThat(deliveries.acknowledge(subscriber, deliveryId, "retry")).containsEntry("duplicate", true);
        assertThat(items(hub.pull(subscriber, subscriptionId, 5, "fixture"))).isEmpty();

        var referrerInbox = items(people.inbox(staff(referrer), false, 50, "en"));
        assertThat(referrerInbox).hasSize(1);
        assertThat(referrerInbox.get(0)).containsEntry("read", false).containsEntry("category", "referral_status");
        assertThat(items(people.inbox(staff(unrelatedStaff), false, 50, "en"))).isEmpty();
        assertThat(items(people.inbox(staff(receivingClinician), false, 50, "en"))).isEmpty();
        assertThat(inboxDb.sql("select count(*) from ohn53_notifications where recipient_id = ? and source_event_id = ?")
                .params(referrer.subject(), hubEventId.toString()).query(Long.class).single()).isEqualTo(1L);
        var subjectPatient = patient(uuid(delivered.payload().get("patient_id")), referrer.jurisdiction());
        assertThat(items(people.inbox(subjectPatient, false, 50, "en"))).hasSize(1);
        var otherReferral = ExchangeProbeTest.referral(ExchangeProbeTest.service.getReferral(referrer, control));
        var otherPatient = patient(uuid(otherReferral.get("patient_ref")), referrer.jurisdiction());
        assertThat(items(people.inbox(otherPatient, false, 50, "en"))).isEmpty();
    }
}
