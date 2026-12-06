import static org.assertj.core.api.Assertions.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.opes.ohn.m27.adapters.out.gateways.SyntheticGateways;
import org.opes.ohn.m27.adapters.out.persistence.JdbcExchangeStore;
import org.opes.ohn.m27.application.ExchangeService;
import org.opes.ohn.m27.domain.Model.Actor;
import org.opes.ohn.platform.events.Outbox;
import org.opes.ohn.platform.problem.ProblemException;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.datasource.*;
import org.springframework.transaction.support.TransactionTemplate;

class ExchangeProbeTest {
    static final Clock CLOCK = Clock.systemUTC();
    static final UUID JURISDICTION = UUID.randomUUID();
    static final Actor SENDER = actor(), RECEIVER = actor(), OTHER = actor();
    static JdbcClient db;
    static ExchangeService service;
    static Actor actor() {
        return new Actor(UUID.randomUUID(), "care_coordinator", JURISDICTION, UUID.randomUUID(), "referral_exchange");
    }
    @BeforeAll static void initialize() throws Exception {
        var ds = org.opes.ohn.probe.DurableFixture.migrate("27");
        db = JdbcClient.create(ds);
        var store = new JdbcExchangeStore(db, new Outbox(db), CLOCK);
        service = new ExchangeService(store, SyntheticGateways.synthetic(null), CLOCK, new TransactionTemplate(new DataSourceTransactionManager(ds)));
        service.writeCodeEntry(SENDER,"priority","routine","Routine",true,"fixture");
        service.writeCodeEntry(SENDER,"requested_service","care-review","Review",true,"fixture");
    }
    static Map<?,?> referral(Map<String,Object> body) { return (Map<?,?>)body.get("referral"); }
    UUID submitted() {
        var input = new ExchangeService.NewReferral(UUID.randomUUID(),SENDER.organization(),RECEIVER.organization(),"Synthetic continuity","routine",UUID.randomUUID(),"care-review");
        var id = UUID.fromString(referral(service.createReferral(SENDER,input,"fixture")).get("id").toString());
        service.submitReferral(SENDER,id,1,"fixture");
        return id;
    }
    Map<?,?> decide(UUID id, String action, int version) {
        var cmd = new ExchangeService.Acknowledgement(action,version, List.of("accepted","declined").contains(action)?RECEIVER.subject():null, "Synthetic decision", null);
        return referral(service.acknowledge(RECEIVER,id,cmd,"fixture"));
    }
    List<String> events(UUID id) {
        return db.sql("select event_type from platform_outbox where event_key = ? order by id").param(id.toString()).query(String.class).list();
    }
    @Test void receiverAcceptsThenCompletesButReceiptDoesNotEmitAnEvent() {
        var id=submitted();
        assertThat(decide(id,"received",2).get("state")).isEqualTo("received");
        assertThat(events(id)).hasSize(1).allMatch(e->e.contains("referral.sent"));
        assertThat(referral(service.getReferral(SENDER,id)).get("state")).isEqualTo("received");
        decide(id,"accepted",3);
        assertThat(decide(id,"completed",4).get("outcome")).isEqualTo("completed");
        assertThat(referral(service.getReferral(SENDER,id)).get("outcome")).isEqualTo("completed");
        assertThat(events(id)).hasSize(3).anyMatch(e->e.contains("referral.accepted")).anyMatch(e->e.contains("referral.completed"));
    }
    @Test void declinedReferralCannotBeCompletedOrSilentlyReopenedBySender() {
        var id=submitted();
        decide(id,"received",2);
        assertThat(decide(id,"declined",3).get("outcome")).isEqualTo("declined");
        assertThatThrownBy(()->decide(id,"completed",4)).isInstanceOf(ProblemException.class);
        assertThat(referral(service.getReferral(SENDER,id)).get("outcome")).isEqualTo("declined");
        assertThat(events(id)).hasSize(2).anyMatch(e->e.contains("referral.declined"));
    }
    @Test void unreadableThirdFacilityAndDuplicateReceiptLeaveDestinationStateIntact() {
        var id=submitted();
        assertThatThrownBy(()->service.getReferral(OTHER,id)).isInstanceOf(ProblemException.class);
        decide(id,"received",2);
        assertThatThrownBy(()->decide(id,"received",2)).isInstanceOf(ProblemException.class);
        assertThat(referral(service.getReferral(SENDER,id)).get("version")).isEqualTo(3);
        assertThat(events(id)).hasSize(1);
    }
}
