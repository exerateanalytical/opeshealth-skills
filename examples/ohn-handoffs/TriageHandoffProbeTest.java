package org.opes.ohn.m61;

import static org.assertj.core.api.Assertions.*;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.opes.ohn.m61.adapters.out.persistence.JdbcDb;
import org.opes.ohn.m61.application.*;
import org.opes.ohn.m61.domain.Model.Actor;
import org.opes.ohn.platform.events.Outbox;
import org.opes.ohn.platform.problem.ProblemException;
import org.opes.ohn.probe.DurableFixture;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

class TriageHandoffProbeTest {
    static JdbcClient db;
    static Support service;
    static TicketService tickets;
    static PaymentService payments;
    final UUID jurisdiction = UUID.randomUUID(), facility = UUID.randomUUID();
    final Actor nurse = actor("triage_officer","triage_assessment"), receptionist = actor("receptionist","triage_reception"),
            clinician = actor("clinician","triage_consultation"), cashier = actor("cashier","triage_billing"), admin = actor("triage_admin","triage_administration");
    Actor actor(String role,String purpose) { return new Actor(UUID.randomUUID(),role,jurisdiction,facility,purpose); }
    @BeforeAll static void start() throws Exception {
        var ds=DurableFixture.migrate("61");
        db=JdbcClient.create(ds);
        var clock=Clock.systemUTC();
        var store=new JdbcDb(db,new TransactionTemplate(new DataSourceTransactionManager(ds)),new Outbox(db),clock);
        service=new Support(store,clock,new ScriptedGateways().ohn61Gateways(),ZoneId.of("Africa/Douala"),false);
        tickets=new TicketService(service,new Escalations(service));
        payments=new PaymentService(service,tickets,new Tariffs(Map.of("SYN",new Tariffs.Charge(2150,"XAF"))));
    }
    UUID department(String code,String kind,boolean triage) {
        var input=new ConfigService.DepartmentCmd(code,kind,Map.of("en",code,"fr",code),code.substring(0,1),3,triage,false,List.of("Room A"),true,null,false,null,false);
        return UUID.fromString(new ConfigService(service).createDepartment(admin,facility,input).get("id").toString());
    }
    void gate() { payments.setPolicy(admin,facility,new PaymentService.PolicyCmd("pay_before_nurse","SYN",List.of("triage_officer"),false,"SYNTHETIC-APPROVAL",0)); }
    UUID arrive(Actor who,UUID dept,UUID patient,String reason) {
        var c=new TicketService.CheckIn(facility,dept,"walk_in",patient,null,null,null,null,Map.of(),false,"en",null,null,reason,null);
        return UUID.fromString(tickets.checkIn(who,c).get("id").toString());
    }
    int version(UUID ticket) { return db.sql("select version from ohn61_tickets where id=?").param(ticket).query(Integer.class).single(); }
    String state(UUID ticket) { return db.sql("select state from ohn61_tickets where id=?").param(ticket).query(String.class).single(); }
    @Test void routineVerifiedSettlementReleasesOneQueueEntryAndMissedCallLeavesAssessmentUnstarted() {
        var dept=department("OPD","opd_general",true);
        gate();
        var id=arrive(receptionist,dept,ScriptedGateways.patient(),null);
        assertThat(state(id)).isEqualTo("payment_pending");
        assertThatThrownBy(()->tickets.callNext(nurse,dept,"triage","Room A")).isInstanceOf(ProblemException.class);
        assertThatThrownBy(()->payments.manualConfirm(cashier,id,new PaymentService.ManualConfirmation("SYN-R",2149,"XAF","cash",null,version(id)))).isInstanceOf(ProblemException.class);
        assertThat(state(id)).isEqualTo("payment_pending");
        payments.manualConfirm(cashier,id,new PaymentService.ManualConfirmation("SYN-R",2150,"XAF","cash",null,version(id)));
        assertThat(state(id)).isEqualTo("waiting");
        tickets.callNext(nurse,dept,"triage","Room A");
        assertThat(state(id)).isEqualTo("called");
        tickets.missed(nurse,id,version(id));
        assertThat(state(id)).isEqualTo("waiting");
        assertThat(db.sql("select count(*) from ohn61_tickets where id=? and triage_started_at is not null").param(id).query(Long.class).single()).isZero();
    }
    @Test void unidentifiedEmergencyEntersEmergencyQueueWithOutstandingFinances() {
        var opd=department("OPD","opd_general",true);
        var emergency=department("ER","emergency",false);
        gate();
        var id=arrive(nurse,opd,null,"synthetic immediate concern");
        assertThat(db.sql("select count(*) from ohn61_tickets where id=? and emergency and patient_id is null and department_id=? and verified_at is null").params(id,emergency).query(Long.class).single()).isOne();
        assertThat(state(id)).isNotEqualTo("payment_pending");
    }
    @Test void clinicianCallAndUnansweredRecallCannotCreateAnAttendanceTimestamp() {
        var dep=department("DENT","dental",false);
        var id=arrive(receptionist,dep,ScriptedGateways.patient(),null);
        tickets.callNext(clinician,dep,"consultation","Room A");
        assertThat(state(id)).isEqualTo("consult_called");
        tickets.missed(clinician,id,version(id));
        assertThat(state(id)).isEqualTo("triaged");
        assertThat(db.sql("select count(*) from ohn61_tickets where id=? and consultation_started_at is not null").param(id).query(Long.class).single()).isZero();
        tickets.callNext(clinician,dep,"consultation","Room A");
        tickets.startConsultation(clinician,id,version(id));
        assertThat(db.sql("select count(*) from ohn61_tickets where id=? and consultation_started_at is not null and state='in_consultation'").param(id).query(Long.class).single()).isOne();
    }
}
