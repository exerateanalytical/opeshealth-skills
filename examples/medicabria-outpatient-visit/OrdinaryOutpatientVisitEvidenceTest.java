package com.opeshealth.outpatient_clinical;

import com.opeshealth.orders_medication.api.RxController;
import com.opeshealth.orders_medication.api.StockController;
import com.opeshealth.orders_medication.api.StockProblemAdvice;
import com.opeshealth.orders_medication.application.RxService;
import com.opeshealth.orders_medication.application.StockService;
import com.opeshealth.orders_medication.infrastructure.JdbcRxRepository;
import com.opeshealth.orders_medication.infrastructure.JdbcStockRepository;
import com.opeshealth.orders_medication.infrastructure.OutboxStockEvents;
import com.opeshealth.orders_medication.infrastructure.RxAdapters;
import com.opeshealth.outpatient_clinical.api.ConsultationControlsController;
import com.opeshealth.outpatient_clinical.api.EncountersController;
import com.opeshealth.outpatient_clinical.api.FollowUpsController;
import com.opeshealth.outpatient_clinical.api.OutpatientProblemAdvice;
import com.opeshealth.outpatient_clinical.api.TriageController;
import com.opeshealth.outpatient_clinical.application.ConsultationControlsService;
import com.opeshealth.outpatient_clinical.application.EncounterService;
import com.opeshealth.outpatient_clinical.application.FollowUpService;
import com.opeshealth.outpatient_clinical.application.TriageService;
import com.opeshealth.outpatient_clinical.infrastructure.JdbcOutpatientRepository;
import com.opeshealth.outpatient_clinical.infrastructure.JdbcW3OutpatientRepository;
import com.opeshealth.outpatient_clinical.infrastructure.OutboxOutpatientEvents;
import com.opeshealth.patient_access.api.PatientAccessProblemAdvice;
import com.opeshealth.patient_access.api.PatientsController;
import com.opeshealth.patient_access.application.ClinicNumberFormat;
import com.opeshealth.patient_access.application.PatientService;
import com.opeshealth.patient_access.infrastructure.JdbcIdempotencyStore;
import com.opeshealth.patient_access.infrastructure.JdbcPatientRepository;
import com.opeshealth.patient_access.infrastructure.OutboxPatientEvents;
import com.opeshealth.platform.application.ClinicalGateService;
import com.opeshealth.platform.application.TenantContextHolder;
import com.opeshealth.platform.application.W3GateService;
import com.opeshealth.platform.domain.TenantContext;
import com.opeshealth.platform.infrastructure.persistence.JdbcClinicalGateStore;
import com.opeshealth.platform.infrastructure.persistence.JdbcIdempotencyKeys;
import com.opeshealth.platform.infrastructure.persistence.JdbcTenantFeatureFlags;
import com.opeshealth.platform.infrastructure.persistence.JdbcW3GateStore;
import com.opeshealth.platform.infrastructure.persistence.RlsTenantScopedTransactions;
import com.opeshealth.revenue_cycle.application.ChargePostingService;
import com.opeshealth.revenue_cycle.infrastructure.JdbcCatalogueRepository;
import com.opeshealth.revenue_cycle.infrastructure.JdbcRevenueRepository;
import com.opeshealth.revenue_cycle.infrastructure.JdbcTariffRepository;
import com.opeshealth.revenue_cycle.infrastructure.OutboxRevenueEvents;
import io.zonky.test.db.postgres.embedded.EmbeddedPostgres;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.time.LocalDate;
import java.util.Set;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;
import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/** Same-site control plus independent SQL reconciliation of an ordinary synthetic prescription issue. */
class OrdinaryOutpatientVisitEvidenceTest {
    static final String PATIENT = "/api/v1/patient-access/patients";
    static final String OP = "/api/v1/outpatient-clinical";
    static final String ORDERS = "/api/v1/orders-medication";
    static final String RX = ORDERS + "/prescription-orders";
    static final String TENANT = "ordinary_visit";
    final JsonMapper json = JsonMapper.builder().build();
    MockMvc mvc;
    JdbcTemplate owner;

    void connect(EmbeddedPostgres pg) throws Exception {
        Path migrations = Path.of(getClass().getResource("/db/migration").toURI());
        try (var dirs = Files.list(migrations)) {
            String[] locations = dirs.filter(Files::isDirectory)
                    .map(d -> "classpath:db/migration/" + d.getFileName()).toArray(String[]::new);
            Flyway.configure().dataSource(pg.getPostgresDatabase()).locations(locations).load().migrate();
        }
        owner = new JdbcTemplate(pg.getPostgresDatabase());
        owner.execute("create role visit_app login password 'local_fixture' in role opes_app nosuperuser nobypassrls");
        owner.update("insert into platform.tenants (tenant_id,display_name) values (?,?)", TENANT,"Synthetic Clinic");
        for (String module : new String[]{"patient_access","outpatient_clinical","orders_medication"})
            owner.update("insert into platform.tenant_feature_flags (tenant_id,flag,enabled) values (?,?,true)", TENANT,"api." + module);

        for (String gate : new String[]{"triage_scoring","decision_support_alerts"})
            owner.update("insert into platform.clinical_gate (tenant_id,gate,enabled,signoff_reference,policy_version,changed_by,changed_at) values (?,?,true,'SYNTHETIC','fixture-1','fixture',now())", TENANT, gate);
        owner.update("insert into platform.w3_gate (tenant_id,gate,enabled,signoff_reference,policy_version,changed_by,changed_at) values (?,'consultation_record_controls',true,'SYNTHETIC','fixture-1','fixture',now())", TENANT);

        var ds = new DriverManagerDataSource(pg.getJdbcUrl("visit_app","postgres"),"visit_app","local_fixture");
        var jdbc = new JdbcTemplate(ds);
        var tx = new RlsTenantScopedTransactions(new DataSourceTransactionManager(ds), jdbc);
        var flags = new JdbcTenantFeatureFlags(tx, jdbc);
        var idem = new JdbcIdempotencyKeys(jdbc);
        var clock = Clock.systemUTC();
        var patients = new PatientService(tx, new JdbcPatientRepository(jdbc), new OutboxPatientEvents(jdbc),
                ClinicNumberFormat.legacy(clock), clock, new JdbcIdempotencyStore(jdbc));
        var directory = new com.opeshealth.outpatient_clinical.infrastructure.PatientAccessPatientDirectory(patients);
        var notes = new JdbcOutpatientRepository(jdbc);
        var events = new OutboxOutpatientEvents(jdbc);
        var recordGates = new W3GateService(tx, new JdbcW3GateStore(jdbc), idem, clock);
        var clinicalGates = new ClinicalGateService(tx, new JdbcClinicalGateStore(jdbc), idem, clock);
        var controls = new ConsultationControlsService(tx, notes, new JdbcW3OutpatientRepository(jdbc), idem, recordGates, clock);
        var encounters = new EncounterService(tx, notes, directory, events, idem, clock).withControls(controls);
        var triage = new TriageService(tx, notes, directory, events, idem, clock).withGates(clinicalGates);
        var followUps = new FollowUpService(tx, notes, directory, events, clock);
        var stockEvents = new OutboxStockEvents(jdbc);
        var stock = new StockService(tx, new JdbcStockRepository(jdbc), stockEvents, idem, clock);
        var revenue = new ChargePostingService(tx, new JdbcRevenueRepository(jdbc), new JdbcTariffRepository(jdbc),
                new JdbcCatalogueRepository(jdbc), new com.opeshealth.revenue_cycle.infrastructure.PatientAccessPatientDirectory(patients),
                new OutboxRevenueEvents(jdbc), clock, 1);
        var prescriptions = new RxService(tx, new JdbcRxRepository(jdbc), stock, new RxAdapters.EncounterConsultations(encounters),
                new RxAdapters.RevenueBilling(revenue), stockEvents, idem, clock);
        mvc = MockMvcBuilders.standaloneSetup(new PatientsController(patients, flags), new TriageController(triage, flags),
                new EncountersController(encounters, flags), new FollowUpsController(followUps, flags),
                new ConsultationControlsController(controls, triage, followUps, flags),
                new StockController(stock, flags), new RxController(prescriptions, flags))
                .setControllerAdvice(new PatientAccessProblemAdvice(), new OutpatientProblemAdvice(), new StockProblemAdvice()).build();
    }

    JsonNode request(String role, MockHttpServletRequestBuilder command, int status) throws Exception {
        TenantContextHolder.set(new TenantContext(TENANT, Set.of("site1"),"actor-" + role, Set.of(role), false));
        try {
            var response = mvc.perform(command).andReturn().getResponse();
            assertThat(response.getStatus()).as(response.getContentAsString()).isEqualTo(status);
            return json.readTree(response.getContentAsString());
        } finally {
            TenantContextHolder.clear();
        }
    }

    MockHttpServletRequestBuilder write(String path, String body, String key) {
        var command = post(path).contentType(MediaType.APPLICATION_JSON);
        if (body != null) command.content(body);
        if (key != null) command.header("Idempotency-Key", key);
        return command;
    }

    String register(String name, String phone) throws Exception {
        String body = """
                {"facilityId":"site1","fullName":"%s","age":33,"gender":"female","phone":"%s","village":"Test"}
                """.formatted(name,phone);
        return request("admin", write(PATIENT, body,"register-" + name), 201).get("id").asString();
    }

    String triage(String patient) throws Exception {
        String body = """
                {"patientId":"%s","reasonForVisit":"Routine review","symptoms":["fatigue"],"durationValue":2,
                 "durationUnit":"days","tookPriorMedication":false,"painScore":1,"vitals":{"heartRate":72}}
                """.formatted(patient);
        return request("clinician", write(OP + "/preconsults", body,"triage-" + patient), 201).at("/preconsult/id").asString();
    }

    int count(String query, Object... args) { return owner.queryForObject(query, Integer.class, args); }

    @Test
    void pharmacyIssueReplaysOnceWhileAnotherPatientRemainsInTriage() throws Exception {
        try (var pg = EmbeddedPostgres.builder().start()) {
            connect(pg);
            String patient = register("Trace Primary","+237600000201");
            String other = register("Trace Control","+237600000202");
            String visit = triage(patient);
            String waiting = triage(other);
            JsonNode lot = request("clinician",write(ORDERS + "/stock-lots","""
                    {"facilityId":"site1","name":"Synthetic A","genericName":"A","category":"antimalarial","form":"tablet",
                     "unit":"units","quantity":40,"minThreshold":1,"batchNumber":"TEST-A","expiryDate":"%s"}
                    """.formatted(LocalDate.now().plusYears(2)),"receive-lot"),201);
            String lotId = lot.get("id").asString();
            String encounterInput = """
                    {"patientId":"%s","preconsultId":"%s","clinicianName":"Synthetic Clinician","clinicianRole":"doctor",
                     "chiefComplaint":"Routine review","examinationNotes":"Synthetic examination completed","primaryDiagnosis":"Synthetic finding",
                     "followUpRequired":true,"followUpDate":"%s","followUpReason":"Clinic review"}
                    """;
            LocalDate reviewDate = LocalDate.now().plusDays(14);
            request("clinician", write(OP + "/encounters", encounterInput.formatted(patient, waiting, reviewDate),"wrong-visit"), 400);
            JsonNode recorded = request("clinician", write(OP + "/encounters", encounterInput.formatted(patient, visit, reviewDate),"exam"), 201);
            String encounter = recorded.at("/encounter/id").asString();
            String followUp = recorded.at("/followUp/id").asString();
            assertThat(recorded.get("closedVisits").asInt()).isEqualTo(1);
            JsonNode queue = request("clinician", get(OP + "/preconsults"), 200);
            assertThat(queue.get("items").size()).isOne();
            assertThat(queue.at("/items/0/preconsult/id").asString()).isEqualTo(waiting);
            assertThat(request("clinician", get(OP + "/encounters/" + encounter), 200).get("examinationNotes").asString())
                    .isEqualTo("Synthetic examination completed");
            assertThat(request("clinician", get(OP + "/encounters/" + encounter + "/signature"), 200).get("signedBy").asString()).isEqualTo("actor-clinician");
            assertThat(count("select count(*) from outpatient_clinical.encounter_signature where tenant_id=? and encounter_id=? and signed_by_actor='actor-clinician' and signed_at is not null", TENANT, encounter)).isOne();

            String orderInput = """
                    {"encounterId":"%s","prescriberLicenceNumber":"LIC-FIXTURE","signatureRef":"SIG-FIXTURE",
                     "lines":[{"medicationId":"%s","medicationName":"Synthetic A","dosage":"test unit","frequency":"test",
                     "durationDays":1,"quantity":6,"instructions":"Synthetic fixture"}]}
                    """.formatted(encounter,lotId);
            JsonNode order = request("clinician", write(RX, orderInput,"rx"), 201);
            String prescription = order.get("id").asString();
            assertThat(order.get("patientId").asString()).isEqualTo(patient);
            assertThat(order.get("signatureRef").asString()).isEqualTo("SIG-FIXTURE");
            assertThat(request("clinician", get(ORDERS + "/stock-lots/" + lotId), 200).get("stockQuantity").asInt()).isEqualTo(40);
            String rxPath = RX + "/" + prescription;
            JsonNode verified = request("pharmacist", write(rxPath + "/verification", null, null)
                    .header("If-Match", order.get("version").asLong()), 200);
            assertThat(verified.get("verifiedBy").asString()).isEqualTo("actor-pharmacist");
            assertThat(verified.get("state").asString()).isEqualTo("pharmacist_verified");
            String issue = "{\"items\":[{\"lineNo\":0,\"quantity\":6}]}";
            long version = verified.get("version").asLong();
            JsonNode filled = request("pharmacist", write(rxPath + "/dispensings", issue,"issue-once").header("If-Match", version), 200);
            assertThat(filled.at("/order/state").asString()).isEqualTo("dispensed");
            assertThat(request("pharmacist", write(rxPath + "/dispensings", issue,"issue-once").header("If-Match", version), 200)
                    .get("replay").asBoolean()).isTrue();
            assertThat(request("pharmacist", get(rxPath + "/dispensings"), 200).get("items").size()).isOne();
            assertThat(request("clinician", get(ORDERS + "/stock-lots/" + lotId), 200).get("stockQuantity").asInt()).isEqualTo(34);

            String followPath = OP + "/follow-ups/" + followUp;
            assertThat(request("clinician", get(followPath), 200).get("status").asString()).isEqualTo("pending");
            request("clinician", write(followPath + "/status","{\"status\":\"contacted\",\"note\":\"Synthetic call logged\"}", null), 200);
            assertThat(request("clinician", get(followPath), 200).get("status").asString()).isEqualTo("contacted");
            assertThat(count("""
                    select count(*) from outpatient_clinical.preconsult p
                    join outpatient_clinical.encounter e on e.tenant_id=p.tenant_id and e.patient_id=p.patient_id
                         and e.preconsult_id=p.id and e.id=p.closed_by_encounter_id
                    join outpatient_clinical.encounter_signature s on s.tenant_id=e.tenant_id and s.encounter_id=e.id
                    join outpatient_clinical.follow_up f on f.tenant_id=e.tenant_id and f.patient_id=e.patient_id and f.encounter_id=e.id
                    join orders_medication.rx_order r on r.tenant_id=e.tenant_id and r.encounter_id=e.id and r.patient_id=e.patient_id
                    join orders_medication.rx_dispensing d on d.tenant_id=r.tenant_id and d.order_id=r.id
                    join orders_medication.stock_movement m on m.tenant_id=d.tenant_id and m.lot_id=d.lot_id and m.reference=d.stock_ref
                    where p.tenant_id=? and p.patient_id=? and p.id=? and p.status='completed' and f.id=? and f.status='contacted'
                      and r.id=? and r.state='dispensed' and r.signature_ref='SIG-FIXTURE' and r.prescriber_licence_number='LIC-FIXTURE'
                      and r.prescriber_id='actor-clinician' and r.verified_by='actor-pharmacist' and d.quantity=6 and d.actor='actor-pharmacist'
                      and m.kind='dispense' and m.quantity=-6 and m.lot_id=?
                    """,TENANT,patient,visit,followUp,prescription,lotId)).isOne();
            assertThat(count("select count(*) from outpatient_clinical.preconsult where tenant_id=? and patient_id=? and id=? and status='waiting' and closed_by_encounter_id is null", TENANT, other, waiting)).isOne();
            for (String table : new String[]{"outpatient_clinical.encounter","outpatient_clinical.follow_up","orders_medication.rx_order"})
                assertThat(count("select count(*) from " + table + " where tenant_id=? and patient_id=?", TENANT, other)).isZero();
        }
    }
}
