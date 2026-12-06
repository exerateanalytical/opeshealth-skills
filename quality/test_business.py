"""Synthetic regressions for physical business effects and independent pharmacy feeds."""
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import copy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from . import business, reference
from .testing import CATALOG, Record, validators


class BusinessEffectsTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = str(Path(tmp.name)/"stock.db")
        self.db = reference.connect(self.path)
        self.addCleanup(self.db.close)
        self.form = Record(self.db, "pharmacy-management")
        self.order = dict(tenant="tenant-a", facility="facility-a", prescription_id="RX1",
                          line_id="L1", order_version="v1", product="SYNTHETIC-A", unit="EACH")
        self.lot = dict(tenant="tenant-a", facility="facility-a", lot_id="LOT1",
                        product="SYNTHETIC-A", unit="EACH")
        business.authorize_line(self.db, **self.order, authorized="10")
        business.register_lot(self.db, **self.lot, opening="12")

    def command(self, record, version, action, *, connection=None, actor=None, **payload):
        scope_keys = ("tenant","facility","order_version","unit","line_id","prescription_id","product")
        override = {k:payload.pop(k) for k in scope_keys if k in payload}
        order = {**self.order, **override}
        form = copy(self.form)
        form.db = connection or self.db
        grant, cmd = form.build(action, actor=actor, record=record, tenant=order["tenant"], facility=order["facility"])
        cmd["expected_version"] = version
        cmd["command_id"] = f"{record}-{version}-{action}"
        defaults = dict(prescription_id=order["prescription_id"], line_id=order["line_id"],
                        order_version=order["order_version"], quantity_unit=order["unit"],
                        medication_code=order["product"], lot_id=self.lot["lot_id"])
        cmd["payload"].update({k:v for k,v in defaults.items() if k in cmd["payload"]})
        cmd["payload"].update(payload)
        return reference.execute(connection or self.db,CATALOG,grant,**cmd)

    def supply(self, record="first", action="dispense_partial", ver=1, **kwargs):
        fields = dict(available="12", outstanding="10", fill="3", issue_id="issue_1")
        return self.command(record,ver,action,**{**fields,**kwargs})

    def assert_rejected(self, code, callback, *args, **kwargs):
        with self.assertRaises(reference.Rejected) as ctx:
            callback(*args, **kwargs)
        self.assertEqual(ctx.exception.code,code)

    def pending(self):
        return reference.pending(self.db,"hospital-inventory",tenant=self.order["tenant"],facility=self.order["facility"])

    def test_one_supply_id_across_actions_actors_and_records_and_exact_replay(self):
        self.command("first",0,"review_order")
        self.command("second",0,"review_order")
        first = self.supply()
        self.assertEqual(self.supply(), first)
        self.assert_rejected(409,self.supply,"second","dispense_balance",actor="another-pharmacist",
                             available="9",outstanding="7",fill="7")
        self.assertEqual(self.pending(),[first])
        self.supply("second","dispense_balance",available="9",outstanding="7",fill="7",issue_id="issue_2")
        self.assertEqual(len(self.pending()),2)

    def test_forged_or_stale_balance_fails_with_fresh_command_and_same_issue_can_retry(self):
        self.command("first",0,"review_order")
        self.supply()
        self.command("first",2,"review_order")
        self.assert_rejected(409,self.supply,"first",ver=3,outstanding="10",available="9",issue_id="issue_2")
        self.assert_rejected(409,self.supply,"first",ver=3,outstanding="7",available="50",issue_id="issue_2")
        self.supply("first","dispense_balance",ver=3,outstanding="7",available="9",fill="7",issue_id="issue_2")
        self.assertEqual(len(self.pending()),2)

    def test_pickup_acknowledges_only_final_physical_supply_for_its_record(self):
        self.command("first",0,"review_order")
        self.supply()
        self.command("first",2,"review_order")
        self.supply("first","dispense_balance",ver=3,outstanding="7",available="9",fill="7",issue_id="final_1")

        other = {**self.order, "prescription_id": "RX2"}
        business.authorize_line(self.db, **other, authorized="1")
        self.command("second",0,"review_order",prescription_id="RX2")
        self.supply("second","dispense_balance",prescription_id="RX2",outstanding="1",available="2",fill="1",issue_id="other_final")

        before = len(self.pending())
        for wrong in ("issue_1","other_final","unknown_issue"):
            self.assert_rejected(422,self.command,"first",4,"record_pickup",issue_id=wrong,receipt_id="ack1")
        self.assertEqual(len(self.pending()),before)
        first = self.command("first",4,"record_pickup",issue_id="final_1",receipt_id="ack1")
        self.assertEqual(first,self.command("first",4,"record_pickup",issue_id="final_1",receipt_id="ack1"))

    def partial_receipt(self, record, version, **changes):
        details = dict(issue_id="issue_1", receipt_id="pickup_1", collector_evidence_id="verified-collector",
                       occurred_at="2026-05-05T08:00:00Z", fill="3", quantity_unit="EACH")
        return self.command(record, version, "record_partial_pickup", **{**details, **changes})

    def test_partial_receipt_reconciles_exact_issue_without_consuming_again(self):
        self.command("first", 0, "review_order")
        self.supply()
        self.command("other", 0, "review_order")
        self.supply("other", available="9", outstanding="7", issue_id="different_partial")
        before = (self.pending(), self.db.execute("SELECT available FROM pharmacy_lots WHERE lot_id='LOT1'").fetchone())
        for wrong in (dict(issue_id="different_partial"), dict(issue_id="unknown"), dict(fill="2"), dict(quantity_unit="PACK")):
            self.assert_rejected(422, self.partial_receipt, "first", 2, **wrong)
        event = self.partial_receipt("first", 2, fill="3.00")
        self.assertEqual(event["from_state"], "partial")
        self.assertEqual(event["to_state"], "partial")
        self.assertEqual(event, self.partial_receipt("first", 2, fill="3.00"))
        self.assert_rejected(409, self.partial_receipt, "first", 3, receipt_id="another_receipt")
        self.assert_rejected(409, self.partial_receipt, "other", 2, issue_id="different_partial")
        self.assertEqual(before, (self.pending(), self.db.execute("SELECT available FROM pharmacy_lots WHERE lot_id='LOT1'").fetchone()))
        self.command("first", 3, "review_order")
        self.supply("first", "dispense_balance", ver=4, available="6", outstanding="4", fill="4", issue_id="final")
        self.assert_rejected(422, self.partial_receipt, "first", 5, issue_id="final", receipt_id="partial_for_final", fill="4")
        self.assert_rejected(409, self.command, "first", 5, "record_pickup", issue_id="final", receipt_id="pickup_1")
        self.command("first", 5, "record_pickup", issue_id="final", receipt_id="final_receipt")

    def test_pending_partial_receipt_survives_hold_cancel_final_and_competing_review(self):
        self.command("first", 0, "review_order")
        self.supply()
        self.command("first", 2, "hold_order")
        barrier = Barrier(2)
        def race(action):
            with closing(reference.connect(self.path)) as db:
                barrier.wait()
                try:
                    return action(db)
                except reference.Rejected as exc:
                    return exc.code
        def review(db):
            return self.command("first", 3, "review_order", connection=db)
        def collect(db):
            return self.partial_receipt("first", 3, connection=db)
        with ThreadPoolExecutor(max_workers=2) as executor:
            a, b = executor.map(race, (review, collect))
        self.assertEqual(sum(isinstance(value, dict) for value in (a,b)), 1)
        if a == 409:
            self.assertEqual(b["to_state"], "held")
            self.command("first", 4, "review_order")
        else:
            self.assertEqual(b, 409)
            self.assertEqual(self.partial_receipt("first", 4)["to_state"], "reviewed")
        self.supply("first", ver=5, available="9", outstanding="7", fill="2", issue_id="later_partial")
        self.command("first", 6, "cancel_remainder")
        ack = self.partial_receipt("first", 7, fill="2", issue_id="later_partial", receipt_id="later_receipt")
        self.assertEqual(ack["to_state"], "cancelled")
        self.assert_rejected(409, self.command, "first", 8, "review_order")

    def test_legacy_issues_do_not_acquire_a_receipt_until_observed(self):
        self.command("first", 0, "review_order")
        old = self.supply()
        historical = {**old, "schema_version":"2.0.0"}
        self.db.execute("UPDATE events SET event=? WHERE version=2", (json.dumps(historical),))
        self.assertEqual(historical, self.supply())
        validators("pharmacy-management")[1].validate(historical)
        self.assertEqual(self.db.execute("SELECT count(*) FROM events WHERE action='record_partial_pickup'").fetchone()[0], 0)
        self.command("first", 2, "review_order")
        self.supply("first", "dispense_balance", ver=3, outstanding="7", available="9", fill="7", issue_id="final")
        self.command("first", 4, "record_pickup", issue_id="final", receipt_id="previous_final_receipt")
        self.assert_rejected(409, self.partial_receipt, "first", 5, receipt_id="previous_final_receipt")
        late = self.partial_receipt("first", 5)
        self.assertEqual(late["to_state"], "completed")
        self.assertEqual(late["schema_version"], "2.1.0")
        schema = validators("pharmacy-management")[1]
        schema.validate(late)
        self.assertFalse(schema.is_valid({**late, "to_state": "reviewed"}))
        self.assertFalse(schema.is_valid({**late, "schema_version": "2.0.0"}))

    def test_trusted_version_replacement_carries_previous_fills_and_old_feed_is_harmless(self):
        self.command("first",0,"review_order")
        self.supply()
        upgraded = {**self.order,"order_version":"v2"}
        with self.assertRaises(business.BusinessError):
            business.authorize_line(self.db, **upgraded, authorized="5")
        with self.assertRaises(business.BusinessError):
            business.authorize_line(self.db, **upgraded, authorized="2", replaces="v1")
        business.authorize_line(self.db, **upgraded, authorized="5", replaces="v1")
        business.authorize_line(self.db, **self.order, authorized="10")
        self.assert_rejected(409,self.command,"old",0,"review_order")
        self.command("new",0,"review_order",order_version="v2")
        self.assert_rejected(409,self.supply,"new","dispense_balance",order_version="v2",
                             outstanding="5",available="9",fill="5",issue_id="issue_2")
        self.supply("new","dispense_balance",order_version="v2",
                    outstanding="2",available="9",fill="2",issue_id="issue_2")

    def test_replaying_feed_does_not_refill_stock_and_cancel_invalidates_cross_record_authority(self):
        self.command("first",0,"review_order")
        self.supply()
        business.register_lot(self.db,**self.lot,opening="12")
        self.assertEqual(self.db.execute("SELECT available FROM pharmacy_lots WHERE lot_id='LOT1'").fetchone()[0],"9")
        self.command("first",2,"cancel_remainder")
        self.assert_rejected(409,self.command,"other",0,"review_order")
        business.authorize_line(self.db,**self.order,authorized="10")
        self.assert_rejected(409,self.command,"other",0,"review_order")

    def test_unknown_scope_unit_and_identity_never_borrow_authority(self):
        self.assert_rejected(409,self.command,"wrong",0,"review_order",facility="facility-other")
        self.assert_rejected(409,self.command,"wrong",0,"review_order",line_id="missing")
        self.assert_rejected(422,self.command,"wrong",0,"review_order",unit="PACK")
        self.assert_rejected(422,self.command,"wrong",0,"review_order",product="another-drug")
        second={**self.order,"line_id":"L2","unit":"PACK"}
        business.authorize_line(self.db,**second,authorized="4")
        business.register_lot(self.db,**{**self.lot,"unit":"PACK"},opening="4")
        self.command("first",0,"review_order")
        self.command("second",0,"review_order",line_id="L2",unit="PACK")
        self.supply()
        self.supply("second","dispense_balance",available="4",outstanding="4",fill="4",line_id="L2",unit="PACK",issue_id="pack_1")

    def test_independent_orders_and_facilities(self):
        for rx,facility in [("RX2","facility-a"),("RX1","facility-b")]:
            business.authorize_line(self.db, **{**self.order,"prescription_id":rx,"facility":facility},authorized="5")
        business.register_lot(self.db,**{**self.lot,"facility":"facility-b"},opening="5")
        self.command("first",0,"review_order")
        self.supply()
        for rx,facility,stock,issue in [("RX2","facility-a","9","issue_2"),("RX1","facility-b","5","issue_1")]:
            self.command("other",0,"review_order",prescription_id=rx, facility=facility)
            self.supply("other","dispense_balance",prescription_id=rx,facility=facility,available=stock,
                        outstanding="5",fill="5",issue_id=issue)

    def test_outbox_failure_rolls_back_supply_stock_and_business_identity(self):
        self.command("first",0,"review_order")
        self.db.execute("""CREATE TEMP TRIGGER fail_inventory_notification BEFORE INSERT ON outbox
            WHEN NEW.destination='hospital-inventory' BEGIN SELECT RAISE(ABORT,'injected failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.supply()
        self.assertEqual(len(self.pending()),0)
        self.db.execute("DROP TRIGGER fail_inventory_notification")
        self.supply()
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM business_effects WHERE effect_id='issue_1'").fetchone()[0],1)

    def test_concurrent_last_supply_per_prescribed_line(self):
        for record in ("r1","r2"): self.command(record,0,"review_order")
        barrier=Barrier(2)
        def worker(record):
            with closing(reference.connect(self.path)) as db:
                # Each worker must use its own SQLite connection, including the form helper.
                worker_form=Record(db,"pharmacy-management")
                grant,cmd=worker_form.build("dispense_balance",record=record)
                cmd["expected_version"]=1
                cmd["payload"].update(dict(prescription_id="RX1",line_id="L1",order_version="v1",
                    medication_code="SYNTHETIC-A",lot_id="LOT1",quantity_unit="EACH",
                    available="12", outstanding="10", fill="10", issue_id=record))
                barrier.wait(timeout=5)
                try:
                    reference.execute(db,CATALOG,grant,**cmd)
                    return 200
                except reference.Rejected as e:
                    return e.code
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(worker,["r1","r2"])),[200,409])
        self.assertEqual(len(self.pending()),1)

    def test_held_lot_and_unseeded_balance(self):
        self.command("first",0,"review_order")
        self.assert_rejected(422,self.supply,lot_id="unknown")
        business.set_lot_releasable(self.db,**self.lot,releasable=False)
        self.assert_rejected(422,self.supply)
        business.set_lot_releasable(self.db,**self.lot,releasable=True)
        self.supply()

    def test_opening_supplied_and_precision(self):
        order={**self.order,"prescription_id":"RX3"}
        business.authorize_line(self.db,**order,authorized="0.300000000000000000000000000010",opening_supplied="0.2")
        self.command("small",0,"review_order",prescription_id="RX3")
        self.supply("small","dispense_balance",prescription_id="RX3",outstanding="0.100000000000000000000000000010",
                    fill="0.100000000000000000000000000010",available="12",issue_id="precise")
        with self.assertRaises(business.BusinessError):
            business.register_lot(self.db,**self.lot,opening="19")

    def test_dose_outcome_and_blood_issue_cannot_repeat_across_records(self):
        cases = [
            ("medication-administration", ["verify"], "administer", "start_infusion", "occurrence_id"),
            ("blood-bank-management", ["verify_request"], "issue_emergency", "issue_emergency", "issue_id"),
        ]
        for module, steps, first, duplicate, identity in cases:
            with self.subTest(module=module):
                for record_id, action in (("record-a",first), ("record-b",duplicate)):
                    record = Record(self.db,module)
                    for prerequisite in steps:
                        grant, cmd = record.build(prerequisite, record=record_id)
                        record.call(grant,cmd)
                        record.version += 1
                    grant, cmd = record.build(action,record=record_id)
                    if identity == "issue_id":
                        cmd["payload"][identity] = "shared-clinical-issue"
                    if record_id == "record-a":
                        record.call(grant,cmd)
                    else:
                        with self.assertRaises(reference.Rejected) as denied:
                            record.call(grant,cmd)
                        self.assertEqual(denied.exception.code,409)

    def test_receipts_and_stock_movements_are_unique_across_aggregates(self):
        cases=[("hospital-billing",["price_charge","allocate_payer","issue_invoice"],"receive_partial","receipt_id"),
               ("hospital-inventory",[],"receive_lot","movement_id")]
        for n,prelude,action,field in cases:
            with self.subTest(module=n):
                for record in ["one","two"]:
                    test=Record(self.db,n)
                    for step in prelude:
                        grant, cmd=test.build(step,record=record)
                        test.call(grant,cmd)
                        test.version+=1
                    grant,cmd=test.build(action,record=record)
                    cmd["payload"][field]="external-id"
                    if record=="one":
                        committed=test.call(grant,cmd)
                        self.assertEqual(test.call(grant,cmd),committed)
                    else:
                        with self.assertRaises(reference.Rejected) as rejected:
                            test.call(replace(grant,actor="second-actor"),cmd)
                        self.assertEqual(rejected.exception.code,409)


if __name__ == "__main__":
    unittest.main()
