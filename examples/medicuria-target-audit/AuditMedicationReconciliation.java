package org.medicuria.medication;

import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Clock;
import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import org.medicuria.http.BearerAdmission;
import org.medicuria.safety.SafetyJson;
import org.medicuria.safety.SafetyPgFixture;
import org.medicuria.security.TrustedAccessContext;
import org.medicuria.security.TrustedSessionAdmission;

/** Synthetic application replay of medication-reconciliation-at-transitions/1 on the pinned target. */
public class AuditMedicationReconciliation {
    private static final String EDITOR = "synthetic_order_writer_001";
    private static final String REVIEWER = "synthetic_order_checker_002";
    private static final String READER = "synthetic_independent_reader_003";
    private static final String HOME_DRUG = "Synthetic home-only item";
    private static final String SOURCE = "SYNTH-HOME-INTERVIEW";
    private static final String RATIONALE = "Synthetic prescriber review: intentionally omitted on this encounter";
    private final HttpClient http = HttpClient.newHttpClient();
    private final URI base;
    private AuditMedicationReconciliation(int port) {
        base = URI.create("http://127.0.0.1:" + port + "/api/v1/medication/");
    }

    private static void require(boolean value, String reason) {
        if (!value) throw new AssertionError(reason);
    }

    private static Map<String,Object> command(Map<String,Object> values) {
        Map<String,Object> result = new HashMap<>(values);
        result.put("commandId", UUID.randomUUID().toString());
        return result;
    }

    private Map<String,Object> call(String resource, String actor, Map<String,Object> body, int expected) throws Exception {
        var request = HttpRequest.newBuilder(base.resolve(resource)).header("Authorization", "Bearer " + actor);
        if (body != null) {
            request.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofString(SafetyJson.render(body)));
        }
        var response = http.send(request.build(), HttpResponse.BodyHandlers.ofString());
        require(response.statusCode() == expected, resource + " returned " + response.statusCode() + ", expected " + expected + ": " + response.body());
        return SafetyJson.parseObject(response.body());
    }

    @SuppressWarnings("unchecked")
    private static List<Map<String,Object>> rows(Map<String,Object> result, String key) {
        return (List<Map<String,Object>>) result.get(key);
    }

    private static Map<String,Object> by(List<Map<String,Object>> rows, String key, Object expected) {
        return rows.stream().filter(row -> expected.equals(row.get(key))).findFirst().orElseThrow(
            () -> new AssertionError("Expected an independently retrievable row by " + key));
    }

    private static Map<String,Object> home(String disposition, String reason) {
        return Map.of("sourceType", "REPORTED", "sourceRef", SOURCE, "reportedText", HOME_DRUG,
            "discrepancy", true, "discrepancyNote", reason, "disposition", disposition);
    }

    private void verify(UUID patient, UUID encounter, UUID receivingOrder, UUID receivingItem,
                        UUID reviewerId) throws Exception {
        String records = "patients/" + patient + "/reconciliations";
        String orders = "patients/" + patient + "/orders";
        var baseline = rows(call(orders, READER, null, 200), "items");
        require(baseline.size() == 1 && receivingOrder.toString().equals(baseline.getFirst().get("orderId"))
            && !HOME_DRUG.equals(baseline.getFirst().get("medication")), "Home medication must be absent from receiving orders");
        var receiving = Map.of("sourceType", "PRESCRIBED", "sourceRef", receivingOrder.toString(),
            "formularyEntryId", receivingItem.toString(), "formularyVersion", 1L, "discrepancy", false, "disposition", "CONTINUE");
        var initial = Map.of("encounterId", encounter.toString(), "lines", List.of(
            home("UNRESOLVED", "Synthetic reported home item missing from the receiving orders"), receiving));
        String original = (String) call(records, EDITOR, command(initial), 201).get("reconciliationId");
        var refusal = call("reconciliations/" + original + "/decision", REVIEWER, command(Map.of("decision", "CONFIRM")), 409);
        require(SafetyJson.render(refusal).contains("unresolved_lines"), "Wrong cause for blocked signature");

        var unresolved = by(rows(call(records, READER, null, 200), "items"), "reconciliationId", original);
        require("SUBMITTED".equals(unresolved.get("status")), "Refused signature must leave a submitted comparison");
        require("UNRESOLVED".equals(by(rows(unresolved,"lines"), "sourceRef", SOURCE).get("disposition")), "Missing reported discrepancy");
        require(receivingItem.toString().equals(by(rows(unresolved,"lines"), "sourceRef", receivingOrder.toString()).get("formularyEntryId")),
            "Comparison lost the reference to the actual receiving order");

        call("reconciliations/" + original + "/decision", REVIEWER,
            command(Map.of("decision", "REJECT", "reasonCode", "SYNTH_REVIEW_REQUIRED")), 200);
        var corrected = Map.of("encounterId", encounter.toString(), "lines", List.of(home("STOP", RATIONALE), receiving));
        String replacement = (String) call(records, EDITOR, command(corrected), 201).get("reconciliationId");
        call("reconciliations/" + replacement + "/decision", REVIEWER, command(Map.of("decision", "CONFIRM")), 200);

        var both = rows(call(records, READER, null, 200), "items");
        var finalRecord = by(both, "reconciliationId", replacement);
        var decided = by(rows(finalRecord, "lines"), "sourceRef", SOURCE);
        require(both.size() == 2 && "REJECTED".equals(by(both, "reconciliationId", original).get("status")), "Lost first comparison");
        require("CONFIRMED".equals(finalRecord.get("status")) && reviewerId.toString().equals(finalRecord.get("decidedBy")), "Unsigned final decision");
        require(encounter.toString().equals(finalRecord.get("encounterId")), "Wrong encounter");
        require("STOP".equals(decided.get("disposition")) && RATIONALE.equals(decided.get("discrepancyNote"))
            && Boolean.TRUE.equals(decided.get("discrepancy")) && "REPORTED".equals(decided.get("sourceType"))
            && HOME_DRUG.equals(decided.get("reportedText")), "Could not independently retrieve retained action, reason and source");
        var unchanged = rows(call(orders, READER, null, 200), "items");
        require(unchanged.size() == 1 && receivingOrder.toString().equals(unchanged.getFirst().get("orderId")), "Comparison generated an extra order");
        System.out.println("unresolved_signature=409 comparison_sources=2");
        System.out.println("independent_read=confirmed action=STOP rationale=matched home_source=matched reviewing_prescriber=matched");
        System.out.println("original_comparison=retained receiving_orders=1 home_item_in_receiving_orders=0");
    }

    public static void main(String[] args) throws Exception {
        if (!"1".equals(System.getenv("MEDICURIA_CC_PG_TEST"))) throw new IllegalStateException("Disposable synthetic database required");
        var fixture = new MedicationPgSupport();
        fixture.configured();
        UUID patient = fixture.fx.patient(), encounter = UUID.randomUUID();
        var editor = SafetyPgFixture.seeing(fixture.prescriber(), patient);
        var reviewer = SafetyPgFixture.seeing(fixture.fx.who(Set.of("medication:prescribe","medication:reconcile:check","medication:read")), patient);
        var reader = SafetyPgFixture.seeing(fixture.fx.who(Set.of("medication:read")), patient);
        fixture.assessAllergy(editor,patient);
        var input = MedicationPgSupport.input(patient, encounter);
        var result = fixture.svc(editor).draft(editor,UUID.randomUUID(),input,fixture.now());
        UUID order = UUID.fromString((String)result.get("orderId"));
        fixture.svc(editor).authorize(editor,UUID.randomUUID(),order,1,MedicationPgSupport.rev(patient),null,fixture.now());

        Map<String,TrustedAccessContext> accounts = Map.of(EDITOR,editor, REVIEWER,reviewer, READER,reader);
        Instant now = Instant.now();
        var sessions = new TrustedSessionAdmission(token -> Optional.ofNullable(accounts.get(token)).map(a ->
                new TrustedSessionAdmission.VerifiedIdentity("synthetic-audit","synthetic-target",a.actorId(),a.tenantId(),
                    a.facilityId(),now.minusSeconds(30),now.plusSeconds(900),true,false)),
            identity -> accounts.values().stream().filter(a -> a.actorId().equals(identity.actor())).findFirst().map(a ->
                new TrustedSessionAdmission.Privileges(a.capabilities(),a.permittedPatientIds(),true,true)),
            "synthetic-audit","synthetic-target");
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", new MedicationHttpHandler(new BearerAdmission(sessions),fixture.fx::scoped,
            MedicationHttpHandler.over(fixture.on,MedicationPgSupport.drugs(fixture),fixture.evaluator),fixture.on,Clock.systemUTC()));
        server.start();
        try {
            new AuditMedicationReconciliation(server.getAddress().getPort()).verify(patient,encounter,order,input.formularyEntryId(),reviewer.actorId());
        } finally {
            server.stop(0);
        }
    }
}
