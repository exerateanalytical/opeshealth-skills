package org.medicuria.medication;

import java.sql.Connection;
import java.sql.Timestamp;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.medicuria.allergy.AllergyModel;
import org.medicuria.safety.SafetyPgFixture;
import org.medicuria.safety.SafetyRefused;
import org.medicuria.security.TrustedAccessContext;

/** Synthetic M01 identities and paired M07/M08 worklists at the pinned MEDICURIA revision. */
public class AuditSimilarNameAllergy {
    static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
    static UUID id() { return UUID.randomUUID(); }
    static AllergyModel.Entry entry(String type, String verification) {
        return new AllergyModel.Entry(type, "medication", "unable-to-assess", verification, "active",
            SafetyPgFixture.SUBSTANCES, "SYN-ART", null, "Synthetic article", null,
            List.of(new AllergyModel.Reaction(SafetyPgFixture.MANIFESTATIONS, "SYN-REACTION",
                "Synthetic reported reaction", null)), null, "PATIENT", "SYN-REPORT", null);
    }
    static Map<?,?> onlyEntry(Map<String,Object> summary) {
        require(summary.get("entries") instanceof List<?> items && items.size()==1, "Expected exactly one chart entry");
        return (Map<?,?>)((List<?>)summary.get("entries")).getFirst();
    }
    static Set<Object> ids(List<Map<String,Object>> rows) {
        Set<Object> result=new HashSet<>();
        for (var row:rows) result.add(row.get("orderId"));
        return result;
    }
    public static void main(String[] args) throws Exception {
        require(SafetyPgFixture.enabled(), "Use a disposable PostgreSQL test database");
        MedicationPgSupport f=new MedicationPgSupport();
        f.configured();
        UUID first=f.fx.patient(), second=f.fx.patient();
        try (Connection c=SafetyPgFixture.admin()) {
            String sql="INSERT INTO patient_registration_demographics(tenant_id,patient_id,facility_id,legal_name,birth_information_status,recorded_at) VALUES(?,?,?,?,'UNKNOWN',?)";
            SafetyPgFixture.exec(c,sql,f.fx.tenant,first,f.fx.fac,"Aster Syntheticpair",Timestamp.from(f.fx.now));
            SafetyPgFixture.exec(c,sql,f.fx.tenant,second,f.fx.fac,"Beryl Syntheticpair",Timestamp.from(f.fx.now));
        }
        require(SafetyPgFixture.count("SELECT count(DISTINCT patient_id) FROM patient_registration_demographics WHERE tenant_id=? AND facility_id=? AND split_part(legal_name,' ',2)='Syntheticpair'",f.fx.tenant,f.fx.fac)==2,"Paired surnames");
        var base=f.prescriber();
        var caps=new HashSet<>(base.capabilities());caps.remove("medication:facility");
        var actor=new TrustedAccessContext(base.tenantId(),base.facilityId(),base.actorId(),caps,Set.of(first,second));
        var firstOnly=SafetyPgFixture.seeing(actor,first);
        var secondOnly=SafetyPgFixture.seeing(actor,second);
        var medicine=f.svc(actor);
        var allergies=f.allergies(f.fx.scoped(actor));
        f.assessAllergy(actor,first);
        allergies.record(actor,id(),second,entry("intolerance","confirmed"),f.fx.now);
        var firstOrder=f.authorized(actor,first);
        var secondOrder=f.authorized(actor,second);
        var draft=medicine.draft(actor,id(),MedicationPgSupport.input(first,id()),f.fx.now);
        UUID draftId=MedicationPgSupport.id(draft,"orderId");
        var previous=medicine.requestAssessment(actor,id(),draftId,1,f.fx.now);
        long basis=((Number)previous.get("safetyRevision")).longValue();
        var beforeSecond=f.allergies(f.fx.scoped(secondOnly)).summary(secondOnly,second,f.fx.now);
        var secondBefore=medicine.detail(actor,secondOrder.order());
        require(ids(medicine.reassessmentQueue(actor)).isEmpty(),"Both patients' orders began current");
        var change=allergies.record(actor,id(),first,entry("allergy","unconfirmed"),f.fx.now);
        var firstEntry=onlyEntry(f.allergies(f.fx.scoped(firstOnly)).summary(firstOnly,first,f.fx.now));
        var afterSecond=f.allergies(f.fx.scoped(secondOnly)).summary(secondOnly,second,f.fx.now);
        var secondEntry=onlyEntry(afterSecond);
        require(firstEntry.get("type").equals("allergy") && firstEntry.get("verificationStatus").equals("unconfirmed"),"Target lost suspicion or type");
        require(beforeSecond.equals(afterSecond) && secondEntry.get("type").equals("intolerance") && secondEntry.get("verificationStatus").equals("confirmed"),"Wrong-chart allergy change");
        require(secondBefore.equals(medicine.detail(actor,secondOrder.order())),"Wrong chart's authorized order changed");
        require(ids(medicine.reassessmentQueue(actor)).equals(Set.of(firstOrder.order().toString())),"Reassessment must target the changed patient only");
        require(ids(f.svc(firstOnly).reassessmentQueue(firstOnly)).equals(Set.of(firstOrder.order().toString())) && f.svc(secondOnly).reassessmentQueue(secondOnly).isEmpty(),"Patient-scoped queues");
        var changedInputs=(List<?>)medicine.reassessmentQueue(actor).getFirst().get("changedInputs");
        require(changedInputs.stream().anyMatch(input -> input instanceof Map<?,?> row
            && "M07".equals(row.get("writerModule")) && String.valueOf(row.get("inputIds")).contains("m07.allergy_status")),
            "The reassessment must name the allergy input");
        var firstDetail=medicine.detail(actor,firstOrder.order());
        require(Boolean.TRUE.equals(firstDetail.get("reviewRequired")) && ((Number)firstDetail.get("currentRevision")).longValue()==change.safetyRevision(),"Changed revision absent from active order");
        try {
            medicine.authorize(actor,id(),draftId,1,basis,null,f.fx.now);
            throw new AssertionError("Stale prescribing assessment authorized");
        } catch (SafetyRefused e) { require(e.code().equals("stale_revision"),e.code()); }
        require(SafetyPgFixture.count("SELECT count(*) FROM medication_safety_assessments WHERE order_id=? AND kind='AUTHORIZE'",draftId)==0,"Stale authorization committed");
        var fresh=medicine.requestAssessment(actor,id(),draftId,1,f.fx.now);
        require(((Number)fresh.get("safetyRevision")).longValue()==change.safetyRevision(),"Fresh review did not see changed input");
        var decision=medicine.reassess(actor,id(),firstOrder.order(),f.fx.now);
        require("PASS".equals(decision.get("outcome")) && medicine.reassessmentQueue(actor).isEmpty(),"Fresh authorized review did not clear the queued work");
        System.out.println("same_surname_patients=2 suspected=unconfirmed control=confirmed_intolerance unchanged_control_profile=true affected_work_items=1 control_work_items=0");
        System.out.println("prescribing_stale=stale_revision stale_authorizations=0 refreshed_assessment_matches=true");
    }
}
