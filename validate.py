"""Validate the authored library, generated projections, and published API as a unit."""
from collections import Counter
from pathlib import Path
from urllib.parse import urldefrag, unquote, urlsplit
import json
import re
import sys

import yaml
from jsonschema import Draft202012Validator

from quality.contracts import ROOT, SLUG, VERSION, field_schema, load_json, modules, value_valid
from quality.publish import render
from quality.clinical_pathways import collections
from quality.product_workflows import validate_profile

def require(ok, message):
    if not ok:
        raise ValueError(message)

def visit(start, graph):
    seen=set(start)
    todo=list(seen)
    while todo:
        for node in graph.get(todo.pop(),()):
            if node not in seen:
                seen.add(node)
                todo.append(node)
    return seen

def check_module(name, m, catalog):
    check=lambda cond,reason: require(cond, f"{name}: {reason}")
    fields=m["fields"]
    check(all(re.fullmatch(SLUG,k) and len(spec)==3 and all(isinstance(x,str) and x.strip() for x in spec) for k,spec in fields.items()), "invalid field declaration")
    for kind,label,meaning in fields.values():
        s=field_schema(kind)
        Draft202012Validator.check_schema(s)
        if "enum" in s:
            check(all(s["enum"]) and len(s["enum"])==len(set(s["enum"])), f"duplicate or empty values for {label}")
    actions={row[0]:row for row in m["actions"]}
    check(len(actions)==len(m["actions"]), "duplicate action")
    graph={}; backwards={}; states=set(); used=set()
    for action,src,dst,role,required in actions.values():
        check(all(re.fullmatch(SLUG,x) for x in [action,*src] + ([] if dst is None else [dst])) and src and role.strip(), "invalid transition")
        check(len(src)==len(set(src)) and len(required)==len(set(required)), f"duplicate state or required key in {action}")
        check(set(required)<=set(fields), f"unknown field in {action}")
        for state in src:
            target = dst if dst is not None else state
            graph.setdefault(state,set()).add(target)
            backwards.setdefault(target,set()).add(state)
        states.update(src)
        if dst is not None:
            states.add(dst)
        used.update(required)
    terminals=m["terminal"]
    check(terminals and len(set(terminals))==len(terminals) and set(terminals)<=states, "unknown or repeated outcome")
    check(visit([m["initial"]],graph)==states, "unreachable state")
    check(visit(terminals,backwards)==states, "state cannot reach any stated outcome")
    human=set()
    for title,role,keys,cmds,instruction in m["screens"]:
        check(title and role and instruction.strip() and set(keys)<=set(fields), f"bad screen {title}")
        check(all(a in actions and actions[a][3]==role for a in cmds), f"wrong role on screen {title}")
        human.update(cmds); used.update(keys)
    service=set(m.get("service_actions",[]))
    check(human|service==set(actions) and not human&service,"action has no display or explicit service owner, or has both")
    check(used==set(fields), f"unreferenced field(s): {set(fields)-used}")
    check(m["handoffs"] and len({(dst,a) for dst,a,_ in m["handoffs"]})==len(m["handoffs"]), "missing or duplicate handoff")
    for dst,a,note in m["handoffs"]:
        check(dst in catalog and dst!=name and a in actions and note.strip(), f"invalid handoff {dst}/{a}")
    for label,path,end in m["scenarios"]:
        state=m["initial"]
        for a in path:
            check(a in actions and state in actions[a][1], f"unexecutable scenario {label} at {a}")
            state=actions[a][2] or state
        check(path and state==end, f"scenario ends in {state} instead of {end}")
    for a,guards in m.get("guards",{}).items():
        check(a in actions, f"unknown guarded action {a}")
        keys=actions[a][4]
        for op,left,right in guards:
            check(left in keys and op in {"eq","same","different","lt","lte","gte"}, f"bad guard {a}")
            if op=="eq":
                check(value_valid(fields[left][0],right), f"invalid guard literal for {left}")
            else:
                check(right in keys, f"missing guard operand {a}/{right}")
    for a,(family,key) in m.get("effect_keys",{}).items():
        check(a in actions and key in actions[a][4] and fields[key][0]=="id",f"invalid physical-event identity on {a}")
        check(isinstance(family,str) and family.strip(),f"unnamed business effect on {a}")
    for a,key in m.get("actor_fields",{}).items():
        check(a in actions and key in actions[a][4] and fields[key][0]=="id","invalid authenticated-actor binding")
    check(set(m.get("stable_fields",[]))<=fields.keys(),"unknown stable field")
    for a,others in m.get("independent_of",{}).items():
        check(a in actions and set(others)<=actions.keys(), "unknown independent reviewer operation")
    for title,url,scope in m["sources"]:
        check(title and urlsplit(url).scheme=="https" and urlsplit(url).netloc and scope.strip(), "bad source mapping")
    check(m["sources"] and m["rules"], "missing sources or business rules")
    return {"states":len(states),"actions":len(actions),"edges":sum(len(a[1]) for a in actions.values()),"fields":len(fields),
            "screens":len(m["screens"]),"scenarios":len(m["scenarios"]),"handoffs":len(m["handoffs"]),"source_mappings":len(m["sources"])}

def check_refs(document, base):
    stack=[document]
    while stack:
        node=stack.pop()
        if isinstance(node,dict):
            if "$ref" in node:
                path,fragment=urldefrag(node["$ref"])
                require(not urlsplit(path).scheme, f"External network ref in {base}")
                resolved=(base.parent / unquote(path)).resolve() if path else base
                require(resolved.is_relative_to(ROOT) and resolved.is_file(), f"Missing or escaping reference {path}")
                pointer=load_json(resolved) if path else document
                if fragment:
                    for step in unquote(fragment).split("/")[1:]:
                        pointer=pointer[step.replace("~1","/").replace("~0","~")]
            stack.extend(node.values())
        elif isinstance(node,list):
            stack.extend(node)

def validate():
    catalog=modules()
    inventory=load_json(ROOT/"manifest.json")
    names=set(catalog)
    dirs={p.name for p in (ROOT/"skills").iterdir() if p.is_dir()}
    require(len(names)==40 and names==dirs=={x["name"] for x in inventory} and len(inventory)==40,"skill catalog mismatch")
    generated = render(catalog)
    expected_pathways = {path for path in generated if "/references/pathways/" in path}
    installed_pathways = {p.relative_to(ROOT).as_posix() for p in (ROOT/"skills").glob("*/references/pathways/*.json")}
    require(installed_pathways == expected_pathways, "missing or obsolete domain pathway copies")
    for path, expected in generated.items():
        target=ROOT/path
        require(target.is_file() and target.read_bytes()==expected.encode(),"Regenerate drifted output: "+path)
    _, totals = collections(catalog)
    for name,m in catalog.items():
        totals.update(check_module(name,m,catalog))
        folder=ROOT/"skills"/name
        raw=(folder/"SKILL.md").read_text()
        meta=yaml.safe_load(raw.split("---\n",2)[1])
        require(meta["name"]==name and len(meta["description"])<=1024,"frontmatter mismatch "+name)
        if "product_profile" in m:
            profile = m["product_profile"]
            filename = profile["file"]
            require(re.fullmatch(r"[a-z0-9-]+\.json", filename) and profile["name"] in meta["description"]
                    and f"](references/{filename})" in raw, "Undiscoverable product profile for "+name)
            totals.update(validate_profile(folder / "references" / filename))
        for link in re.findall(r"\]\((references/[^)]+)\)",raw):
            require((folder/link).is_file(),"Broken guide reference "+link)
        for f in ("command.schema.json","event.schema.json"):
            path=folder/"references"/f
            spec=load_json(path)
            Draft202012Validator.check_schema(spec)
            check_refs(spec,path)
    api=ROOT/"contracts/openapi.json"
    doc=load_json(api)
    require(doc["openapi"]=="3.1.1" and doc["info"]["version"]==VERSION and len(doc["paths"])==40,"API inventory")
    check_refs(doc,api)
    plugin=load_json(ROOT/".claude-plugin/plugin.json")
    marketplace=load_json(ROOT/".claude-plugin/marketplace.json")
    require(plugin["version"]==VERSION and plugin["name"]==marketplace["plugins"][0]["name"],"plugin metadata")
    require({name for name, module in catalog.items() if "product_profile" in module}
            == {"clinical-triage", "outpatient-encounter", "health-information-exchange"},
            "expected OPES Triage, MEDICABRIA and OHN profiles")
    return {"release":VERSION,"skills":len(names),**dict(totals),"command_schemas":len(names),"event_schemas":len(names),"api_paths":len(doc["paths"])}

if __name__=="__main__":
    try:
        print(json.dumps(validate(),indent=2))
    except (ValueError,KeyError,TypeError,OSError) as error:
        sys.exit(f"Validation failed: {error}")
