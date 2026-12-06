package org.medicuria.laboratory;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.medicuria.facility.BedOccupancyJdbc;
import org.medicuria.security.TrustedAccessContext;
import org.medicuria.nursing.NursingContext;
import org.medicuria.nursing.NursingTaskJdbc;
import org.medicuria.nursing.ShiftAuthority;

/** Synthetic cross-module probe against the pinned MEDICURIA compiled application and its LabFixture. */
public class AuditTransferredOrder {
    private static UUID id() { return UUID.randomUUID(); }
    private static void require(boolean condition, String reason) {
        if (!condition) throw new AssertionError(reason);
    }

    public static void main(String[] args) throws Exception {
        if (!"1".equals(System.getenv("MEDICURIA_CC_PG_TEST"))) throw new IllegalStateException("Disposable synthetic database required");
        LabFixture fixture = new LabFixture();
        fixture.seed();
        UUID maker = id(), checker = id(), verifier = id();
        fixture.configure(maker, checker, "TEST", LabFixture.test("SYN-TRACE", "SYN-SPECIMEN"));
        fixture.qualifyVerifier(fixture.fac, verifier);
        UUID patient = fixture.patient(), encounter = id();
        Instant now = Instant.now(), orderedAt = now.minusSeconds(86400);
        var wardActor = new TrustedAccessContext(fixture.tenant, fixture.fac, id(),
            Set.of("bed:manage","bed:read","bed:assign"), Set.of(patient));
        var beds = new BedOccupancyJdbc(fixture.scoped(wardActor));
        var wardA = beds.createWard(wardActor, "TRCA", "Synthetic sending ward", orderedAt);
        var wardB = beds.createWard(wardActor, "TRCB", "Synthetic receiving ward", orderedAt);
        var firstBed = beds.addBed(wardActor, wardA, "A1", orderedAt);
        var secondBed = beds.addBed(wardActor, wardB, "B1", orderedAt);
        beds.assign(wardActor, id(), firstBed, encounter, patient, orderedAt);

        var author = fixture.ctx(id());
        var orders = new LabOrderService(fixture.kernel(author));
        var request = new LabOrderService.NewOrder(patient, encounter, "ROUTINE", List.of("SYN-TRACE"), null, null);
        UUID completed = orders.createOrder(author, id(), request, orderedAt).id();
        UUID outstanding = orders.createOrder(author, id(), request, orderedAt).id();

        var tech = fixture.ctx(id());
        var bench = new LabOrderService(fixture.kernel(tech));
        bench.accept(tech, id(), completed, now);
        String[] specimen = LabFixture.specimenOf(completed);
        UUID sample = UUID.fromString(specimen[0]);
        bench.collect(tech, id(), sample, new LabOrderService.Collection(List.of("NAME","BIRTH_DATE"), specimen[1], "SYN-CONTAINER", now), now);
        bench.receive(tech, id(), sample, specimen[1], true, now);
        var verify = fixture.ctx(verifier);
        var sampleResult = new LabResultService(fixture.kernel(tech)).enter(tech, id(), sample,
            LabFixture.quantity("SYN-TRACE", "SYN-A1", "4", "SYN-U"), now).id();
        new LabResultService(fixture.kernel(verify)).verify(verify, id(), sampleResult, "VERIFIED", null, now);
        new LabReportService(fixture.kernel(verify)).release(verify, id(), completed, null, now);

        require(beds.transfer(wardActor, id(), encounter, secondBed, "BED_CHANGE", now).bedId().equals(secondBed),
            "Expected the ward transfer to commit");
        var receivingReader = new TrustedAccessContext(fixture.tenant, fixture.fac, id(), Set.of("lab:read"), Set.of(patient));
        var receivingLab = new LabOrderService(fixture.kernel(receivingReader));
        var reports = new LabReportService(fixture.kernel(receivingReader));
        var critical = new LabCriticalService(fixture.kernel(receivingReader));
        boolean listed = receivingLab.listOrders(receivingReader,"REQUESTED",patient).stream()
            .anyMatch(row -> outstanding.toString().equals(row.get("orderId")));
        boolean onBench = receivingLab.worklist(receivingReader).stream()
            .anyMatch(row -> outstanding.toString().equals(row.get("orderId")));
        List<Map<String,Object>> alerts = critical.list(receivingReader, true);
        require(listed, "Missing from scoped order register");
        require(reports.forOrder(receivingReader,completed).size()==1, "Control report missing");
        require(reports.forOrder(receivingReader,outstanding).isEmpty(), "Expected zero outstanding-order reports");
        System.out.println("ward_transfer=confirmed ordered_items=2 control_reports=1 outstanding_reports=0");
        System.out.println("outstanding_in_order_register="+listed+" outstanding_on_received_bench="+onBench+" open_critical_alerts="+alerts.size());
        var nurse=new TrustedAccessContext(fixture.tenant,fixture.fac,id(),Set.of("nursing_task:read","bed:read"),Set.of(patient));
        var receivingBeds=new BedOccupancyJdbc(fixture.scoped(nurse));
        ShiftAuthority unusedShift=(actor,time)->{throw new AssertionError("Worklist read unexpectedly requested a shift");};
        var tasks=new NursingTaskJdbc(fixture.scoped(nurse),new NursingContext.Placement(receivingBeds),unusedShift,receivingBeds,"SYNTHETIC-M10-AUTHORIZATION-0001");
        var work=tasks.worklist(nurse,"open",wardB,encounter,null,null,50);
        if(!(work.get("tasks") instanceof List<?> items))throw new AssertionError("Unknown nursing worklist shape: "+work.keySet());
        System.out.println("receiving_ward_open_tasks_for_this_encounter="+items.size());
        System.out.println("accepted_responsibility_for_missing_result=unverified");
    }
}
