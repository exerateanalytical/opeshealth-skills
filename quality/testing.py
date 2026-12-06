"""Synthetic fixtures and graph traversal for the OPES reference-adapter tests."""
from collections import deque
from datetime import date
from decimal import Decimal
from functools import lru_cache
from itertools import product
import json
import re

from jsonschema import Draft202012Validator, FormatChecker

from .contracts import actions_schema, event_schema, modules, transitions
from . import reference, business

CATALOG = modules()
SCOPE = {"tenant": "tenant-a", "facility": "facility-a", "record": "record-a"}
FORMATS = FormatChecker()


@FORMATS.checks("date-time")
def rfc3339_calendar(value):
    if not isinstance(value, str):
        return True
    match = re.fullmatch(
        r"(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?"
        r"(?:[Zz]|[+-](\d{2}):(\d{2}))", value
    )
    if not match:
        return False
    year, month, day, hour, minute, second, offset_hour, offset_minute = match.groups()
    try:
        date(int(year), int(month), int(day))
    except ValueError:
        return False
    return (int(hour) <= 23 and int(minute) <= 59 and int(second) <= 59
            and int(offset_hour or 0) <= 23 and int(offset_minute or 0) <= 59)


@lru_cache(maxsize=None)
def validators(name):
    module = CATALOG[name]
    # The generated documents are verified byte-for-semantics in the package
    # validator. Generate these validators in memory to keep each test isolated.
    command = actions_schema(module)
    event = event_schema(name, module)
    Draft202012Validator.check_schema(command)
    Draft202012Validator.check_schema(event)
    return (Draft202012Validator(command, format_checker=FORMATS),
            Draft202012Validator(event, format_checker=FORMATS))


def paths(module, start=None):
    """Breadth-first shortest paths from a given state, preserving edge action IDs."""
    origin = module["initial"] if start is None else start
    found = {origin: []}
    pending = deque([origin])
    while pending:
        state = pending.popleft()
        for action, sources, target, _, _ in module["actions"]:
            if target is not None and state in sources and target not in found:
                found[target] = [*found[state], action]
                pending.append(target)
    return found


def sample(kind, field, second=False):
    mark = "changed" if second else "syn"
    if kind.startswith("enum:"):
        values = kind[5:].split("|")
        return values[1] if second and len(values) > 1 else values[0]
    samples = {
        "id": f"{mark}-{field}",
        "text": f"{mark} {field} evidence",
        "code": f"{mark}-{field}",
        "id-list": [f"{mark}-{field}"],
        "code-list": [f"{mark}-{field}"],
        "datetime": "2026-05-06T09:05:00+01:00" if second else "2026-05-05T09:05:00Z",
        "date": "2026-05-06" if second else "2026-05-05",
        "uri": f"urn:example:{mark}:{field}",
        "boolean": not second,
        "integer": 2 if second else 1,
        "positive-integer": 2 if second else 1,
        "decimal": "2.00" if second else "1.00",
        "positive-decimal": "2.00" if second else "1.00",
        "nonnegative-decimal": "2.00" if second else "1.00",
    }
    return samples[kind]


def alternatives(kind, key, payload, guards):
    """Small finite synthetic domain, including each comparator's current value."""
    initial = payload[key]
    candidates = [initial, sample(kind, key, True)]
    if kind.startswith("enum:"):
        candidates.extend(kind[5:].split("|"))
    if kind in {"positive-decimal", "decimal", "nonnegative-decimal"}:
        candidates.extend(["1.00", "2.00", "3.00"])
    if kind in {"integer", "positive-integer"}:
        candidates.extend([1, 2, 3])
    for op, left, right in guards:
        if left == key and op == "eq":
            candidates.append(right)
        elif op != "eq":
            if left == key:
                candidates.append(payload[right])
            if right == key:
                candidates.append(payload[left])
    unique = []
    for candidate in candidates:
        if candidate not in unique:
            unique.append(candidate)
    return unique


def condition(module, payload, guard):
    """Independent semantic expectation for a typed fixture, separate from execute."""
    op, field, right = guard
    left = payload[field]
    if op == "eq":
        return left == right
    right = payload[right]
    if module["fields"][field][0] in {"decimal","nonnegative-decimal","positive-decimal"}:
        left, right = Decimal(left), Decimal(right)
    if op == "different":
        return left != right
    if op == "same":
        return left == right
    if op == "lt":
        return left < right
    if op == "lte":
        return left <= right
    if op == "gte":
        return left >= right
    raise ValueError(f"Unhandled guard {op}")


def fixture(name, action, actor, fail_guard=None):
    module = CATALOG[name]
    keys = transitions(module)[action][4]
    values = {key: sample(module["fields"][key][0], key) for key in keys}
    actor_key = module.get("actor_fields", {}).get(action)
    if actor_key:
        values[actor_key] = actor
    guards = module.get("guards", {}).get(action, [])
    changeable = set()
    for op, key, operand in guards:
        changeable.add(key)
        if op != "eq":
            changeable.add(operand)
    ordered = sorted(changeable - {actor_key})
    domains = [alternatives(module["fields"][key][0], key, values, guards) for key in ordered]
    for combination in product(*domains):
        proposal = {**values, **dict(zip(ordered, combination))}
        if all(condition(module, proposal, g) == (i != fail_guard) for i, g in enumerate(guards)):
            return proposal
    # Equivalent guards may preclude isolating one false condition; still exercise
    # the configured rejection using a field-valid payload that violates it.
    if fail_guard is not None:
        for combination in product(*domains):
            proposal = {**values, **dict(zip(ordered, combination))}
            if not condition(module, proposal, guards[fail_guard]):
                return proposal
    raise AssertionError(f"No synthetic assignment for {name}/{action} with guard {fail_guard}")


class Record:
    def __init__(self, db, name):
        self.db = db
        self.name = name
        self.module = CATALOG[name]
        self.state = self.module["initial"]
        self.version = 0
        self.last_grant = None
        self.last_command = None
        self.actors = {}
        self.test_orders = {}
        self.fix_build = None
        self.last_delivery_id = None
        self.last_call_event_id = None
        if name == "pharmacy-management":
            self.seed_pharmacy_balances()

    def seed_pharmacy_balances(self):
        scope = {"tenant": SCOPE["tenant"], "facility": SCOPE["facility"]}
        product = sample("code", "medication_code")
        unit = sample("code", "quantity_unit")
        business.authorize_line(self.db, **scope, prescription_id=sample("id","prescription_id"),
                                line_id=sample("id","line_id"), order_version=sample("id","order_version"),
                                product=product, unit=unit, authorized="8")
        business.register_lot(self.db, **scope, lot_id=sample("id","lot_id"), product=product,
                              unit=unit, opening="20")

    def supply_fixture(self, action, payload, scope):
        # An independent order feed and stock feed seed the source of truth.
        # The simulated form reads values it would display before a user issues.
        row = self.db.execute("""SELECT remaining FROM prescription_authorities WHERE tenant=?
            AND facility=? AND prescription_id=? AND line_id=? AND order_version=? AND active=1""",
            (scope["tenant"], scope["facility"], payload["prescription_id"], payload["line_id"],
             payload["order_version"])).fetchone()
        stock = self.db.execute("""SELECT available FROM pharmacy_lots WHERE tenant=? AND facility=?
            AND lot_id=? AND product=? AND unit=?""", (scope["tenant"], scope["facility"],
            payload["lot_id"], payload["medication_code"], payload["quantity_unit"])).fetchone()
        if row and stock and Decimal(row[0]) > 0:
            payload["outstanding"], payload["available"] = row[0], stock[0]
            payload["fill"] = row[0] if action == "dispense_balance" else str(Decimal(row[0])/2)


    def build(self, action, actor=None, key=None, **scope):
        step = transitions(self.module)[action]
        actor = actor or f"actor-{action}"
        scope = {**SCOPE, **scope}
        grant = reference.Grant(actor=actor, role=step[3], module=self.name, purpose="synthetic-review", **scope)
        command = dict(**scope, module=self.name, command_id=key or f"cmd-{self.version + 1}",
                       correlation_id="corr-1", action=action, expected_version=self.version,
                       payload=fixture(self.name, action, actor))
        if self.name == "clinical-triage" and "call_event_id" in command["payload"] and self.last_call_event_id:
            command["payload"]["call_event_id"] = self.last_call_event_id
        if self.name == "clinical-workflow-testing" and action == "start_run":
            command["payload"]["run_id"] = f"test-run-{self.version + 1}"
            if self.fix_build is not None:
                command["payload"]["build_id"] = self.fix_build
        if self.name == "health-information-exchange" and "delivery_id" in command["payload"]:
            command["payload"]["delivery_id"] = (f"delivery-{self.version + 1}" if action == "commit_disclosure"
                                                 else self.last_delivery_id)
        if self.name == "outpatient-encounter":
            if action == "record_order":
                command["payload"]["order_id"] = f"order-{self.version + 1}"
            elif action in ("review_result", "assign_pending_results"):
                open_orders = [order for order, accounted in self.test_orders.items() if not accounted]
                command["payload"]["order_id"] = next(iter(open_orders), next(iter(self.test_orders), "orphan"))
                if action == "review_result":
                    command["payload"]["result_id"] = f"result-{self.version + 1}"
                else:
                    command["payload"]["followup_id"] = f"followup-{self.version + 1}"
        effect = self.module.get("effect_keys", {}).get(action)
        if effect and effect[1] not in self.module.get("stable_fields", []):
            command["payload"][effect[1]] = f"synthetic-{action}-{self.version + 1}"
        if self.name == "pharmacy-management" and action in {"dispense_balance", "dispense_partial"}:
            self.supply_fixture(action, command["payload"], scope)
        if self.name == "pharmacy-management" and action == "record_pickup":
            receipt = self.db.execute("""SELECT json_extract(signature,'$[2].issue_id') FROM events
                WHERE tenant=? AND facility=? AND module=? AND record=? AND action='dispense_balance'
                ORDER BY version DESC LIMIT 1""", (scope["tenant"],scope["facility"],self.name,scope["record"])).fetchone()
            if receipt:
                command["payload"]["issue_id"] = receipt[0]
        if self.name == "pharmacy-management" and action == "record_partial_pickup":
            # Build a receipt for an actual prior issue in this record.
            partial = self.db.execute("""SELECT signature FROM events
                WHERE tenant=? AND facility=? AND module=? AND record=? AND action='dispense_partial'
                ORDER BY version DESC LIMIT 1""", (scope["tenant"],scope["facility"],self.name,scope["record"])).fetchone()
            if partial:
                item = json.loads(partial[0])[2]
                command["payload"].update({key:item[key] for key in ("issue_id","fill","quantity_unit")})
            command["payload"]["receipt_id"] = f"partial-receipt-{self.version + 1}"
        return grant, command

    def call(self, grant, command):
        return reference.execute(self.db, CATALOG, grant, **command)

    def advance(self, action):
        grant, command = self.build(action)
        event = self.call(grant, command)
        if self.name == "clinical-workflow-testing" and action == "submit_fix":
            self.fix_build = command["payload"]["fix_build_id"]
        if self.name == "health-information-exchange" and action == "commit_disclosure":
            self.last_delivery_id = command["payload"]["delivery_id"]
        if self.name == "clinical-triage" and action == "call_for_consultation":
            self.last_call_event_id = event["event_id"]
        if self.name == "outpatient-encounter" and action in ("record_order", "review_result", "assign_pending_results"):
            self.test_orders[command["payload"]["order_id"]] = action != "record_order"
        self.actors[action] = grant.actor
        self.last_grant, self.last_command = grant, command
        self.state, self.version = event["to_state"], event["record_version"]
        return event

    def replay(self, actions):
        for action in actions:
            self.advance(action)


def shortest_path_to_action(module, action):
    if action == "record_partial_pickup":
        return [*shortest_path_to_action(module, "dispense_partial"), "dispense_partial"]
    options = paths(module)
    return min((options[s] for s in transitions(module)[action][1] if s in options), key=len)


def via_action(module, predecessor, successor):
    """Find a positive path with the predecessor observed before attempting successor."""
    branch = transitions(module)[predecessor]
    remaining = paths(module, branch[2])
    candidates = [remaining[s] for s in transitions(module)[successor][1] if s in remaining]
    if not candidates:
        return None
    return [*shortest_path_to_action(module, predecessor), predecessor, *min(candidates, key=len)]
