"""Regenerate reference material from the 40 authored module specifications."""
import argparse
import json
from .audit_guide import audit_files
from .clinical_pathways import collections, entry_points
from .contracts import ROOT, VERSION, DEFAULT_EVENT_VERSION, actions_schema, event_schema, field_schema, load_json, modules, openapi_path, transition_groups

VISIT_TASKS = {
    "patient-registration": "front-desk intake, patient registration and check-in",
    "clinical-triage": "triage intake, queue reassessment and handoff to consultation",
    "outpatient-encounter": "outpatient consultation, clinician assessment, treatment planning and follow-up",
    "electronic-prescribing": "prescribing during a consultation and routing the signed order to pharmacy",
    "pharmacy-management": "dispensing, partial fills, pharmacy pickup and uncollected medicines",
}

CARE_PLAN_SKILLS = {"nursing-workflows", "inpatient-management", "clinical-documentation", "clinical-workflow-testing"}


def as_json(value):
    return json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+"\n"

def pointers(module):
    return {
        "workflow.json":"Reachable states, permitted transitions and decision rules.",
        "security.json":"Action ownership and server-side identity and scope checks.",
        "ui.json":"Role-specific screens, fields, commands, layout and error states.",
        "tests.json":"Named synthetic paths and expected workflow outcomes.",
        "operational-contract.json":"Handoff owners, acknowledgment and failure handling.",
        "command.schema.json":"Typed action payloads, including required inputs.",
        "event.schema.json":"The committed event returned to an authorized caller.",
        "standards.md":"Official sources and the limits of each mapping.",
        "module.json":"The authoritative authoring record and implementation constraints."
    }

def skill_files(name, m, clinical_paths=()):
    contract_version = m.get("contract_version", DEFAULT_EVENT_VERSION)
    actions = m["actions"]
    roles = sorted({a[3] for a in actions})
    states = sorted({state for _,src,dst,_,_ in actions for state in [*src,dst] if state is not None})
    steps = [{"action":act,"from":src,"to":dst,"role":role,"required_fields":fields,
              "guards":m.get("guards",{}).get(act,[])} for act,sources,target,role,fields in actions for src,dst in transition_groups(sources, target)]
    landing = m["screens"][0][0]
    sample = ", ".join(a[0].replace("_"," ") for a in actions[:3])
    description = f"Design, implement or audit {m['title'].lower()} in hospital software. Use for {m['entity']} records, {landing.lower()}, or tasks such as {sample}."
    profile = m.get("product_profile")
    if name == "clinical-workflow-testing":
        description += " Use to lead a cross-module workflow audit of MEDICURIA or another hospital product, find missing clinical services, diagnose defects and verify repairs. Use for immunization, prevention, child development, mental health, rehabilitation, palliative care, medicine reconciliation, infection prevention, diagnostic follow-up, maternity and neonatal care, anaesthesia and recovery, oncology, dialysis, HIV/TB, outbreak management, nutrition, wounds, dental care, transport, transplantation and forensic care."
    if name in VISIT_TASKS:
        description += f" Use for {VISIT_TASKS[name]}."
    if name in CARE_PLAN_SKILLS:
        description += " Use to audit a bedside care plan, signed revisions, draft approval and responsibility for clinical activities."
    if profile:
        description += f" Use for {profile['name']} workflows covering {profile['topics']}."
    cmd = actions_schema(m)
    evt = event_schema(name,m)
    files = audit_files()
    files["references/command.schema.json"] = as_json(cmd)
    files["references/event.schema.json"] = as_json(evt)
    files["references/workflow.json"] = as_json({
        "version":contract_version,"entity":m["entity"],"initial_state":m["initial"],
        "outcomes":m["terminal"],"states":states,"transitions":steps,
        "implementation_rules":m["rules"],"inherited_requirements":m["inherited_requirements"],
        "interpretation":"Sources list alternative starting states for one action. Repeated observations, holds, corrections and reopened cases preserve prior events. An outcome may admit a subsequent action."})
    files["references/security.json"] = as_json({
        "version":contract_version,"default":"deny","scope":["tenant","facility","record","purpose"],
        "principal_source":"Authenticated, active and scoped server grant. Validate purpose against facility policy before creating a grant.",
        "roles":roles,"permissions":[{"action":a[0],"permission":name+"."+a[0],"role":a[3]} for a in actions],
        "independent_of":m.get("independent_of",{}),"actor_fields":m.get("actor_fields",{}),"stable_fields":m.get("stable_fields",[]),
        "audit":["authenticated actor","delegation or service identity","record","purpose","decision","event/command ID","time"],
        "business_effect_keys":m.get("effect_keys",{}),
        "rules":["Evaluate grants afresh before returning a cached response or issuing an event.",
                 "Enforce tenant, facility, subject and resource ownership for each referenced identifier. Facility roles are locally provisioned privileges.",
                 "Protect clinical evidence and signed records separately from transport logs. A workflow response carries opaque identifiers and state only.",
                 "Emergency clinical routing and emergency access permissions are separately governed decisions. Retain reasons for exceptional access and review."]})
    fields={k:{"label":label,"definition":desc,"type":kind,"constraints":field_schema(kind),
               "required_by":[a[0] for a in actions if k in a[4]]} for k,(kind,label,desc) in m["fields"].items()}
    files["references/ui.json"]=as_json({
        "version":contract_version,"screens":[{"title":title,"role":role,"fields":keys,"actions":acts,"interaction":notes} for title,role,keys,acts,notes in m["screens"]],
        "service_actions":m.get("service_actions",[]),"field_dictionary":fields,
        "forms":[{"action":a,"role":role,"required":required,"available_from":src,"result_state":dst if dst is not None else "same as current state",
                  "server_rules":m.get("guards",{}).get(a,[]),"actor_bound_field":m.get("actor_fields",{}).get(a),
                  "feedback":"Show the recorded outcome and receipt. For refusal or conflict preserve the prior state and display the actionable reason."}
                 for a,src,dst,role,required in actions],
        "component_mapping":{"id":"Scoped record lookup or read-only evidence link","id-list":"Scoped multiselect with search",
                             "code":"Versioned code picker where bound to terminology","code-list":"Multi-code picker","enum":"Labeled select or radio group",
                             "decimal":"Exact-decimal input with unit or currency adjacent","date":"Calendar with typed alternative",
                             "datetime":"Time plus timezone and original source time","boolean":"Explicit yes/no decision; begin unset for required human input"},
        "layout":{"desktop":"Place primary task, role and record identity first. Keep queue and detail adjacent where space allows. Use fieldsets for related decisions.",
                  "narrow":"Collapse to one column; place labels above controls. Move secondary fields behind an accessible detail view and confine scrolling to wide tables.",
                  "rhythm":"Use the product design tokens; baseline 16 px text, 8 px spacing increments and a visible focus ring. Switch density by task, without reducing the hit area for critical controls.",
                  "states":{"loading":"Retain context, disable duplicate submits, announce progress.",
                            "empty":"Show whether the queue is empty or filtered; preserve a clear way back.",
                            "denied":"Hide sensitive evidence and identify the permission needed when appropriate.",
                            "conflict":"Retain draft inputs, show the current server version, require review before resubmission.",
                            "offline":"Show local capture and synchronization status separately. Reconcile the command ID before retry.",
                            "invalid":"Associate errors with labeled inputs, announce the summary and focus the first failing field.",
                            "success":"Show the durable receipt and distinguish downstream acknowledgment."}},
        "evidence":"Exercise keyboard-only use, visible focus, 320 CSS px reflow, 200% zoom, large touch targets and error announcements on the actual screens. Clinical review owns patient identification and urgency cues."})
    files["references/tests.json"]=as_json({
        "version":contract_version,"scope":"Reference scenarios for synthetic workflow testing",
        "scenarios":[{"id":f"{name}-{i:02}","name":title,"initial":m["initial"],"actions":acts,"expected_state":end}
                     for i,(title,acts,end) in enumerate(m["scenarios"],1)],
        "port_to_target":["Run named examples on the actual API with synthetic data and verify the resulting state and evidence.",
                          "Cover unauthorized role and record, stale version, missing field, semantic rule violation, parallel commands, offline recovery and an unavailable consumer.",
                          "For each handoff inspect the receiver, operator queue and reconciliation ID before declaring completion."]})
    files["references/operational-contract.json"]=as_json({
        "version":contract_version,"defined_events":[name+"."+a[0] for a in actions],
        "handoffs":[{"event_type":name+"."+act,"consumer":peer,"responsibility":notes} for peer,act,notes in m["handoffs"]],
        "delivery":"Commit the local operation and scoped outbox atomically. Resolve the permitted destination and conditional routing from trusted business context. Deduplicate at the consumer by event ID before applying side effects. Receipt and business completion are distinct.",
        "outage":"Retain pending notifications, retry with bounded backoff, escalate persistent failures to an operator, and reconcile source and receiver versions.",
        "identity":"Namespace identifiers by issuer, tenant and facility. Apply patient or entity matching and purpose-of-use consent at the point of disclosure.",
        "policy":"Load organization-specific facts from approved controlled sources. Revalidate authoritative evidence under the transaction or with an explicit precondition. Each handoff requires a real target adapter for production."})
    doc = "# Sources and applicability\n\n"
    for title,url,scope in m["sources"]:
        doc+=f"- {scope} [{title}]({url})\n"
    doc+="\n## OPES implementation decisions\n\nState names, role labels, field keys and API paths are OPES design choices. Agree terminology versions, local adaptations, access policies and licensed content with the receiving institution. A mapped resource or guideline alone does not establish conformance.\n"
    files["references/standards.md"]=doc
    body = "---\nname: "+name+"\ndescription: "+json.dumps(description,ensure_ascii=False)+"\n---\n\n# "+m["title"]+"\n\n"
    body+="Inspect the existing "+m["entity"]+" model, its users and downstream systems. Map the active record, role, event history and facility scope before editing a workflow.\n\n## Decisions to preserve\n\n"
    body+="".join("- "+x+"\n" for x in m["rules"])
    body+="\n## Use on a project\n\n1. Read the workflow and security references. Trace the current state, command owner and trusted checks for the screen or API under review.\n"
    body+="2. Map scoped identifiers and conditional fields using the command schema. Confirm each policy, date, unit and exceptional permission with its authoritative source.\n"
    body+="3. Implement the relevant alternate path, receipt and recovery behavior. Verify the receiving system for each handoff listed below.\n"
    body+="4. Replay a named scenario with synthetic records. Exercise a rejected command, a retry and the next user's visible work queue. Record the build, observed outcomes and any pending review.\n"
    body+="\n## Audit and improve a workflow\n\nUse the [workflow audit guide](references/audit-workflow.md) when reviewing an existing implementation. Record the observed path and the proposed correction in the [audit report format](references/audit-report.schema.json). Include the responsible team, failure recovery and evidence needed to close the finding.\n"
    if name == "clinical-workflow-testing":
        body+="\nFor a whole-product review, use the [cross-module audit procedure](references/cross-module-audit.md). Start with one patient journey and follow it across the sender and receiver. Keep a coverage register of the areas still awaiting evidence.\n"
    if name == "clinical-workflow-testing":
        body+="\nStart at the [clinical coverage assessment](references/clinical-coverage.md) and [repository evidence](references/repository-evidence.md). Select a [hospital safety](references/hospital-safety-pathways.json), [continuity](references/continuity-pathways.json), [acute specialty](references/acute-specialty-pathways.json) or [programme and specialty](references/programme-specialty-pathways.json) pathway. For a missing diagnostic report, run the [expected-result check](references/expected-results-check.md). For cross-facility referral and triage, consult [OHN and standalone triage handoff evidence](references/ohn-triage-handoffs.md). For offline bedside administration and outpatient synchronization, use the [Mobile Clinic handoff checks](references/mobile-clinic-handoffs.md).\n"
    if name in {"clinical-workflow-testing", "clinical-triage", "clinical-referrals", "health-information-exchange"}:
        files["references/ohn-triage-handoffs.md"] = (ROOT / "quality/ohn-triage-handoffs.md").read_text(encoding="utf-8")
        if name != "clinical-workflow-testing":
            body+="\nFollow a referral decision from the source outbox into the named recipient's worklist with the [OHN referral and triage handoff cases](references/ohn-triage-handoffs.md).\n"
    if name in VISIT_TASKS or name == "clinical-workflow-testing":
        files["scripts/check_consultation_queue.py"] = (ROOT / "quality/consultation_queue.py").read_text(encoding="utf-8")
        files["references/ambulatory-visit.md"] = (ROOT / "quality/ambulatory-visit.md").read_text(encoding="utf-8")
        body+="\nFor intake, consultation or dispensing, use the [outpatient visit audit](references/ambulatory-visit.md) to test the handoff to the next team, including high-census ranking and visibility, missed calls, partial supply, late results and interrupted writes.\n"
    if name in CARE_PLAN_SKILLS:
        files["references/bedside-care-plan.md"] = (ROOT / "quality/bedside-care-plan.md").read_text(encoding="utf-8")
        body += "\nFor signed care plans, use the [bedside care-plan audit](references/bedside-care-plan.md) to trace the approved plan, pending revisions, activity owners and the receiving nurse's view.\n"
    local_paths = [p for p in clinical_paths if name in entry_points(p)]
    if local_paths:
        body+="\n## Additional clinical pathways to audit\n\nUse these source-mapped designs to test a patient journey across its responsible teams. For each path, inspect the named gap, trace the actual application, and replay its interrupted cases before proposing or verifying a correction.\n\n"
        for path in local_paths:
            relative = "references/pathways/" + path["id"] + ".json"
            files[relative] = as_json(path)
            body+=f"- [{path['title']}]({relative})\n"
    if profile:
        body+=f"\n## {profile['name']}\n\nUse the [product workflow profile](references/{profile['file']}) for {profile['topics']}. "
        body+="Find a workflow by its ID below. Follow each action from its allowed starting state, identify the responsible role and apply its checks. Read the source labels to distinguish implementation, tests, design, owner policy and recommended corrections. An entry marked proposed is an acceptance target. Replay the scenarios on the target build with synthetic records and capture both ends of each handoff.\n\n"
        product = load_json(ROOT / "skills" / name / "references" / profile["file"])
        if product["name"] != profile["name"]:
            raise ValueError(f"{name}: product profile name mismatch")
        body+="".join(f"- `{flow['id']}` — {flow['title']}\n" for flow in product["workflows"])
    body+="\n## Example work\n\n"
    for title,path,end in m["scenarios"][:2]:
        body+=f"- **{title}.** "+' → '.join(x.replace('_',' ') for x in path)+f". Expected outcome: `{end}`.\n"
    body+="\n## Handoffs\n\n"+"".join(f"- On `{a}`, coordinate with `{peer}`. {note}\n" for peer,a,note in m["handoffs"])
    body+="\n## References\n\n"+"".join(f"- [{f}](references/{f}) — {d}\n" for f,d in pointers(m).items())
    files["SKILL.md"]=body
    return files, description

def render(catalog):
    outputs = {}
    manifest = []
    paths = {}
    clinical_paths, _ = collections(catalog)
    for name,m in sorted(catalog.items()):
        files,desc = skill_files(name,m,clinical_paths)
        outputs.update({f"skills/{name}/{k}":v for k,v in files.items()})
        paths[f"/modules/{name}/records/{{recordId}}/commands"]=openapi_path(name)
        manifest.append({"name":name,"description":desc,"version":VERSION,"entity":m["entity"],
                         "actions":len(m["actions"]),"fields":len(m["fields"]),"screens":len(m["screens"]),
                         "scenario_paths":len(m["scenarios"]),"handoffs":len(m["handoffs"])})
    outputs["manifest.json"]=as_json(manifest)
    outputs["contracts/openapi.json"]=as_json({
        "openapi":"3.1.1","info":{"title":"OPES Healthcare Engineering Reference API","version":VERSION,
                                 "description":"Proposed implementation contracts for synthetic or approved adapters. Roles, policies and identity are resolved by the adopting system."},
        "paths":paths,"components":{"securitySchemes":{"bearerAuth":{"type":"http","scheme":"bearer"}}}})
    return outputs

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="fail if committed products differ")
    args=parser.parse_args()
    for path,content in render(modules()).items():
        dest=ROOT/path
        if args.check:
            if not dest.is_file() or dest.read_bytes()!=content.encode():
                raise SystemExit("Generated file differs: "+path)
        else:
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_bytes(content.encode())

if __name__=="__main__":
    main()
