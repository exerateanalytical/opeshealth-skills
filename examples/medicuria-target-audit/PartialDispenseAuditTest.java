package org.medicuria.pharmacy;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;

/** Synthetic M13 service-level probe. Uses the pinned application's test-only M08 adapter. */
class PartialDispenseAuditTest extends PharmacyPgIntegrationTest {
    @Test
    void aLostReplyPreservesThePartialSupplyAndAnUncollectedControl() {
        configure();
        UUID lot = batch(PROD, "AUDIT-PARTIAL", days(30), "20");
        UUID prescription = order("10");
        UUID controlPrescription = order("2");
        UUID firstIssue = prepared(prescription, "4");
        assertEquals("AUTHORIZED", body(dispense.consume(pharm, k(), firstIssue)).get("outcome"));

        UUID handoverKey = k();
        var fourUnits = hand("4", null);
        int priorConfirmations = m08.confirmed.get();
        m08.failConfirm = true;
        // Discard the first caller response after the local handover commits.
        dispense.handover(pharm, handoverKey, firstIssue, fourUnits);
        same("16", bal(lot, "on_hand"));
        m08.failConfirm = false;
        var retry = dispense.handover(pharm, handoverKey, firstIssue, fourUnits);
        assertEquals(true, body(retry).get("m08Confirmed"));
        assertEquals(priorConfirmations + 1, m08.confirmed.get());

        List<?> receipts = (List<?>) dispense.detail(second, firstIssue).get("handover");
        assertEquals(1, receipts.size());
        Map<?, ?> receipt = (Map<?, ?>) receipts.getFirst();
        same("4", receipt.get("quantity").toString());
        assertEquals(pharm.id().toString(), receipt.get("actorId").toString());
        assertEquals(1L, count("SELECT count(*) FROM medicuria_pharmacy.stock_ledger WHERE dispense_id=? AND entry_type='DISPENSE'", firstIssue));
        assertEquals("order_quantity_exceeded", refused(() -> reserved(prescription, "7")));
        assertTrue(dispense.dispensesOf(second, controlPrescription).isEmpty());

        UUID uncollected = prepared(controlPrescription, "2");
        assertEquals("RESERVATION_RELEASED", body(dispense.releaseReservation(pharm, k(), uncollected)).get("status"));
        assertTrue(((List<?>) dispense.detail(second, uncollected).get("handover")).isEmpty());
        same("16", bal(lot, "on_hand"));
        same("0", bal(lot, "reserved"));

        UUID balance = prepared(prescription, "6");
        dispense.consume(pharm, k(), balance);
        assertEquals(true, body(dispense.handover(pharm, k(), balance, hand("6", null))).get("m08Confirmed"));
        assertEquals(2, dispense.dispensesOf(second, prescription).size());
        same("10", bal(lot, "on_hand"));
        same("0", bal(lot, "reserved"));
        assertEquals("order_quantity_exceeded", refused(() -> reserved(prescription, "1")));
    }
}
