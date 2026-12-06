package org.medicuria.specialty;

import static org.junit.jupiter.api.Assertions.*;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import javax.sql.DataSource;
import org.junit.jupiter.api.Test;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.web.server.context.WebServerApplicationContext;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** Exercises the installed legacy M17 episode API. Synthetic narrative values are clinician statements. */
@SpringBootTest(classes={SpecialtyApi.class, SpecialtyApplication.Errors.class,
        SpecialtyJwtHttpIntegrationTest.Cfg.class, AuditSpecialtyEpisodeCases.Directory.class},
        webEnvironment=SpringBootTest.WebEnvironment.RANDOM_PORT, properties="medicuria.specialty.role=medicuria_specialty_runtime")
class AuditSpecialtyEpisodeCases extends SpecialtyJwtHttpIntegrationTest {
    static final UUID PATIENT = UUID.randomUUID(), OTHER = UUID.randomUUID(), CLINICIAN = UUID.randomUUID();
    static final JsonMapper JSON = JsonMapper.builder().build();
    static final String API = "/api/v1/specialty";
    String write, read, path, ctl, pkg;
    JsonNode originalControl;
    final LocalDate day = LocalDate.now();

    @TestConfiguration static class Directory {
        @Bean @Primary SpecialtyStore knownPatients(DataSource db) {
            return new SpecialtyStore(new JdbcTemplate(db), JSON, new DataSourceTransactionManager(db),
                    (a,p) -> Set.of(PATIENT,OTHER).contains(p), "medicuria_specialty_runtime");
        }
    }

    JsonNode request(String method,String route,String actor,Object data,int status) throws Exception {
        var r = call(method, API+route, actor, data==null ? null : JSON.writeValueAsString(data));
        assertEquals(status,r.statusCode(),()->route+" returned "+r.body());
        return JSON.readTree(r.body());
    }
    JsonNode post(String route,Object data,int status) throws Exception { return request("POST",route,write,data,status); }
    JsonNode get(String route) throws Exception { return request("GET",route,read,null,200); }
    static String id(JsonNode row) { return row.get("id").asString(); }
    static JsonNode row(JsonNode list,String key) {
        for (var r : list) if (id(r).equals(key)) return r;
        throw new AssertionError("record absent: "+key);
    }
    JsonNode content(String reference) throws Exception { return JSON.readTree(row(get(path).get("assessments"),reference).get("content").asString()); }
    String open(UUID patient,String pathway) throws Exception {
        return "/episodes/"+id(post("/episodes",Map.of("patientRef",patient,"packageCode",pkg,"pathwayId",pathway,
                "responsibleClinician",CLINICIAN,"episodeStart",day.minusDays(7).toString()),201));
    }
    void begin(String code) throws Exception {
        pkg=code;
        write=good(CLINICIAN,"m17:enrol","m17:assess","m17:advance","m17:followup","m17:link","m17:close");
        read=good(UUID.randomUUID(),"m17:read");
        String maker=good(MAKER,"m17:configure"), verifier=good(CHECKER,"m17:approve_config");
        var v1=Map.of("expectedVersion",1);
        var packageId=id(request("POST","/config/packages",maker,Map.of("packageCode",pkg,"protocolRef","LOCAL-FIXTURE"),201));
        request("POST","/config/packages/"+packageId+"/approve",verifier,v1,200);
        String plan=id(request("POST","/config/pathways",maker,Map.of("packageCode",pkg,"pathwayCode","TEST_PATH",
                "pathwayVersion",1,"labelEn","Example","labelFr","Exemple","protocolRef","LOCAL-FIXTURE"),201));
        request("POST","/config/pathways/"+plan+"/approve",verifier,v1,200);
        request("POST","/config/closure-reasons",maker,Map.of("code","REVIEWED","labelEn","Reviewed","labelFr","Revu"),201);
        path=open(PATIENT,plan); ctl=open(OTHER,plan);
        post(ctl+"/assessments",Map.of("kindCode","CONTROL","content",Map.of("patient","unrelated")),201);
        originalControl=get(ctl);
    }
    void control() throws Exception { assertEquals(originalControl,get(ctl)); }
    String assessment(String kind,Object value) throws Exception { return id(post(path+"/assessments",Map.of("kindCode",kind,"content",value),201)); }
    void start() throws Exception { post(path+"/start-treatment",Map.of("expectedVersion",2),200); }
    String schedule(String purpose,LocalDate due) throws Exception {
        return id(post(path+"/followups",Map.of("purposeCode",purpose,"dueOn",due.toString()),201));
    }
    void resolve(String follow,String status) throws Exception { post("/followups/"+follow+"/resolve",Map.of("result",status),200); }
    JsonNode due() throws Exception { return get("/episodes?package="+pkg+"&followupDue=true"); }
    void storedDate(String followId, LocalDate expected, JsonNode apiDate) {
        String stored = admin.queryForObject("select due_on::text from medicuria_specialty.followups where id=?",String.class,UUID.fromString(followId));
        assertEquals(expected.toString(),stored);
        String wire = apiDate.asString();
        LocalDate represented = wire.contains("T") ? Instant.parse(wire).atZone(ZoneId.systemDefault()).toLocalDate() : LocalDate.parse(wire);
        assertEquals(expected,represented);
        System.out.println("M17_DATE zone="+ZoneId.systemDefault()+" sql="+stored+" api="+wire);
    }
    void capture(String name,String purpose,JsonNode worklist,JsonNode detail,String expected) throws Exception {
        String root=System.getenv("M17_AUDIT_OUTPUT");
        if(root==null)return;
        Path file=Path.of(root,name);
        Files.writeString(file,JSON.writeValueAsString(Map.of("worklist",worklist,"detail",detail,"expected",expected,"purpose",purpose)));
    }
    static String episodeId(String url) { return url.substring(url.lastIndexOf('/')+1); }
    ConfigurableApplicationContext server() {
        return new SpringApplicationBuilder(SpecialtyApi.class,SpecialtyApplication.Errors.class,
                SpecialtyJwtHttpIntegrationTest.Cfg.class,Directory.class).run("--server.port=0",
                "--spring.main.banner-mode=off","--medicuria.specialty.role=medicuria_specialty_runtime");
    }

    @Test void chronicGoalsAndOverdueReview() throws Exception {
        begin("ENDOCRINOLOGY_CHRONIC");
        var goals=Map.of("goalA",Map.of("status","UNKNOWN","reason","NO_MEASUREMENT"),"goalB",Map.of("status","UNMET","source","clinical review"));
        String assessment=assessment("GOAL_REVIEW",goals);
        start();
        resolve(schedule("ADMINISTRATIVE_CHECK",day),"COMPLETED");
        assertEquals(JSON.valueToTree(goals),content(assessment));
        assertTrue(get(path).get("outcome").isNull());
        assertEquals("COMPLETED",get(path).at("/followups/0/status").asString());
        String overdue=schedule("CLINICAL_REVIEW",day.minusDays(2));
        JsonNode original=row(due(),episodeId(path));
        int originalPort=port;
        try {
            try(var first=server()) {
                port=((WebServerApplicationContext)first).getWebServer().getPort();
                schedule("ADMINISTRATIVE_APPOINTMENT",day.plusDays(3));
                assertEquals(original,row(due(),episodeId(path)));
            }
            try(var restarted=server()) {
                port=((WebServerApplicationContext)restarted).getWebServer().getPort();
                assertEquals(original,row(due(),episodeId(path)));
                assertEquals(1,original.get("followups_due").asInt());
                assertEquals(CLINICIAN.toString(),original.get("responsible_clinician").asString());
                var dueTask=row(get(path).get("followups"),overdue);
                assertEquals("SCHEDULED",dueTask.get("status").asString());
                assertEquals("CLINICAL_REVIEW",dueTask.get("purpose_code").asString());
                storedDate(overdue,day.minusDays(2),dueTask.get("due_on"));
                capture("calendar.json","CLINICAL_REVIEW",due(),get(path),day.minusDays(2).toString());
                control();
            }
        } finally { port=originalPort; }
    }

    @Test void missedTherapyAndAccessibleReplacement() throws Exception {
        begin("REHABILITATION");
        assessment("MOBILITY_REVIEW",Map.of("goal","synthetic mobility"));
        start();
        String missed=schedule("THERAPY_SESSION",day);
        resolve(missed,"MISSED");
        assertEquals("invalid_transition",post("/followups/"+missed+"/resolve",Map.of("result","COMPLETED"),409).get("error").asString());
        String alt=assessment("ACCESS_PLAN",Map.of("revisedProvider",CHECKER.toString(),"arrangement","agreed accessible location"));
        String next=schedule("ACCESSIBLE_REASSESSMENT",day.plusDays(4));
        var chart=get(path);
        assertEquals("MISSED",row(chart.get("followups"),missed).get("status").asString());
        assertEquals("SCHEDULED",row(chart.get("followups"),next).get("status").asString());
        assertEquals(0,admin.queryForObject("select count(*) from medicuria_specialty.followups where episode_id=? and status='COMPLETED'",
                Integer.class,UUID.fromString(episodeId(path))));
        assertEquals(CHECKER.toString(),content(alt).get("revisedProvider").asString());
        storedDate(next,day.plusDays(4),row(chart.get("followups"),next).get("due_on"));
        assertEquals(CLINICIAN.toString(),chart.get("responsible_clinician").asString());
        capture("rehab-calendar.json","ACCESSIBLE_REASSESSMENT",get("/episodes?package="+pkg),chart,day.plusDays(4).toString());
        control();
    }

    @Test void twoWoundsAndPhotoDeclined() throws Exception {
        begin("DERMATOLOGY");
        String heel=assessment("WOUND_REVIEW",Map.of("site","left heel","state","OPEN"));
        String right=assessment("WOUND_REVIEW",Map.of("site","right ankle","state","OPEN","plan","continue scheduled review"));
        start();
        String lf=schedule("LEFT_HEEL_REVIEW",day), rf=schedule("RIGHT_ANKLE_REVIEW",day);
        String healed=id(post(path+"/assessments",Map.of("kindCode","WOUND_REVIEW","supersedesId",heel,
                "content",Map.of("site","left heel","state","HEALED")),201));
        resolve(lf,"COMPLETED");
        var chart=get(path);
        assertEquals(heel,row(chart.get("assessments"),healed).get("supersedes_id").asString());
        assertEquals("HEALED",content(healed).get("state").asString());
        assertEquals("OPEN",content(right).get("state").asString());
        assertEquals("SCHEDULED",row(chart.get("followups"),rf).get("status").asString());
        assertEquals(1,row(due(),episodeId(path)).get("followups_due").asInt());
        var attemptedClose=post(path+"/close",Map.of("expectedVersion",3,"closureReasonCode","REVIEWED","outcome",Map.of("site","left heel")),409);
        assertEquals("open_followups",attemptedClose.get("error").asString());
        String noPhoto=assessment("URGENT_SITE_REVIEW",Map.of("site","right ankle","photography","DECLINED","findings","synthetic concern","plan","urgent referral requested"));
        assertEquals("DECLINED",content(noPhoto).get("photography").asString());
        var refusal=post(path+"/order-links",Map.of("linkKind","REFERRAL","ownerModule","M16","externalRef",UUID.randomUUID()),422);
        assertEquals("record_owner_unverified",refusal.get("error").asString());
        assertTrue(get(path).get("orderLinks").isEmpty());
        control();
    }

    @Test void caregiverConcernAndProfessionalDisposition() throws Exception {
        begin("PEDIATRICS_NEONATOLOGY");
        String concern=assessment("CAREGIVER_CONCERN",Map.of("reportedBy","synthetic caregiver","concern","developmental concern"));
        String screen=assessment("SCREEN_REVIEW",Map.of("reportedResult","REASSURING","source","synthetic screen"));
        String disposition=id(request("POST",path+"/assessments",good(CHECKER,"m17:assess"),Map.of("kindCode","CLINICIAN_DISPOSITION",
                "content",Map.of("concernRef",concern,"screenRef",screen,"decision","specialty review requested")),201));
        assertEquals(3,get(path).get("assessments").size());
        assertEquals("developmental concern",content(concern).get("concern").asString());
        assertEquals(concern,content(disposition).get("concernRef").asString());
        assertEquals(CHECKER.toString(),row(get(path).get("assessments"),disposition).get("recorded_by").asString());
        assertTrue(get(path).get("orderLinks").isEmpty());
        control();
    }

    @Test void interruptedCycleAndLateConcern() throws Exception {
        begin("ONCOLOGY");
        assessment("CYCLE_PLAN",Map.of("components",List.of("A","B")));
        start();
        var statement=Map.of("A",Map.of("planned",6,"documentedAsDelivered",2,"remaining",4),
                "B",Map.of("planned",3,"documentedAsDelivered",0,"status","WITHHELD"),"cause","synthetic interruption");
        String note=assessment("INTERRUPTION",statement);
        assertEquals(JSON.valueToTree(statement),content(note));
        post(path+"/close",Map.of("expectedVersion",3,"closureReasonCode","REVIEWED","outcome",Map.of("summary","interrupted")),200);
        var afterHours=get(path);
        assertEquals("CLOSED",afterHours.get("status").asString());
        assertEquals(JSON.valueToTree(statement),JSON.readTree(row(afterHours.get("assessments"),note).get("content").asString()));
        var late=Map.of("kindCode","AFTER_HOURS_REVIEW","content",Map.of("newConcern","synthetic late report"));
        assertEquals("invalid_transition",post(path+"/assessments",late,409).get("error").asString());
        assertEquals("invalid_transition",post(path+"/followups",Map.of("dueOn",day.plusDays(1).toString(),"purposeCode","ONCOLOGY_REVIEW"),409).get("error").asString());
        assertEquals(afterHours,get(path));
        control();
    }

    @Test void ambiguousToothNotation() throws Exception {
        begin("DENTISTRY");
        String plan=assessment("EXTERNAL_PLAN",Map.of("source","synthetic external plan","tooth","12","numberingSystem","UNSPECIFIED"));
        assertEquals("UNSPECIFIED",content(plan).get("numberingSystem").asString());
        start();
        var chart=get(path);
        assertEquals("TREATMENT_FOLLOWUP",chart.get("status").asString());
        assertEquals(1,chart.get("assessments").size());
        assertTrue(chart.get("orderLinks").isEmpty());
        assertTrue(chart.get("outcome").isNull());
        control();
    }
}
