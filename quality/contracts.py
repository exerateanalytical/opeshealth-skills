"""Schemas used by both the publisher and the synthetic reference adapter."""
from pathlib import Path
import json
import re
from datetime import date, datetime
from decimal import Decimal
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
VERSION = "3.3.2"
DEFAULT_EVENT_VERSION = "2.0.0"
DIALECT = "https://json-schema.org/draft/2020-12/schema"
SLUG = r"^[a-z][a-z0-9_]*$"
END = r"(?![\s\S])"
IDENTIFIER = r"^[A-Za-z0-9][A-Za-z0-9._:@/-]{0,159}" + END
UNSIGNED = r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?"
DECIMAL_PATTERNS = {
    "decimal": f"^-?{UNSIGNED}{END}",
    "nonnegative-decimal": f"^{UNSIGNED}{END}",
    "positive-decimal": r"^(?:[1-9][0-9]*(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)" + END,
}

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def object_schema(properties, required=None):
    return {"type": "object", "properties": properties, "required": list(properties) if required is None else required,
            "additionalProperties": False}

def field_schema(kind):
    if kind.startswith("enum:"):
        return {"type": "string", "enum": kind[5:].split("|")}
    if kind in DECIMAL_PATTERNS:
        return {"type": "string", "pattern": DECIMAL_PATTERNS[kind], "maxLength": 48}
    if kind == "id":
        return {"type": "string", "pattern": IDENTIFIER, "maxLength": 160}
    if kind in ("text", "code"):
        return {"type": "string", "pattern": r"\S", "minLength": 1, "maxLength": 2000 if kind == "text" else 160}
    if kind in ("id-list", "code-list"):
        return {"type": "array", "items": field_schema(kind.removesuffix("-list")), "uniqueItems": True, "minItems": 1, "maxItems": 512}
    if kind in ("datetime", "date", "uri"):
        schema = {"type":"string", "format":{"datetime":"date-time","date":"date","uri":"uri"}[kind], "maxLength":2048}
        if kind == "datetime":
            schema["pattern"] = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt](?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.[0-9]+)?(?:[Zz]|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])" + END
        if kind == "date":
            schema["pattern"] = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}" + END
        if kind == "uri":
            schema["pattern"] = r"^[A-Za-z][A-Za-z0-9+.-]*:(?:%[0-9A-Fa-f]{2}|[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=-])+" + END
        return schema
    if kind in ("integer","positive-integer"):
        return {"type":"integer", **({"minimum":1} if kind == "positive-integer" else {})}
    if kind == "boolean":
        return {"type":"boolean"}
    raise ValueError(f"Unknown field type {kind}")

def value_valid(kind, value):
    schema = field_schema(kind)
    if kind.endswith("-list"):
        return (isinstance(value, list) and 1 <= len(value) <= 512 and
                all(value_valid(kind.removesuffix("-list"), item) for item in value) and len(value) == len(set(value)))
    if schema["type"] == "boolean":
        return type(value) is bool
    if schema["type"] == "integer":
        return type(value) is int and (kind != "positive-integer" or value > 0)
    if not isinstance(value,str) or len(value) > schema.get("maxLength", 10000):
        return False
    if "enum" in schema:
        return value in schema["enum"]
    if "pattern" in schema and not re.search(schema["pattern"], value):
        return False
    if kind in ("id","decimal","positive-decimal","nonnegative-decimal") and value.endswith("\n"):
        return False
    try:
        if kind == "datetime":
            return datetime.fromisoformat(value.upper().replace("Z","+00:00")).tzinfo is not None
        if kind == "date":
            date.fromisoformat(value)
        if kind == "uri":
            return bool(urlsplit(value).scheme)
    except ValueError:
        return False
    return True

def guard_passes(fields, payload, guard):
    op, key, operand = guard
    left = payload[key]
    if op == "eq":
        if fields[key][0] in DECIMAL_PATTERNS:
            return Decimal(left) == Decimal(operand)
        return left == operand
    right = payload[operand]
    if fields[key][0] in DECIMAL_PATTERNS:
        left, right = Decimal(left), Decimal(right)
    operations = {"same": lambda: left == right, "different": lambda: left != right,
                  "lte": lambda: left <= right, "gte": lambda: left >= right, "lt": lambda: left < right}
    return operations[op]()

def modules():
    return {p.parents[1].name:load_json(p) for p in sorted((ROOT/"skills").glob("*/references/module.json"))}

def transitions(module):
    return {row[0]: row for row in module["actions"]}

def transition_groups(sources, target):
    """A null target records evidence while preserving the current state."""
    if target is None:
        return [([source], source) for source in sources]
    return [(sources, target)]

def actions_schema(module):
    return {"$schema":DIALECT, "title":"OPES workflow command", "oneOf":[
        object_schema({"action":{"const":action}, "expected_version":{"type":"integer","minimum":0},
                       "payload":object_schema({key:{"$ref":"#/$defs/"+key} for key in fields})})
        for action, _, _, _, fields in module["actions"]],
        "$defs":{k:{**field_schema(kind),"title":label,"description":meaning}
                 for k,(kind,label,meaning) in module["fields"].items()}}

def event_schema(name, module):
    props = {"event_id":field_schema("id"), "event_type":{"type":"string"},
             "schema_version":{"const":module.get("contract_version", DEFAULT_EVENT_VERSION)}, "module":{"const":name}, "tenant_id":field_schema("id"),
             "facility_id":field_schema("id"), "record_id":field_schema("id"),
             "record_version":field_schema("positive-integer"), "command_id":field_schema("id"),
             "correlation_id":field_schema("id"), "occurred_at":field_schema("datetime"),
             "from_state":{"type":"string"}, "to_state":{"type":"string"}}
    branches = [{"properties":{"event_type":{"const":name+"."+action},
                               "from_state":{"enum":src}, "to_state":{"const":dst}}}
                for action,sources,target,_,_ in module["actions"]
                for src,dst in transition_groups(sources, target)]
    current = {"$schema":DIALECT,"title":name+" committed event",**object_schema(props),"oneOf":branches}
    if "historical_event_schema" in module:
        historical = load_json(ROOT / "skills" / name / "references" / module["historical_event_schema"])
        return {"$schema": DIALECT, "title": name+" committed event by version", "oneOf": [current, historical]}
    return current

def openapi_path(name):
    def content(schema): return {"application/json":{"schema":schema}}
    error=object_schema({"code":{"type":"string"}, "message":{"type":"string"}})
    def parameter(key, where, desc):
        return {"name":key, "in":where, "description":desc, "required":True, "schema":field_schema("id")}
    # Paths in this embedded Path Item resolve against its enclosing OpenAPI document.
    prefix="../skills/"+name+"/references/"
    return {"post":{"operationId":name.replace("-","_")+"_command",
                    "summary":"Apply an authorized "+name.replace("-"," ")+" transition",
                    "description":"Resolve actor, purpose, tenant, facility and record grants from trusted request context. Load server-owned evidence before evaluating state, business and concurrency guards. New records start at version zero.",
                    "security":[{"bearerAuth":[]}],
                    "parameters":[parameter("recordId","path","Scoped aggregate identifier."),
                                  parameter("Idempotency-Key","header","Stable identifier for one command and retry identity."),
                                  parameter("X-Correlation-Id","header","Trace identifier retained through downstream delivery.")],
                    "requestBody":{"required":True,"content":content({"$ref":prefix+"command.schema.json"})},
                    "responses":{"200":{"description":"Committed result or authorized exact replay","content":content({"$ref":prefix+"event.schema.json"})},
                                 **{code:{"description":desc,"content":content(error)} for code,desc in
                                    [("400","Malformed request"),("401","Authentication required"),("403","Role, scope or independent-review check denied"),
                                     ("409","Stale revision, invalid current state or conflicting command key"),("422","Invalid fields or business guard"),
                                     ("503","Temporary storage or processing failure; retry using the original command ID")]}}}}
