package org.medicuria.pharmacy;

import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Replay a delayed partial-fill confirmation against independent M08 and M13 databases. */
class AuditRealPartialRelease extends ReleaseAuthorityRealM08PgIntegrationTest {
    private UUID authorizePart(Order order, String quantity) {
        var request = new DispenseService.Reserve(order.ref(), PROD, quantity, UNIT, LOC, null);
        UUID fill = id(dispense.reserve(pharm, k(), request), "dispenseId");
        dispense.requestRelease(pharm, k(), fill);
        dispense.prepare(pharm, k(), fill, new DispenseService.Prepare(List.of("SYN_CHECK_A")));
        assertEquals("AUTHORIZED", body(dispense.consume(pharm, k(), fill)).get("outcome"));
        return fill;
    }

    private DispenseService.Handover handover(String quantity) {
        return new DispenseService.Handover("SYN-RECIPIENT", "SYN_ID_CHECK", quantity,
            true, null, Instant.now().toString());
    }

    private String ticket(UUID fill) {
        return local("SELECT ticket_id::text FROM medicuria_pharmacy.release_tickets WHERE dispense_id=?", fill);
    }

    private void assertPharmacyEvidence(UUID fill, int units) {
        assertEquals("1", local("SELECT count(*)::text FROM medicuria_pharmacy.stock_ledger "
            + "WHERE dispense_id=? AND entry_type='DISPENSE' AND on_hand_delta=? AND reserved_delta=?",
            fill, -units, -units));
        assertEquals("1", local("SELECT count(*)::text FROM medicuria_pharmacy.handovers "
            + "WHERE dispense_id=? AND quantity=? AND recipient_ref=? AND actor_id=? AND instructions_acknowledged",
            fill, units, "SYN-RECIPIENT", pharm.id()));
    }

    @Test void aLostFirstConfirmationDoesNotMoveOrReassignEitherFill() throws Exception {
        stocked();
        Order order = feedOrder(UNIT_SYSTEM);
        Order control = feedOrder(UNIT_SYSTEM);
        assertNotEquals(order.patient(), control.patient());
        UUID first = authorizePart(order, "1");
        String firstTicket = ticket(first);
        var original = handover("1");
        UUID firstKey = k();
        DROP_RESPONSE.set("/handover-confirmation");
        assertEquals(false, body(dispense.handover(pharm, firstKey, first, original)).get("m08Confirmed"));
        assertEquals(1L, clinicalCount("SELECT count(*) FROM medication_release_handovers WHERE ticket_id=?::uuid AND quantity_value=1", firstTicket));

        UUID secondFill = authorizePart(order, "2");
        String secondTicket = ticket(secondFill);
        assertNotEquals(firstTicket, secondTicket);
        assertEquals(true, body(dispense.handover(pharm, k(), secondFill, handover("2"))).get("m08Confirmed"));
        assertEquals(true, body(dispense.handover(pharm, firstKey, first, original)).get("m08Confirmed"));
        assertEquals(true, body(dispense.handover(pharm, firstKey, first, original)).get("m08Confirmed"));

        assertEquals(1L, clinicalCount("SELECT count(*) FROM medication_release_handovers WHERE ticket_id=?::uuid AND quantity_value=1 AND handed_over_by=?", firstTicket, pharm.id()));
        assertEquals(1L, clinicalCount("SELECT count(*) FROM medication_release_handovers WHERE ticket_id=?::uuid AND quantity_value=2 AND handed_over_by=?", secondTicket, pharm.id()));
        assertEquals("2", local("SELECT count(*)::text FROM medicuria_pharmacy.stock_ledger WHERE dispense_id IN (?,?) AND entry_type='DISPENSE'", first, secondFill));
        assertPharmacyEvidence(first, 1);
        assertPharmacyEvidence(secondFill, 2);
        assertEquals(2, dispense.dispensesOf(second, order.ref()).size());
        assertTrue(dispense.dispensesOf(second, control.ref()).isEmpty());
        assertEquals("order_quantity_exceeded", refused(() -> dispense.reserve(pharm, k(),
            new DispenseService.Reserve(order.ref(), PROD, "1", UNIT, LOC, null))));
    }
}
