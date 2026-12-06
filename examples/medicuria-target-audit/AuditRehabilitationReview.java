package org.medicuria.specialty;

import static org.junit.jupiter.api.Assertions.*;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import javax.sql.DataSource;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import tools.jackson.databind.json.JsonMapper;

/** Run the named method on a disposable database. The upstream fixture recreates its M17 schema. */
@SpringBootTest(classes = {SpecialtyApi.class, SpecialtyApplication.Errors.class,
        SpecialtyJwtHttpIntegrationTest.Cfg.class, AuditRehabilitationReview.KnownPatients.class},
        webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "medicuria.specialty.role=medicuria_specialty_runtime")
class AuditRehabilitationReview extends SpecialtyJwtHttpIntegrationTest {
    private static final UUID SUBJECT = UUID.randomUUID();
    private static final UUID CONTROL = UUID.randomUUID();
    private static final String ROOT = "/api/v1/specialty";
    private static final JsonMapper JSON = JsonMapper.builder().build();

    @TestConfiguration
    static class KnownPatients {
        @Bean @Primary
        SpecialtyStore pairedPatientsStore(DataSource ds) {
            return new SpecialtyStore(new JdbcTemplate(ds), JSON, new DataSourceTransactionManager(ds),
                    (actor, patient) -> Set.of(SUBJECT, CONTROL).contains(patient), "medicuria_specialty_runtime");
        }
    }

    private Map<?, ?> request(String method, String path, String bearer, Map<String, ?> input, int expected)
            throws Exception {
        var reply = call(method, ROOT + path, bearer, input == null ? null : JSON.writeValueAsString(input));
        assertEquals(expected, reply.statusCode(), () -> path + " returned " + reply.body());
        return JSON.readValue(reply.body(), Map.class);
    }

    private String openEpisode(UUID patient, String pathway, UUID clinician, String token) throws Exception {
        var result = request("POST", "/episodes", token, Map.of("patientRef", patient, "packageCode", "REHABILITATION",
                "pathwayId", pathway, "responsibleClinician", clinician, "episodeStart", LocalDate.now().toString()), 201);
        return "/episodes/" + result.get("id");
    }

    private List<?> rows(Map<?, ?> chart, String collection) {
        return (List<?>) chart.get(collection);
    }

    @Test void completedFollowupsLeaveUnmeasuredFunctionUnchanged() throws Exception {
        var therapist = UUID.randomUUID();
        var reviewer = UUID.randomUUID();
        var makerToken = good(MAKER, "m17:configure");
        var approverToken = good(CHECKER, "m17:approve_config");
        var therapistToken = good(therapist, "m17:enrol", "m17:assess", "m17:advance", "m17:followup");
        var reviewToken = good(reviewer, "m17:read", "m17:close");
        var readOnly = good(UUID.randomUUID(), "m17:read");
        var protocol = "SYNTHETIC-REVIEW";
        var pkg = request("POST", "/config/packages", makerToken,
                Map.of("packageCode", "REHABILITATION", "protocolRef", protocol), 201);
        request("POST", "/config/packages/" + pkg.get("id") + "/approve", approverToken, Map.of("expectedVersion", 1), 200);
        var draft = request("POST", "/config/pathways", makerToken, Map.of("packageCode", "REHABILITATION",
                "pathwayCode", "SYNTH_REVIEW", "pathwayVersion", 1, "labelEn", "Synthetic review",
                "labelFr", "Revue synthétique", "protocolRef", protocol), 201);
        request("POST", "/config/pathways/" + draft.get("id") + "/approve", approverToken, Map.of("expectedVersion", 1), 200);
        request("POST", "/config/closure-reasons", makerToken, Map.of("code", "REVIEW_RECORDED",
                "labelEn", "Review recorded", "labelFr", "Revue enregistrée"), 201);

        var target = openEpisode(SUBJECT, draft.get("id").toString(), therapist, therapistToken);
        var control = openEpisode(CONTROL, draft.get("id").toString(), therapist, therapistToken);
        request("POST", target + "/assessments", therapistToken, Map.of("kindCode", "FUNCTIONAL_BASELINE",
                "content", Map.of("goal", "synthetic mobility goal", "baselineObservation", "baseline only")), 201);
        request("POST", control + "/assessments", therapistToken, Map.of("kindCode", "FUNCTIONAL_BASELINE",
                "content", Map.of("controlObservation", "separate patient")), 201);
        var controlBefore = request("GET", control, readOnly, null, 200);
        request("POST", target + "/start-treatment", therapistToken, Map.of("expectedVersion", 2), 200);
        for (int index = 0; index < 2; index++) {
            var followup = request("POST", target + "/followups", therapistToken,
                    Map.of("purposeCode", "THERAPY_FOLLOWUP", "dueOn", LocalDate.now().plusDays(index).toString()), 201);
            request("POST", "/followups/" + followup.get("id") + "/resolve", therapistToken, Map.of("result", "COMPLETED"), 200);
        }

        var completed = request("GET", target, readOnly, null, 200);
        assertEquals("TREATMENT_FOLLOWUP", completed.get("status"));
        assertNull(completed.get("outcome"));
        assertEquals(1, rows(completed, "assessments").size());
        var visits = rows(completed, "followups");
        assertEquals(2, visits.size());
        assertTrue(visits.stream().allMatch(row -> "COMPLETED".equals(((Map<?, ?>) row).get("status"))));

        var outcome = Map.of("functionalOutcome", "UNKNOWN", "basis", "NO_REPEAT_FUNCTIONAL_OBSERVATION");
        var closure = Map.of("expectedVersion", 3, "closureReasonCode", "REVIEW_RECORDED", "outcome", outcome);
        request("POST", target + "/close", readOnly, closure, 403);
        var missing = request("POST", target + "/close", reviewToken, Map.of("expectedVersion", 3,
                "closureReasonCode", "REVIEW_RECORDED", "outcome", Map.of()), 422);
        assertTrue(missing.containsValue("outcome_required"), missing::toString);
        request("POST", target + "/close", reviewToken, closure, 200);

        var finalChart = request("GET", target, readOnly, null, 200);
        assertEquals("CLOSED", finalChart.get("status"));
        assertEquals(reviewer.toString(), finalChart.get("closed_by"));
        assertNotNull(finalChart.get("closed_at"));
        assertEquals("REVIEW_RECORDED", finalChart.get("closure_reason_code"));
        assertEquals(outcome, JSON.readValue(finalChart.get("outcome").toString(), Map.class));
        assertEquals(completed.get("assessments"), finalChart.get("assessments"));
        // Exercise an independently authored achievement assertion on a separate episode with no repeated measure.
        var unmeasured = openEpisode(SUBJECT, draft.get("id").toString(), therapist, therapistToken);
        request("POST", unmeasured + "/assessments", therapistToken, Map.of("kindCode", "FUNCTIONAL_BASELINE",
                "content", Map.of("goal", "synthetic mobility goal", "baselineObservation", "baseline only")), 201);
        request("POST", unmeasured + "/start-treatment", therapistToken, Map.of("expectedVersion", 2), 200);
        var unsupported = Map.of("functionalOutcome", "ACHIEVED");
        request("POST", unmeasured + "/close", reviewToken, Map.of("expectedVersion", 3,
                "closureReasonCode", "REVIEW_RECORDED", "outcome", unsupported), 200);
        var claimed = request("GET", unmeasured, readOnly, null, 200);
        assertEquals(unsupported, JSON.readValue(claimed.get("outcome").toString(), Map.class));
        assertEquals(1, rows(claimed, "assessments").size());
        assertTrue(rows(claimed, "followups").isEmpty());
        assertEquals(controlBefore, request("GET", control, readOnly, null, 200));
    }
}
