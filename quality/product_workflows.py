"""Replay product-specific workflow examples and check their evidence labels."""
from collections import Counter
from urllib.parse import urlsplit
import re

from .contracts import load_json


def validate_profile(path):
    profile = load_json(path)

    def check(condition, message):
        if not condition:
            raise ValueError(f"{path.name}: {message}")

    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())

    sources = profile["sources"]
    check(nonempty(profile["name"]) and nonempty(profile["scope"]), "missing product scope")
    check(profile["limitations"] and all(map(nonempty, profile["limitations"])), "missing limitations")
    check(sources and profile["workflows"], "missing sources or workflows")
    counts = Counter(product_profiles=1)
    workflow_ids = set()
    used_sources = set()
    for source_id, source in sources.items():
        basis = source["basis"]
        revision = source["revision"]
        url = urlsplit(source.get("url", ""))
        check(basis in {"implementation", "test", "design", "owner-requirement", "recommended"}
              and nonempty(source["description"]), f"invalid evidence for {source_id}")
        if basis == "recommended":
            check(url.scheme == "https" and bool(url.netloc), f"missing primary guidance for {source_id}")
        if revision is None:
            check(basis == "owner-requirement" or (basis in {"design", "recommended"} and url.scheme == "https" and url.netloc),
                  f"missing source revision for {source_id}")
        else:
            check(re.fullmatch(r"[a-f0-9]{40}", revision), f"invalid revision for {source_id}")

    for workflow in profile["workflows"]:
        name = workflow["id"]
        check(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) and name not in workflow_ids,
              f"invalid or duplicate workflow {name}")
        workflow_ids.add(name)
        check(nonempty(workflow["title"]) and nonempty(workflow["initial"]), f"missing title or start for {name}")
        outcomes = set(workflow["outcomes"])
        actions = {}
        for step in workflow["steps"]:
            action = step["action"]
            check(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", action) and action not in actions,
                  f"invalid or duplicate action {name}/{action}")
            check(all(nonempty(step[k]) for k in ("role", "checks", "to"))
                  and isinstance(step["from"], list) and step["from"] and all(map(nonempty, step["from"]))
                  and len(set(step["from"])) == len(step["from"]), f"missing transition detail for {name}/{action}")
            check(step["sources"] and set(step["sources"]) <= sources.keys(), f"missing evidence for {name}/{action}")
            if "evidence_status" in step:
                check(step["evidence_status"] in {"observed", "proposed"}, f"invalid evidence status for {name}/{action}")
                if step["evidence_status"] == "observed":
                    check(any(sources[s]["basis"] in {"implementation", "test"} for s in step["sources"]),
                          f"observed step lacks application evidence for {name}/{action}")
            used_sources.update(step["sources"])
            actions[action] = step
        check(actions and outcomes and len(outcomes) == len(workflow["outcomes"]), f"missing or duplicate outcomes in {name}")
        visited = set()
        reached = set()
        titles = set()
        for case in workflow["scenarios"]:
            check(nonempty(case["title"]) and case["title"] not in titles and case["actions"],
                  f"invalid scenario in {name}")
            titles.add(case["title"])
            state = workflow["initial"]
            for action in case["actions"]:
                check(action in actions and state in actions[action]["from"],
                      f"{name}/{case['title']} cannot apply {action} in {state}")
                visited.add((state, action))
                state = actions[action]["to"]
            check(state == case["outcome"] and state in outcomes, f"unexpected outcome in {name}/{case['title']}")
            reached.add(state)
        edges = {(state, action) for action, step in actions.items() for state in step["from"]}
        check(visited == edges, f"unexercised transitions in {name}: {sorted(edges - visited)}")
        check(reached == outcomes, f"unexercised outcomes in {name}: {sorted(outcomes - reached)}")
        counts.update(product_workflows=1, product_transitions=len(edges), product_scenarios=len(titles))
    findings = set()
    for finding in profile.get("audit_findings", []):
        finding_id = finding["id"]
        check(nonempty(finding_id) and finding_id not in findings, f"invalid finding {finding_id}")
        findings.add(finding_id)
        check(finding["status"] in {"source-gap", "cross-system-evidence-gap"}, f"invalid finding status for {finding_id}")
        check(all(nonempty(finding[field]) for field in ("observed", "consequence", "recommended_workflow",
                                                          "verification", "migration")), f"incomplete finding {finding_id}")
        check(finding["sources"] and set(finding["sources"]) <= sources.keys(), f"missing finding evidence {finding_id}")
        used_sources.update(finding["sources"])
    check(used_sources == sources.keys(), f"unused source declarations: {sorted(sources.keys() - used_sources)}")
    return counts
