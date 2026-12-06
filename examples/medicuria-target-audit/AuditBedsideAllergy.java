package org.medicuria.doseadministration;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.medicuria.allergy.AllergyJdbc;
import org.medicuria.allergy.AllergyModel;
import org.medicuria.safety.ModuleGate;
import org.medicuria.safety.SafetyGovernedConfig;
import org.medicuria.safety.SafetyPgFixture;
import org.medicuria.safety.SafetyRefused;
import org.medicuria.security.TrustedAccessContext;

/** Real M07 list change and M09 check/administration. The M08 due-order port and rule evaluator are synthetic. */
public class AuditBedsideAllergy {
    static UUID id() {return UUID.randomUUID();}
    static void require(boolean condition,String message) {if (!condition) throw new AssertionError(message);}
    static void refuse(Runnable run) {
        try { run.run(); throw new AssertionError("Stale bedside check allowed"); }
        catch (SafetyRefused e) {require(e.code().equals("stale_revision"),e.code());}
    }
    public static void main(String[] args) throws Exception {
        require(SafetyPgFixture.enabled(),"Use a disposable PostgreSQL test database");
        var fixture=new DoseAdministrationPgFixture();
        fixture.setup(false);
        var fx=fixture.fx;
        fx.activate(SafetyGovernedConfig.M07_TERMINOLOGY,SafetyPgFixture.terminologyPayload(true));
        fx.activate(SafetyGovernedConfig.M07_FEED_POLICY,SafetyPgFixture.feedPolicyPayload());
        fx.activate(SafetyGovernedConfig.M07_FEED_CODE_MAP,SafetyPgFixture.feedMapPayload());
        UUID first=fx.patient(),second=fx.patient();
        TrustedAccessContext writer=SafetyPgFixture.seeing(fx.who(SafetyPgFixture.M07_CAPS),first,second);
        var service=new AllergyJdbc(fx.scoped(writer),new ModuleGate("M07",Map.of("MEDICURIA_M07_ENABLED","true","MEDICURIA_M07_AUTHORIZATION_REF",SafetyPgFixture.AUTH)::get));
        for(UUID patient:List.of(first,second)) service.assess(writer,id(),patient,"NO_KNOWN_ALLERGIES",null,"PATIENT",null,fx.now);
        var seeded=fixture.nurse();
        var caps=new HashSet<>(seeded.capabilities());caps.remove("medication:facility");
        var nurse=new TrustedAccessContext(seeded.tenantId(),seeded.facilityId(),seeded.actorId(),caps,Set.of(first,second));
        var doses=fixture.svc(nurse);
        var target=fixture.dose(first,Set.of());
        var control=fixture.dose(second,Set.of());
        var checked=doses.check(nurse,id(),DoseAdministrationPgFixture.check(target),fx.now);
        var unchanged=doses.check(nurse,id(),DoseAdministrationPgFixture.check(control),fx.now);
        var entry=new AllergyModel.Entry("allergy","medication","unable-to-assess","unconfirmed","active",
            SafetyPgFixture.SUBSTANCES,"SYN-ART",null,"Synthetic article",null,List.of(),null,"PATIENT","SYN-REPORT",null);
        var recorded=service.record(writer,id(),first,entry,fx.now);
        require(recorded.safetyRevision()>checked.safetyRevision(),"Allergy did not advance safety revision");
        refuse(()->doses.administer(nurse,id(),DoseAdministrationPgFixture.give(target,checked.checkId(),checked.safetyRevision(),null,fx.now),fx.now));
        refuse(()->doses.administer(nurse,id(),DoseAdministrationPgFixture.give(target,checked.checkId(),recorded.safetyRevision(),null,fx.now),fx.now));
        require(SafetyPgFixture.count("SELECT count(*) FROM medication_dose_records WHERE patient_id=? AND dose_id=?",first,target.doseId())==0,"Stale bedside check committed");
        var negative=doses.administer(nurse,id(),DoseAdministrationPgFixture.give(control,unchanged.checkId(),unchanged.safetyRevision(),null,fx.now),fx.now);
        require(negative.outcome().equals("ADMINISTERED"),"Unchanged patient unexpectedly blocked");
        var fresh=doses.check(nurse,id(),DoseAdministrationPgFixture.check(target),fx.now);
        require(fresh.safetyRevision()==recorded.safetyRevision() && !fresh.checkId().equals(checked.checkId()),"Recheck missing or stale");
        System.out.println("bedside_stale_refusals=2 stale_dose_records=0 fresh_check_matches=true unaffected_control=ADMINISTERED");
    }
}
