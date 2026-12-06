"""Transactional synthetic reference adapter. Open a separate connection for each worker."""
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import sqlite3
from uuid import uuid4

from . import business
from .clinical_evidence import validate_clinical_history
from .workflow_evidence import validate_workflow_evidence
from .contracts import DEFAULT_EVENT_VERSION, guard_passes, transitions, value_valid

class Rejected(Exception):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)

@dataclass(frozen=True)
class Grant:
    actor: str
    role: str
    tenant: str
    facility: str
    module: str
    record: str
    purpose: str

SCOPE = "tenant = ? AND facility = ? AND module = ? AND record = ?"

def connect(database=":memory:"):
    db = sqlite3.connect(database, timeout=10, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS events (
        tenant TEXT NOT NULL, facility TEXT NOT NULL, module TEXT NOT NULL, record TEXT NOT NULL,
        version INTEGER NOT NULL, action TEXT NOT NULL, actor TEXT NOT NULL, command_id TEXT NOT NULL,
        signature TEXT NOT NULL, event TEXT NOT NULL, PRIMARY KEY (tenant,facility,module,record,version),
        UNIQUE (tenant,facility,module,record,actor,command_id))""")
    db.execute("""CREATE TABLE IF NOT EXISTS outbox (
        event_id TEXT NOT NULL, destination TEXT NOT NULL, event TEXT NOT NULL,
        acknowledged INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(event_id,destination))""")
    business.initialize(db)
    return db

def execute(db, catalog, grant, *, module, record, tenant, facility, command_id, correlation_id,
            action, expected_version, payload):
    """Grant comes from a trusted caller. Facility policies and service adapters belong to the adopting system."""
    scope = (tenant, facility, module, record)
    if (not isinstance(grant, Grant) or scope != (grant.tenant, grant.facility, grant.module, grant.record)
        or not value_valid("id", grant.actor) or not value_valid("text",grant.purpose)):
        raise Rejected(403, "Grant does not cover this record or purpose")
    if not all(value_valid("id",x) for x in (command_id,correlation_id,record,tenant,facility)):
        raise Rejected(400, "Invalid command or scope identifier")
    contract = catalog.get(module)
    step = transitions(contract).get(action) if contract and isinstance(action,str) else None
    if step is None:
        raise Rejected(422,"Unknown module action")
    if grant.role != step[3]:
        raise Rejected(403,"Action permission denied")
    if type(expected_version) is not int or expected_version < 0:
        raise Rejected(422,"Expected version must be a nonnegative integer")
    if (module == "clinical-triage" and action == "call_for_consultation"
            and isinstance(payload, dict) and set(payload) == {"receipt_id"}
            and value_valid("id", payload["receipt_id"])):
        # Old clients may retry an already committed v2 receipt after upgrading.
        # Return only the exact original request in the authenticated record scope.
        prior = db.execute(f"SELECT signature,event FROM events WHERE {SCOPE} AND actor=? AND command_id=?",
                           (*scope, grant.actor, command_id)).fetchone()
        if prior:
            old_event = json.loads(prior[1])
            if (old_event["schema_version"] == "2.0.0" and
                    json.loads(prior[0]) == [action, expected_version, payload, grant.role, grant.purpose]):
                return old_event
            raise Rejected(409, "Command key reused for a different request")
        raise Rejected(422, "A new consultation requires a queue call and a confirmed start")
    if not isinstance(payload,dict) or set(payload) != set(step[4]):
        raise Rejected(422,"Payload fields do not match action contract")
    for key,value in payload.items():
        if not value_valid(contract["fields"][key][0],value):
            raise Rejected(422,f"Invalid value for {key}")
    actor_field = contract.get("actor_fields",{}).get(action)
    if actor_field and payload[actor_field] != grant.actor:
        raise Rejected(403,"Actor field differs from authenticated principal")
    for guard in contract.get("guards",{}).get(action,[]):
        if not guard_passes(contract["fields"],payload,guard):
            raise Rejected(422,f"Business guard rejected {action}")
    # For real data, store a keyed evidence digest and a separate protected evidence record
    # according to the facility policy. This adapter persists only synthetic commands.
    signature = json.dumps([action,expected_version,payload,grant.role,grant.purpose],
                           sort_keys=True,separators=(",",":"))
    db.execute("BEGIN IMMEDIATE")
    try:
        prior = db.execute(f"SELECT signature,event FROM events WHERE {SCOPE} AND actor=? AND command_id=?",
                           (*scope,grant.actor,command_id)).fetchone()
        if prior:
            if prior[0] != signature:
                raise Rejected(409,"Command key reused for a different request")
            db.commit()
            return json.loads(prior[1])
        row = db.execute(f"SELECT version,event FROM events WHERE {SCOPE} ORDER BY version DESC LIMIT 1",scope).fetchone()
        version, state = (row[0],json.loads(row[1])["to_state"]) if row else (0,contract["initial"])
        if version != expected_version or state not in step[1]:
            raise Rejected(409,"Record version or state conflict")
        if module == "clinical-triage" and action in ("record_no_answer", "confirm_consultation_started"):
            call = db.execute(
                f"SELECT event FROM events WHERE {SCOPE} AND action='call_for_consultation' "
                "ORDER BY version DESC LIMIT 1", scope
            ).fetchone()
            if call is None or json.loads(call[0])["event_id"] != payload["call_event_id"]:
                raise Rejected(422, "The response must identify the current call for this ticket")
        if module in {"outpatient-encounter","patient-discharge"}:
            validate_clinical_history(db,scope,action,payload)
        if module in {"clinical-workflow-testing", "health-information-exchange", "clinical-referrals"}:
            validate_workflow_evidence(db, scope, state, action, payload)
        stable = set(contract.get("stable_fields",[])) & payload.keys()
        if stable:
            for (encoded,) in db.execute(f"SELECT signature FROM events WHERE {SCOPE}",scope):
                earlier = json.loads(encoded)[2]
                if any(earlier[key] != payload[key] for key in stable & earlier.keys()):
                    raise Rejected(422,"Command changes a bound record identifier")
        independent = contract.get("independent_of",{}).get(action,[])
        for previous_action in independent:
            creator = db.execute(f"SELECT actor FROM events WHERE {SCOPE} AND action=? ORDER BY version DESC LIMIT 1",
                                 (*scope,previous_action)).fetchone()
            if creator and creator[0] == grant.actor:
                raise Rejected(403,"Independent review requires a different person")
        try:
            business.apply(db, contract, scope, action, payload)
        except business.BusinessError as exc:
            raise Rejected(exc.status, str(exc)) from exc
        event = {"event_id":str(uuid4()), "event_type":module+"."+action,
                 "schema_version":contract.get("contract_version", DEFAULT_EVENT_VERSION),"module":module,
                 "tenant_id":tenant,"facility_id":facility,"record_id":record,"record_version":version+1,
                 "command_id":command_id,"correlation_id":correlation_id,
                 "occurred_at":datetime.now(timezone.utc).isoformat(),
                 "from_state":state,"to_state":step[2] or state}
        body = json.dumps(event,separators=(",",":"))
        db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (*scope,version+1,action,grant.actor,command_id,signature,body))
        for receiver, source_action, _ in contract["handoffs"]:
            if source_action == action:
                db.execute("INSERT INTO outbox(event_id,destination,event) VALUES (?,?,?)",(event["event_id"],receiver,body))
        db.commit()
        return event
    except BaseException:
        db.rollback()
        raise

def pending(db, destination, *, tenant, facility):
    return [json.loads(row[0]) for row in db.execute(
        "SELECT event FROM outbox WHERE destination=? AND acknowledged=0 "
        "AND json_extract(event,'$.tenant_id')=? AND json_extract(event,'$.facility_id')=? ORDER BY rowid",(destination,tenant,facility))]

def acknowledge(db, destination, event_id, *, tenant, facility):
    """Called by the synthetic transport after a consumer has durably accepted the notification."""
    cursor = db.execute("UPDATE outbox SET acknowledged=1 WHERE event_id=? AND destination=? "
                        "AND json_extract(event,'$.tenant_id')=? AND json_extract(event,'$.facility_id')=?",(event_id,destination,tenant,facility))
    if cursor.rowcount != 1:
        raise Rejected(409,"Unknown event or destination")
