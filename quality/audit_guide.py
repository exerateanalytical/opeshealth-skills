"""Publish the portable workflow audit contract and validate an audit report."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

TEXT = {"type": "string", "pattern": r"\S"}
RUN_EVIDENCE = ("executed-test", "archived-test", "observed-operation")
OBSERVED_EVIDENCE = (*RUN_EVIDENCE, "source-inspection")
POLICY_CHANGES = ("clinical", "financial", "privacy", "other")
UNIDENTIFIED = ("unknown", "unknown build", "unknown revision", "unknown product", "not known", "unknown sha",
                "unidentified", "unspecified", "unavailable", "unverified", "not available", "not supplied",
                "not provided", "not recorded", "not specified", "not verified", "placeholder", "tbd", "tbc",
                "n/a", "na", "none", "null")


def identity_schema(extra_markers=()):
    """Use portable, case-insensitive JSON Schema expressions for common placeholder values."""
    markers = []
    for label in (*UNIDENTIFIED, *extra_markers):
        markers.append("".join(f"[{c.lower()}{c.upper()}]" if c.isalpha()
                               else r"[\s_-]+" if c == " " else re.escape(c) for c in label))
    markers.extend([r"<[^>]*>", r"[?.-]+"])
    return {**TEXT, "not": {"pattern": r"^\s*(?:" + "|".join(markers) + r")\s*$"}}


def record(properties, *, optional=()):
    return {
        "type": "object",
        "properties": properties,
        "required": [key for key in properties if key not in optional],
        "additionalProperties": False,
    }


def fields(*names):
    return {name: TEXT for name in names}


def items(schema, minimum=1):
    return {"type": "array", "minItems": minimum, "items": schema}


def one_of(*values):
    return {"type": "string", "enum": list(values)}


def when_status(statuses, required):
    return {
        "if": {"properties": {"status": one_of(*statuses)}, "required": ["status"]},
        "then": {"required": required},
    }


def audit_schema():
    identity = {name: {"anyOf": [{"$ref": f"#/$defs/{name}"}, {"type": "null"}]}
                for name in ("product", "revision")}
    basis = record({
        "kind": one_of("standard", "policy", "contract", "design"),
        **fields("name", "version", "locator", "applicability"),
    })
    evidence = record({
        "kind": one_of(*OBSERVED_EVIDENCE, "design", "missing"),
        **identity, **fields("locator", "observation"),
        "id": TEXT,
        "execution": record({
            **fields("test_id", "case_ref"),
            "result": one_of("fail", "pass", "inconclusive"),
        }),
    }, optional={"id", "execution"})
    evidence["dependentSchemas"] = {"execution": {"properties": {"kind": one_of(*RUN_EVIDENCE)}}}
    repair = record({
        "owner": TEXT,
        "policy_change": one_of("none", *POLICY_CHANGES),
        "steps": items(record(fields("from", "actor", "action", "guard", "to", "effect"))),
        "exceptions": items(record(fields("condition", "owner", "outcome"))),
        "acceptance": items(record(fields("given", "when", "then", "evidence_to_collect"))),
        "rollout": TEXT,
    })

    verification = record({
        **fields("before", "after", "residual_risk"),
        "approval": record({
            **fields("authority", "version", "locator", "product", "scope"),
            "policy_change": one_of(*POLICY_CHANGES),
            "decision": {"const": "approved"},
        }),
    }, optional={"approval"})
    check = record({
        **fields("id", "workflow", "expected", "observed"),
        "status": one_of("confirmed-defect", "proposed-improvement", "evidence-gap", "pass",
                         "not-applicable", "verified-fix"),
        "severity": one_of("critical", "high", "moderate", "low", "unassessed"),
        "impact": TEXT,
        "confidence": record({"level": one_of("high", "moderate", "low"), "reason": TEXT}),
        "basis": items(basis),
        "evidence": items(evidence),
        "repair": repair,
        "next_evidence": TEXT,
        "verification": verification,
    }, optional={"severity", "impact", "confidence", "repair", "next_evidence", "verification"})
    check["allOf"] = [
        when_status(["confirmed-defect", "proposed-improvement", "verified-fix"], ["severity", "impact", "repair"]),
        when_status(["evidence-gap"], ["next_evidence"]),
        when_status(["verified-fix"], ["verification"]),
        {
            "if": {"properties": {"status": one_of("confirmed-defect", "verified-fix")}, "required": ["status"]},
            "then": {"properties": {"basis": {"contains": {
                "properties": {"kind": one_of("standard", "policy", "contract")}, "required": ["kind"],
            }}}},
        },
        {
            "if": {"required": ["verification"]},
            "then": {"properties": {"status": {"const": "verified-fix"}}},
        },
        {
            "if": {
                "properties": {
                    "status": {"const": "verified-fix"},
                    "repair": {"properties": {"policy_change": {"not": {"const": "none"}}}},
                },
                "required": ["status", "repair"],
            },
            "then": {"properties": {"verification": {"required": ["approval"]}}},
        },
    ]
    known = {name: {"type": "string"} for name in identity}
    passing = {"properties": {**known, "kind": one_of(*RUN_EVIDENCE),
                              "execution": {"properties": {"result": {"const": "pass"}}}},
               "required": ["kind", "execution"]}
    failing = {"properties": {**known, "kind": one_of(*RUN_EVIDENCE),
                              "execution": {"properties": {"result": {"const": "fail"}}}},
               "required": ["kind", "execution"]}
    observed = {"anyOf": [{"properties": {**known, "kind": {"const": "source-inspection"}}, "required": ["kind"]}, failing]}
    for status, witness in (("pass", passing), ("confirmed-defect", observed), ("verified-fix", passing),
                            ("verified-fix", failing)):
        check["allOf"].append({
            "if": {"properties": {"status": {"const": status}}, "required": ["status"]},
            "then": {"properties": {"evidence": {"contains": witness}}},
        })
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$defs": {"product": identity_schema(),
                  "revision": identity_schema(("latest", "current", "head", "main", "master", "pending", "branch"))},
        "title": "OPES target workflow audit report",
        **record({
            "schema_version": {"const": "1.0"},
            "target": record({**identity, **fields("environment", "scope")}),
            "checks": items(check),
            "coverage_limits": items(TEXT, minimum=0),
        }),
        "allOf": [{
            "if": {"properties": {"target": {"anyOf": [
                {"properties": {field: {"type": "null"}}} for field in identity
            ]}}},
            "then": {"properties": {"checks": {"items": {"properties": {
                "status": one_of("evidence-gap", "proposed-improvement"),
            }}}}},
        }],
    }


def audit_files():
    guide = Path(__file__).with_name("audit_workflow.md").read_text(encoding="utf-8")
    return {
        "references/audit-workflow.md": guide,
        "references/audit-report.schema.json": json.dumps(audit_schema(), indent=2, ensure_ascii=False) + "\n",
    }


def validate_report(report):
    """Require build-matched evidence for each conclusion that claims target behavior."""
    from jsonschema import Draft202012Validator

    error = next(Draft202012Validator(audit_schema()).iter_errors(report), None)
    if error is not None:
        raise ValueError(f"{error.json_path}: {error.message}")
    seen = set()
    target = report["target"]
    for check in report["checks"]:
        check_id = check["id"]
        if check_id in seen:
            raise ValueError(f"{check_id}: duplicate check ID")
        seen.add(check_id)
        status = check["status"]
        indexed = {}
        for evidence in check["evidence"]:
            if "id" in evidence:
                if evidence["id"] in indexed:
                    raise ValueError(f"{check_id}: duplicate evidence ID {evidence['id']}")
                indexed[evidence["id"]] = evidence
        target_evidence = [e for e in check["evidence"] if e["product"] == target["product"]
                           and e["revision"] == target["revision"]]
        if status == "confirmed-defect":
            if not any(e["kind"] == "source-inspection" or e.get("execution", {}).get("result") == "fail"
                       for e in target_evidence):
                raise ValueError(f"{check_id}: confirmed-defect needs matching evidence for the target product and revision")
        if status == "pass" and not any(e.get("execution", {}).get("result") == "pass" for e in target_evidence):
            raise ValueError(f"{check_id}: pass needs a passing case on the target product and revision")
        if status == "verified-fix":
            closure = check["verification"]
            before = indexed.get(closure["before"])
            after = indexed.get(closure["after"])
            if before is None or after is None:
                raise ValueError(f"{check_id}: before and after must identify this check's evidence entries")
            if before["product"] != target["product"] or after["product"] != target["product"]:
                raise ValueError(f"{check_id}: both runs must concern the target product")
            pre = before.get("execution", {})
            post = after.get("execution", {})
            if pre.get("result") != "fail" or post.get("result") != "pass":
                raise ValueError(f"{check_id}: the cited regression must fail before and pass after")
            if pre["test_id"] != post["test_id"] or pre["case_ref"] != post["case_ref"]:
                raise ValueError(f"{check_id}: before and after must exercise the same named regression and case")
            if before["revision"] is None or after["revision"] != target["revision"] or before["revision"] == after["revision"]:
                raise ValueError(f"{check_id}: record the original and repaired builds, with the target as the repaired build")
            if before["locator"] == after["locator"]:
                raise ValueError(f"{check_id}: identify each distinct run or section within a combined report")
            approval = closure.get("approval")
            if approval and (approval["product"] != target["product"] or
                             approval["policy_change"] != check["repair"]["policy_change"]):
                raise ValueError(f"{check_id}: approval attribution must match the product and policy category")
    return Counter(check["status"] for check in report["checks"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Path to a JSON audit report")
    args = parser.parse_args(argv)
    try:
        counts = validate_report(json.loads(args.report.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Invalid audit report: {error}\n")
    print(f"Report structure and declared evidence links are consistent for {sum(counts.values())} checks.")
    print("Artifact contents, approvals and deployment behavior require independent verification.")
    for status, count in sorted(counts.items()):
        print(f"{status}: {count}")


if __name__ == "__main__":
    main()
