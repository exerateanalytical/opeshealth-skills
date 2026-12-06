"""Validate and project the prescriptive care pathways independently of observed product profiles."""
from collections import Counter
from urllib.parse import urlsplit
import re

from .contracts import ROOT, load_json

DIRECTORY = ROOT / "skills/clinical-workflow-testing/references"
COLLECTIONS = (
    "hospital-safety-pathways.json", "continuity-pathways.json",
    "acute-specialty-pathways.json", "programme-specialty-pathways.json",
)
# Adjacent entry points for pathways with no dedicated predecessor in 3.1.
ADDITIONAL_ROUTES = {
    "immunization-delivery-recall": {"outpatient-encounter", "medication-administration", "nursing-workflows"},
    "mental-health-crisis-continuity": {"emergency-department", "clinical-referrals", "patient-discharge"},
    "rehabilitation-functional-review": {"patient-discharge", "clinical-referrals", "outpatient-encounter"},
}


def entry_points(p):
    return set(p["baseline"]["existing"]) | ADDITIONAL_ROUTES.get(p["id"], set())


ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def records(value, fields, label):
    ensure(isinstance(value, list) and value, f"{label}: expected a nonempty list")
    for item in value:
        ensure(isinstance(item, dict) and set(item) == set(fields), f"{label}: invalid fields")
    return value


def distinct_strings(values, label):
    ensure(isinstance(values, list) and values and all(nonempty(v) for v in values),
           f"{label}: expected text entries")
    ensure(len(values) == len(set(values)), f"{label}: duplicate")
    return set(values)


def validate_pathway(p, known_skills):
    identifier = p["id"]
    ensure(nonempty(identifier) and ID.fullmatch(identifier) and nonempty(p["title"]), "invalid pathway identity")
    baseline = p["baseline"]
    ensure(baseline["status"] in {"missing", "fragmented"} and nonempty(baseline["gap"]), f"{identifier}: baseline")
    if baseline["existing"] != [] or baseline["status"] == "fragmented":
        distinct_strings(baseline["existing"], identifier)
    routes = entry_points(p)
    ensure(routes and routes <= known_skills, f"{identifier}: missing or unknown entry point")
    sources = records(p["sources"], ["title", "url", "application"], identifier)
    for source in sources:
        ensure(all(nonempty(v) for v in source.values()), f"{identifier}: incomplete source mapping")
        authority = urlsplit(source["url"])
        ensure(authority.scheme == "https" and authority.hostname, f"{identifier}: source URL")
    steps = records(p["steps"], ["action", "from", "to", "role", "check"], identifier)
    graph = {}
    for step in steps:
        ensure(all(nonempty(step[f]) for f in ("action", "to", "role", "check")), f"{identifier}: empty step")
        for start in distinct_strings(step["from"], identifier):
            edge = (start, step["action"])
            ensure(edge not in graph, f"{identifier}: ambiguous transition {edge}")
            graph[edge] = step["to"]
    outcomes = distinct_strings(p["outcomes"], identifier)
    ensure(nonempty(p["initial"]), f"{identifier}: initial state")
    used, reached, names = set(), set(), set()
    scenarios = records(p["scenarios"], ["name", "actions", "outcome"], identifier)
    for case in scenarios:
        ensure(nonempty(case["name"]) and case["name"] not in names, f"{identifier}: scenario name")
        names.add(case["name"])
        ensure(isinstance(case["actions"], list) and case["actions"], f"{identifier}: empty replay")
        state = p["initial"]
        for action in case["actions"]:
            edge = (state, action)
            ensure(edge in graph, f"{identifier}: invalid replay edge {edge} in {case['name']}")
            used.add(edge)
            state = graph[edge]
        ensure(state == case["outcome"] and state in outcomes, f"{identifier}: wrong scenario outcome {state}")
        reached.add(state)
    ensure(used == set(graph), f"{identifier}: untested edges {set(graph) - used}")
    ensure(reached == outcomes, f"{identifier}: untested outcome")
    probes = records(p["acceptance"], ["given", "when", "then"], identifier)
    ensure(all(all(nonempty(v) for v in probe.values()) for probe in probes), f"{identifier}: empty acceptance evidence")
    return Counter(reference_pathways=1, reference_pathway_edges=len(graph),
                   reference_pathway_scenarios=len(scenarios), target_acceptance_probes=len(probes))


def collections(known_skills):
    all_paths = []
    totals = Counter()
    seen = set()
    for filename in COLLECTIONS:
        data = load_json(DIRECTORY / filename)
        rows = records(data["pathways"], ["id", "title", "baseline", "sources", "initial", "outcomes",
                                         "steps", "scenarios", "acceptance"], filename)
        for pathway in rows:
            ensure(pathway["id"] not in seen, f"duplicate pathway {pathway['id']}")
            seen.add(pathway["id"])
            totals.update(validate_pathway(pathway, set(known_skills)))
            all_paths.append(pathway)
    ensure(set(ADDITIONAL_ROUTES) <= seen, "an additional domain route points to a missing pathway")
    return all_paths, totals
