"""Compare a consultation desk's first page and reported counts with an independent synthetic census."""
import argparse
import json
import sys


class EvidenceError(ValueError):
    """A reliable comparison needs more or better source evidence."""


def require(condition, reason):
    if not condition:
        raise EvidenceError(reason)


def text(record, field):
    value = record.get(field)
    require(isinstance(value, str) and value.strip(), f"missing or invalid {field}")
    return value


def flag(record, field):
    value = record.get(field)
    require(type(value) is bool, f"missing or invalid {field}")
    return value


def count(record, field):
    value = record.get(field)
    require(type(value) is int and value >= 0, f"missing or invalid {field}")
    return value


def categories(value, field):
    require(isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value),
            f"missing or invalid {field}")
    require(len(set(value)) == len(value), f"duplicate {field}")
    return set(value)


def compare_summary(definition, observed, eligible_rows, displayed):
    require(isinstance(definition, dict) and isinstance(observed, dict),
            "need both the independent summary definition and captured desk counts")
    scope = definition.get("scope")
    require(scope in ("eligible_queue", "displayed_page"), "undefined summary scope")
    declared = categories(definition.get("categories"), "summary categories")
    require("total" not in declared, "total is reserved for the overall count")
    require(set(observed) == declared | {"total"}, "summary fields differ from the independent definition")
    selected = eligible_rows if scope == "eligible_queue" else [item for item in displayed if item in eligible_rows]
    expected = {key: 0 for key in sorted(declared)}
    expected["total"] = len(selected)
    for item in selected:
        membership = categories(eligible_rows[item].get("summary_categories"), "entry summary categories")
        require(membership <= declared, "entry has an undefined summary category")
        for key in membership:
            expected[key] += 1
    return [f"summary {key}: expected {value}, observed {observed[key]}"
            for key, value in expected.items() if count(observed, key) != value]


def review(snapshot):
    require(isinstance(snapshot, dict) and snapshot.get("synthetic") is True, "requires a synthetic fixture")
    census, view = snapshot.get("census"), snapshot.get("view")
    for feed in (census, view):
        require(isinstance(feed, dict) and feed.get("complete") is True, "incomplete source or receiving page")
        for field in ("build", "snapshot", "facility", "point", "reader", "evidence"):
            text(feed, field)
    for field in ("build", "snapshot", "facility", "point", "reader"):
        require(census[field] == view[field], f"source and page differ on {field}")
    text(census, "policy")
    require(census["evidence"] != view["evidence"], "need separate source and receiving evidence")
    limit = count(view, "limit")
    require(limit > 0, "first-page limit must be positive")
    require(view.get("first_page") is True, "requires the first displayed page")
    rows, displayed = census.get("entries"), view.get("entry_ids")
    require(isinstance(rows, list) and isinstance(displayed, list), "missing source entries or displayed IDs")
    require(all(isinstance(item, str) and item.strip() for item in displayed), "invalid displayed ID")
    truncated = flag(view, "truncated") if "truncated" in view else None
    displayed_hidden = count(view, "hidden") if "hidden" in view else None

    seen, eligible, eligible_rows = set(), {}, {}
    hidden = 0
    for row in rows:
        require(isinstance(row, dict), "invalid source entry")
        item = text(row, "id")
        require(item not in seen, "ambiguous source entry identifiers")
        seen.add(item)
        facility, point, live = text(row, "facility"), text(row, "point"), flag(row, "live")
        if (facility, point) != (census["facility"], census["point"]) or not live:
            continue
        in_scope, approved = flag(row, "in_scope"), flag(row, "disclosure_allowed")
        if not (in_scope and approved):
            hidden += 1
            continue
        # The auditor derives these keys from the facility's own policy and arrival record.
        # Equal keys are genuine ties. Any tied entry may occupy the last position.
        eligible[item] = (count(row, "priority_group"), count(row, "arrival_sequence"))
        eligible_rows[item] = row

    expected_keys = sorted(eligible.values())[:limit]
    reasons = []
    if len(set(displayed)) != len(displayed):
        reasons.append("duplicate displayed entry")
    if any(item not in eligible for item in displayed):
        reasons.append("displayed entry outside the eligible queue")
    if len(displayed) != len(expected_keys):
        reasons.append("eligible first-page count differs")
    if all(item in eligible for item in displayed) and [eligible[item] for item in displayed] != expected_keys:
        reasons.append("first page omits or misorders eligible priority or arrival")
    if truncated is not None and truncated != (len(eligible) > limit):
        reasons.append("incorrect truncation indicator")
    if displayed_hidden is not None and displayed_hidden != hidden:
        reasons.append("incorrect hidden count")
    checked_summary = "summary_definition" in census or "summary" in view
    summary_error = None
    if checked_summary:
        try:
            reasons.extend(compare_summary(census.get("summary_definition"), view.get("summary"),
                                           eligible_rows, displayed))
        except EvidenceError as exc:
            if not reasons:
                raise
            checked_summary = False
            summary_error = str(exc)
    report = {"verdict": "fail" if reasons else "pass", "eligible": len(eligible),
            "expected_page_size": len(expected_keys), "observed_page_size": len(displayed),
            "checked_truncation": truncated is not None, "checked_hidden": displayed_hidden is not None,
            "checked_summary": checked_summary, "findings": reasons}
    if summary_error:
        report["inconclusive_summary"] = summary_error
    return report


def example():
    common = {"build": "synthetic-build", "snapshot": "frozen-visit-queue-1", "facility": "A",
              "point": "room-1", "reader": "reader-1", "complete": True}
    def row(item, group, arrival, disclosure=True):
        return {"id": item, "facility": "A", "point": "room-1", "live": True, "in_scope": True,
                "disclosure_allowed": disclosure, "priority_group": group, "arrival_sequence": arrival}
    return {"synthetic": True,
            "census": {**common, "evidence": "synthetic-source-export", "policy": "test-policy-v1",
                       "entries": [row("early", 2, 1), row("later-priority", 1, 2), row("restricted", 0, 3, False)]},
            "view": {**common, "evidence": "synthetic-screen-export", "limit": 1, "first_page": True,
                     "entry_ids": ["early"], "truncated": True, "hidden": 1}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--example", action="store_true", help="print an intentionally faulty synthetic example")
    inputs.add_argument("--input", metavar="JSON", help="snapshot file, or - for standard input")
    args = parser.parse_args()
    if args.example:
        print(json.dumps(example(), indent=2))
        return 0
    try:
        if args.input == "-":
            snapshot = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as source:
                snapshot = json.load(source)
        report = review(snapshot)
    except (EvidenceError, ValueError, OSError) as exc:
        print(json.dumps({"verdict": "inconclusive", "reason": str(exc)}))
        return 2
    print(json.dumps(report))
    return 0 if report["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
