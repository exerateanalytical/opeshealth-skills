"""Run the OPES synthetic state, wire-contract and SQLite transaction tests."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import json
import sqlite3
import unittest

try:
    from jsonschema import Draft202012Validator
except ImportError:
    raise SystemExit("The contract tests require jsonschema >= 4.18. Install the documented QA dependencies.")

from quality import reference
from quality.contracts import field_schema, value_valid
from quality.testing import (
    CATALOG, FORMATS, SCOPE, Record, fixture, paths, sample, shortest_path_to_action,
    transitions, validators, via_action,
)


def table_counts(db):
    return tuple(db.execute(query).fetchone()[0] for query in
                 ("SELECT COUNT(*) FROM events", "SELECT COUNT(*) FROM outbox"))


class WorkflowTests(unittest.TestCase):
    """A separate clean SQLite database for each generated test."""

    def open_record(self, name):
        db = reference.connect()
        self.addCleanup(db.close)
        return Record(db, name)

    def rejected(self, record, grant, command, code):
        before = table_counts(record.db)
        with self.assertRaises(reference.Rejected) as failed:
            record.call(grant, command)
        self.assertEqual(failed.exception.code, code)
        self.assertEqual(table_counts(record.db), before)

    def edge(self, name, action, source):
        rec = self.open_record(name)
        if name == "pharmacy-management" and action == "record_partial_pickup":
            rec.replay(["review_order", "dispense_partial", *paths(rec.module, "partial")[source]])
        else:
            rec.replay(paths(rec.module)[source])
        if name == "outpatient-encounter" and action == "sign_and_close":
            for accounted in list(rec.test_orders.values()):
                if not accounted:
                    rec.advance("assign_pending_results")
        version = rec.version
        event = rec.advance(action)
        self.assertEqual((event["from_state"], event["to_state"], event["record_version"]),
                         (source, transitions(rec.module)[action][2] or source, version + 1))
        command = rec.last_command
        cmd_validator, event_validator = validators(name)
        cmd_validator.validate({k: command[k] for k in ("action", "expected_version", "payload")})
        event_validator.validate(event)
        self.assertEqual((event["tenant_id"], event["facility_id"], event["record_id"]),
                         (command["tenant"], command["facility"], command["record"]))
        self.assertEqual((event["command_id"], event["correlation_id"]),
                         (command["command_id"], command["correlation_id"]))
        self.assertNotIn("payload", event)
        sent = sorted(r[0] for r in rec.db.execute(
            "SELECT destination FROM outbox WHERE event_id=?", (event["event_id"],)))
        expected = sorted(dest for dest, emits, _ in rec.module["handoffs"] if emits == action)
        self.assertEqual(sent, expected)
        before = table_counts(rec.db)
        self.assertEqual(rec.call(rec.last_grant, command), event)
        self.assertEqual(table_counts(rec.db), before)

    def scenario(self, name, example):
        title, steps, expected = example
        rec = self.open_record(name)
        rec.replay(steps)
        self.assertEqual(rec.state, expected, title)
        self.assertEqual(rec.version, len(steps))

    def authorization(self, name, action):
        rec = self.open_record(name)
        rec.replay(shortest_path_to_action(rec.module, action))
        grant, cmd = rec.build(action)
        for property_name in ("tenant", "facility", "record", "module", "role"):
            with self.subTest(property=property_name):
                self.rejected(rec, replace(grant, **{property_name: "outside-scope"}), cmd, 403)
        self.rejected(rec, replace(grant, purpose=" "), cmd, 403)
        self.rejected(rec, replace(grant, actor=""), cmd, 403)

    def validation(self, name, action):
        rec = self.open_record(name)
        rec.replay(shortest_path_to_action(rec.module, action))
        grant, cmd = rec.build(action)
        self.rejected(rec, grant, {**cmd, "expected_version": True}, 422)
        self.rejected(rec, grant, {**cmd, "payload": {**cmd["payload"], "unexpected": True}}, 422)
        for key in cmd["payload"]:
            with self.subTest(field=key):
                absent = dict(cmd["payload"])
                del absent[key]
                self.rejected(rec, grant, {**cmd, "payload": absent}, 422)
                self.rejected(rec, grant, {**cmd, "payload": {**cmd["payload"], key: None}}, 422)
        self.rejected(rec, grant, {**cmd, "command_id": "invalid key"}, 400)
        self.rejected(rec, grant, {**cmd, "expected_version": rec.version + 1}, 409)
        rec.call(grant, cmd)
        # Revoked scope must be checked even when a cached idempotent answer exists.
        self.rejected(rec, replace(grant, role="revoked"), cmd, 403)
        self.rejected(rec, grant, {**cmd, "expected_version": rec.version + 1}, 409)

    def guard(self, name, action, index):
        rec = self.open_record(name)
        rec.replay(shortest_path_to_action(rec.module, action))
        grant, cmd = rec.build(action)
        cmd["payload"] = fixture(name, action, grant.actor, fail_guard=index)
        self.rejected(rec, grant, cmd, 422)

    def actor_binding(self, name, action, key):
        rec = self.open_record(name)
        rec.replay(shortest_path_to_action(rec.module, action))
        grant, cmd = rec.build(action)
        cmd["payload"][key] = "different-attester"
        self.rejected(rec, grant, cmd, 403)

    def independent(self, name, before, after):
        rec = self.open_record(name)
        route = via_action(rec.module, before, after)
        self.assertIsNotNone(route, f"independent-review predecessor unreachable: {before} -> {after}")
        rec.replay(route)
        grant, cmd = rec.build(after, actor=rec.actors[before])
        self.rejected(rec, grant, cmd, 403)
        rec.advance(after)

    def stable(self, name, key, before, after):
        rec = self.open_record(name)
        rec.replay(via_action(rec.module, before, after))
        grant, cmd = rec.build(after)
        cmd["payload"][key] = sample(rec.module["fields"][key][0], key, second=True)
        self.rejected(rec, grant, cmd, 422)
        rec.advance(after)

    def invalid_state(self, name):
        rec = self.open_record(name)
        terminal = rec.module["terminal"][0]
        rec.replay(paths(rec.module)[terminal])
        action = next(row[0] for row in rec.module["actions"] if terminal not in row[1])
        grant, cmd = rec.build(action)
        self.rejected(rec, grant, cmd, 409)


def add_case(label, method, *args):
    def run(test):
        method(test, *args)
    run.__name__ = label
    setattr(WorkflowTests, "test_" + label.replace("-", "_"), run)


def register_contract_tests():
    if len(CATALOG) != 40:
        raise RuntimeError(f"Expected 40 modules, loaded {len(CATALOG)}")
    for name, module in CATALOG.items():
        for action, sources, _, _, _ in module["actions"]:
            for source in sources:
                add_case(f"{name}__{source}__{action}", WorkflowTests.edge, name, action, source)
            add_case(f"{name}__{action}__authorization", WorkflowTests.authorization, name, action)
            add_case(f"{name}__{action}__input", WorkflowTests.validation, name, action)
            for i, _ in enumerate(module.get("guards", {}).get(action, [])):
                add_case(f"{name}__{action}__guard_{i}", WorkflowTests.guard, name, action, i)
        for action, key in module.get("actor_fields", {}).items():
            add_case(f"{name}__{action}__attester", WorkflowTests.actor_binding, name, action, key)
        for after, previous in module.get("independent_of", {}).items():
            for before in previous:
                add_case(f"{name}__{before}__independent_{after}", WorkflowTests.independent,
                         name, before, after)
        for key in module.get("stable_fields", []):
            uses = [a[0] for a in module["actions"] if key in a[4]]
            pairs = [(x, y) for x in uses for y in uses if via_action(module, x, y) is not None]
            if pairs:
                before, after = pairs[0]
                add_case(f"{name}__stable_{key}", WorkflowTests.stable, name, key, before, after)
        for i, case in enumerate(module["scenarios"], start=1):
            add_case(f"{name}__case_{i:02d}", WorkflowTests.scenario, name, case)
        add_case(f"{name}__state_guard", WorkflowTests.invalid_state, name)


class PersistenceTests(unittest.TestCase):
    def test_historical_triage_receipt_is_readable_and_only_replays_the_original_request(self):
        rec = self.record
        rec.replay(["start_assessment", "assign_priority", "enqueue"])
        grant, cmd = rec.build("call_for_consultation")
        old_payload = {"receipt_id": "old-receipt"}
        cmd["payload"] = old_payload
        with self.assertRaises(reference.Rejected) as fresh:
            rec.call(grant, cmd)
        self.assertEqual(fresh.exception.code, 422)
        event = {"event_id": "original-event", "event_type": "clinical-triage.call_for_consultation",
                 "schema_version": "2.0.0", "module": rec.name, "tenant_id": grant.tenant,
                 "facility_id": grant.facility, "record_id": grant.record, "record_version": rec.version + 1,
                 "command_id": cmd["command_id"], "correlation_id": cmd["correlation_id"],
                 "occurred_at": "2026-05-05T09:05:00Z", "from_state": "waiting", "to_state": "seen"}
        signature = [cmd["action"], rec.version, old_payload, grant.role, grant.purpose]
        self.db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?)",
                        (grant.tenant, grant.facility, rec.name, grant.record, rec.version + 1, cmd["action"],
                         grant.actor, cmd["command_id"], json.dumps(signature), json.dumps(event)))
        before = table_counts(self.db)
        schema = validators(rec.name)[1]
        schema.validate(event)
        self.assertFalse(schema.is_valid({**event, "schema_version": "3.0.0"}))
        self.assertEqual(rec.call(grant, cmd), event)
        for altered_grant, altered_cmd, code in (
                (grant, {**cmd, "payload": {"receipt_id": "different"}}, 409),
                (replace(grant, role="different"), cmd, 403),
                (replace(grant, record="other"), cmd, 403)):
            with self.assertRaises(reference.Rejected) as refused:
                rec.call(altered_grant, altered_cmd)
            self.assertEqual(refused.exception.code, code)
        self.assertEqual(table_counts(self.db), before)

    def test_only_a_confirmed_current_triage_call_hands_off_to_outpatient(self):
        rec = self.record
        rec.replay(["start_assessment", "assign_priority", "enqueue"])
        first = rec.advance("call_for_consultation")
        self.assertEqual(first["to_state"], "called")
        rec.advance("record_no_answer")
        self.assertEqual(rec.state, "waiting")
        latest = rec.advance("call_for_consultation")
        for action in ("confirm_consultation_started", "record_no_answer"):
            grant, command = rec.build(action)
            command["payload"]["call_event_id"] = first["event_id"]
            before = table_counts(self.db)
            with self.assertRaises(reference.Rejected) as refused:
                rec.call(grant, command)
            self.assertEqual(refused.exception.code, 422)
            self.assertEqual(table_counts(self.db), before)
        self.assertEqual(reference.pending(self.db, "outpatient-encounter", **self.scope), [])
        confirmed = rec.advance("confirm_consultation_started")
        self.assertEqual(rec.last_command["payload"]["call_event_id"], latest["event_id"])
        self.assertEqual(confirmed["to_state"], "seen")
        self.assertEqual(rec.call(rec.last_grant, rec.last_command), confirmed)
        self.assertEqual(reference.pending(self.db, "outpatient-encounter", **self.scope), [confirmed])

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = str(Path(directory.name) / "hospital-example.db")
        self.db = reference.connect(self.path)
        self.addCleanup(self.db.close)
        self.name = "clinical-triage"
        self.record = Record(self.db, self.name)
        self.action = "escalate_now"
        self.target = "emergency-department"
        self.scope = {"tenant": SCOPE["tenant"], "facility": SCOPE["facility"]}

    def test_outbox_failure_rolls_back_and_retry_survives_restart(self):
        grant, cmd = self.record.build(self.action)
        self.db.execute("""CREATE TEMP TRIGGER synthetic_outbox_fault BEFORE INSERT ON outbox
                           BEGIN SELECT RAISE(ABORT,'synthetic storage failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.record.call(grant, cmd)
        self.assertEqual(table_counts(self.db), (0, 0))
        self.db.execute("DROP TRIGGER synthetic_outbox_fault")
        event = self.record.call(grant, cmd)
        self.db.close()
        reopened = reference.connect(self.path)
        self.addCleanup(reopened.close)
        self.assertEqual(reference.execute(reopened, CATALOG, grant, **cmd), event)
        self.assertEqual(reference.pending(reopened, self.target, **self.scope), [event])
        for scope in ({**self.scope, "tenant": "other"}, {**self.scope, "facility": "other"}):
            self.assertEqual(reference.pending(reopened, self.target, **scope), [])
            with self.assertRaises(reference.Rejected):
                reference.acknowledge(reopened, self.target, event["event_id"], **scope)
        with self.assertRaises(reference.Rejected):
            reference.acknowledge(reopened, "wrong-destination", event["event_id"], **self.scope)
        reference.acknowledge(reopened, self.target, event["event_id"], **self.scope)
        reference.acknowledge(reopened, self.target, event["event_id"], **self.scope)
        self.assertEqual(reference.pending(reopened, self.target, **self.scope), [])
        self.assertEqual(table_counts(reopened), (1, 1))

    def race(self, same_key):
        ready = Barrier(2)
        grant, command = self.record.build(self.action)

        def worker(index):
            db = reference.connect(self.path)
            try:
                ready.wait(timeout=10)
                cmd = {**command, "command_id": "one-key" if same_key else f"key-{index}"}
                try:
                    return reference.execute(db, CATALOG, grant, **cmd)["event_id"]
                except reference.Rejected as err:
                    return err.code
            finally:
                db.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(worker, [0, 1]))
        self.assertEqual(table_counts(self.db), (1, 1))
        return results

    def test_concurrent_duplicate_is_one_event(self):
        first, second = self.race(same_key=True)
        self.assertIsInstance(first, str)
        self.assertEqual(first, second)

    def test_concurrent_distinct_keys_at_same_revision(self):
        results = self.race(same_key=False)
        self.assertEqual(sum(isinstance(x, str) for x in results), 1)
        self.assertIn(409, results)

    def test_replay_after_later_version_and_scope_isolation(self):
        grant, command = self.record.build(self.action)
        first = self.record.advance(self.action)
        self.record.advance("accept_emergency")
        self.assertEqual(self.record.call(grant, command), first)
        changed = {**command, "tenant": "tenant-b"}
        isolated = self.record.call(replace(grant, tenant="tenant-b"), changed)
        self.assertNotEqual(isolated["event_id"], first["event_id"])
        self.assertEqual(isolated["record_version"], 1)
        self.assertEqual(reference.pending(self.db, self.target, **self.scope), [first])

    def test_second_open_order_prevents_closure_and_cannot_reuse_result(self):
        rec = Record(self.db, "outpatient-encounter")
        rec.replay(["begin_visit","document_assessment","record_order","record_order","review_result"])
        reviewed_result = rec.last_command["payload"]["result_id"]
        for action in ("sign_and_close","review_result"):
            grant, cmd = rec.build(action)
            if action == "review_result":
                cmd["payload"]["result_id"] = reviewed_result
            before = table_counts(self.db)
            with self.assertRaises(reference.Rejected) as failure:
                rec.call(grant, cmd)
            self.assertEqual(failure.exception.code, 409 if action == "sign_and_close" else 422)
            self.assertEqual(table_counts(self.db), before)
        rec.advance("assign_pending_results")
        self.assertEqual(rec.advance("sign_and_close")["to_state"], "completed")

    def test_signed_discharge_withdrawal_reaches_both_consumers_for_the_correct_summary(self):
        rec = Record(self.db, "patient-discharge")
        rec.replay(["propose_discharge","reconcile_medication_list","coordinate_followup","authorize_discharge"])
        grant, command = rec.build("withdraw_signed_discharge")
        wrong = {**command,"payload":{**command["payload"],"summary_id":"unrelated-signed-summary"}}
        with self.assertRaises(reference.Rejected) as failure:
            rec.call(grant, wrong)
        self.assertEqual(failure.exception.code, 422)
        event = rec.advance("withdraw_signed_discharge")
        self.assertEqual(rec.state, "in_care")
        for receiver in ("admission-discharge-transfer","clinical-documentation"):
            self.assertIn(event, reference.pending(self.db, receiver, **self.scope))

    def test_followup_obligation_cannot_close_two_orders(self):
        rec = Record(self.db, "outpatient-encounter")
        rec.replay(["begin_visit", "document_assessment", "record_order", "record_order", "assign_pending_results"])
        first_obligation = rec.last_command["payload"]["followup_id"]
        grant, command = rec.build("assign_pending_results")
        duplicate = {**command, "payload": {**command["payload"], "followup_id": first_obligation}}
        before = table_counts(self.db)
        with self.assertRaises(reference.Rejected) as reused:
            rec.call(grant, duplicate)
        self.assertEqual(reused.exception.code, 422)
        with self.assertRaises(reference.Rejected) as still_pending:
            rec.advance("sign_and_close")
        self.assertEqual(still_pending.exception.code, 409)
        self.assertEqual(table_counts(self.db), before)
        event = rec.advance("assign_pending_results")
        self.assertEqual(rec.call(rec.last_grant, rec.last_command), event)
        self.assertEqual(rec.advance("sign_and_close")["to_state"], "completed")

    def test_legacy_ambiguous_obligation_requires_reconciliation(self):
        rec = Record(self.db, "outpatient-encounter")
        rec.replay(["begin_visit", "document_assessment", "record_order", "record_order",
                    "assign_pending_results", "assign_pending_results"])
        # Represent persisted v2.0 events that used one obligation for both orders.
        self.db.execute("""UPDATE events SET signature=json_set(signature, '$[2].followup_id', ?)
            WHERE module=? AND action='assign_pending_results'""", ("legacy-followup", rec.name))
        for order in rec.test_orders:
            with self.assertRaises(reference.Rejected) as unresolved:
                rec.advance("sign_and_close")
            self.assertEqual(unresolved.exception.code, 409)
            rec.test_orders[order] = False
            rec.advance("review_result")
        self.assertEqual(rec.advance("sign_and_close")["to_state"], "completed")

    def test_late_result_disposition_must_match_the_open_callback(self):
        rec = Record(self.db, "outpatient-encounter")
        rec.replay(["open_late_result_review", "attempt_contact"])
        grant, command = rec.build("confirm_followup_disposition")
        wrong = {**command, "payload": {**command["payload"], "result_id": "unrelated-result"}}
        before = table_counts(self.db)
        with self.assertRaises(reference.Rejected) as failure:
            rec.call(grant, wrong)
        self.assertEqual(failure.exception.code, 422)
        self.assertEqual(table_counts(self.db), before)
        event = rec.call(grant, command)
        self.assertEqual(event["to_state"], "completed")
        self.assertEqual(rec.call(grant, command), event)

    def test_refused_handover_preserves_outstanding_nursing_escalation(self):
        rec = Record(self.db, "nursing-workflows")
        rec.replay(["accept_task","report_concern","offer_concern_handover","decline_concern_handover"])
        self.assertEqual(rec.state, "attention")
        for forbidden in ("verify_context", "complete_task"):
            grant, cmd = rec.build(forbidden)
            with self.assertRaises(reference.Rejected) as denied:
                rec.call(grant, cmd)
            self.assertEqual(denied.exception.code, 409)
        rec.replay(["acknowledge_concern","review_task","complete_task"])
        self.assertEqual(rec.state, "performed")

    def test_emergency_handoff_receipt_after_consumer_restart(self):
        # A receiver resolves its own assignment and grant. A notification never
        # supplies clinical authorization. No payment, permanent patient ID or
        # vitals are prerequisites to either local emergency call.
        source_event = self.record.advance(self.action)
        self.assertEqual(reference.pending(self.db, self.target, **self.scope), [source_event])
        receiver = Record(self.db, self.target)
        grant, command = receiver.build("activate_response", key=source_event["event_id"])
        command["correlation_id"] = source_event["correlation_id"]
        with self.assertRaises(reference.Rejected):
            receiver.call(replace(grant, role="unassigned"), command)
        self.assertEqual(reference.pending(self.db, self.target, **self.scope), [source_event])
        first = receiver.call(grant, command)
        # Simulate losing the receiver acknowledgement after its durable commit.
        with closing(reference.connect(self.path)) as db:
            second = reference.execute(db, CATALOG, grant, **command)
            self.assertEqual(second, first)
            self.assertEqual(second["correlation_id"], source_event["correlation_id"])
            self.assertEqual(second["record_version"], 1)
            reference.acknowledge(db, self.target, source_event["event_id"], **self.scope)
        self.assertEqual(reference.pending(self.db, self.target, **self.scope), [])
        count = self.db.execute("SELECT COUNT(*) FROM events WHERE module=?", (self.target,)).fetchone()[0]
        self.assertEqual(count, 1)

    def test_idempotency_distinguishes_changed_payload_and_purpose(self):
        grant, command = self.record.build("start_assessment")
        committed = self.record.call(grant, command)
        for altered_grant, altered in (
            (grant, {**command, "payload": {"encounter_id": "another-encounter"}}),
            (replace(grant, purpose="different-permitted-purpose"), command),
        ):
            with self.assertRaises(reference.Rejected) as error:
                self.record.call(altered_grant, altered)
            self.assertEqual(error.exception.code, 409)
        self.assertEqual(self.record.call(grant, command), committed)
        self.assertEqual(table_counts(self.db), (1, 0))

    def test_wrong_or_missing_type_rejected_in_wire_schema(self):
        cmd_validator, event_validator = validators(self.name)
        self.assertFalse(cmd_validator.is_valid({"action": self.action, "expected_version": 0, "payload": {"x": 1}}))
        self.assertFalse(cmd_validator.is_valid({"action": self.action, "expected_version": -1, "payload": {}}))
        event = self.record.advance(self.action)
        for tamper in ({"record_version": 0}, {"from_state": "handed_over"}, {"event_type": "other"},
                       {"schema_version": "0.0.0"}, {"patient_name": "synthetic"}):
            self.assertFalse(event_validator.is_valid({**event, **tamper}))


class PrimitiveTests(unittest.TestCase):
    def test_bounded_wire_and_runtime_fields(self):
        values = {
            "positive-decimal": (["0.01", "1.00"], ["0", "0.00", "1e4", "NaN", 2, "-1", "1\n"]),
            "nonnegative-decimal": (["0", "1.003"], ["-1", "01", "", 0]),
            "id": (["syn-patient-7"], ["", " space", "x" * 161, "valid\n"]),
            "id-list": ([["one","two"]], [[], ["a","a"], [None]]),
            "enum:accepted|declined": (["accepted"], ["unknown",None]),
            "date": (["2024-02-29"], ["2026-02-29","2026-00-10"]),
            "datetime": (["2024-02-29T09:01:00+01:00"], ["2026-02-30T12:00:00Z",
                         "2026-04-01T09:00:00","2026-01-02T12:34:00+00:80"]),
            "positive-integer": ([1], [True, "2", 0]),
            "boolean": ([True, False], ["true", 1]),
            "uri": (["urn:example:abc", "https://example.org/codes"], ["missing-scheme", "a b:c", "urn:invalid:%XX"]),
        }
        for kind, (good, bad) in values.items():
            validator = Draft202012Validator(field_schema(kind), format_checker=FORMATS)
            for permitted, group in ((True, good), (False, bad)):
                for val in group:
                    with self.subTest(kind=kind, value=val):
                        self.assertEqual(value_valid(kind, val), permitted)
                        self.assertEqual(validator.is_valid(val), permitted)


def load_tests(loader, standard_tests, pattern):
    """Include the domain transaction regressions in the default release run."""
    from quality import test_business, test_workflow_evidence
    standard_tests.addTests(loader.loadTestsFromModule(test_business))
    standard_tests.addTests(loader.loadTestsFromModule(test_workflow_evidence))
    return standard_tests


register_contract_tests()
if __name__ == "__main__":
    unittest.main()
