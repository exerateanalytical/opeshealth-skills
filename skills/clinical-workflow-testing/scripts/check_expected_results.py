"""Check one expected diagnostic result per synthetic order-item from a target replay."""
import argparse
import json
import re
import sys
from datetime import datetime


class EvidenceError(ValueError):
    """The available evidence cannot answer this check."""


def require(condition, message):
    if not condition:
        raise EvidenceError(message)


def timestamp(value):
    # fromisoformat normalizes malformed offsets such as +00:80 to +01:20.
    pattern = (r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}"
               r"(?::[0-9]{2}(?:\.[0-9]{1,6}0*)?)?(?:Z|[+-](?:[01][0-9]|2[0-3]):?[0-5][0-9])")
    require(isinstance(value, str) and re.fullmatch(pattern, value),
            "expected an ISO timestamp with a valid UTC offset and at most microsecond precision")
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise EvidenceError("invalid timestamp") from error
    return instant


def required_text(row, field, *, allow_null=False):
    require(field in row, f"missing {field}")
    value = row[field]
    if allow_null and value is None:
        return None
    require(isinstance(value, str) and value.strip(), f"missing {field}")
    return value


def review(snapshot, *, require_assignment=False):
    """Use complete, same-revision extracts from one controlled test cohort."""
    require(isinstance(snapshot, dict), "expected a snapshot object")
    require(snapshot.get("synthetic") is True, "requires a synthetic target replay")
    required_text(snapshot, "revision")
    required_text(snapshot, "policy")
    as_of = timestamp(snapshot.get("as_of"))
    keys = ("facility", "patient", "item")
    feeds = ("expected", "reports", "cancellations", "worklist")
    for name in feeds:
        require(isinstance(snapshot.get(name), list), f"missing {name} feed")
        require(isinstance(snapshot.get("complete"), dict) and snapshot["complete"].get(name) is True,
                f"{name} feed completeness unverified")
    require(snapshot["expected"], "empty expected-order cohort")

    def identity(row):
        require(isinstance(row, dict), "invalid feed row")
        return tuple(required_text(row, key) for key in keys)

    due = {}
    assignments = {}
    for row in snapshot["expected"]:
        key = identity(row)
        require(key not in due, "duplicate expected order item")
        placed = timestamp(row.get("ordered_at"))
        deadline = timestamp(row.get("due"))
        require(placed <= as_of and placed <= deadline, "invalid order dates")
        due[key] = (placed, deadline)
        if "responsible_owner" in row or "responsible_since" in row:
            owner = required_text(row, "responsible_owner")
            accepted_at = timestamp(row.get("responsible_since"))
            require(placed <= accepted_at <= as_of, "assignment outside order interval")
            assignments[key] = (owner, accepted_at)

    final, cancelled, owned = set(), set(), set()
    worklist_items = set()
    for feed in feeds[1:]:
        for row in snapshot[feed]:
            key = identity(row)
            require(key in due, "feed contains an item outside the declared cohort")
            observed = timestamp(row.get("at"))
            require(due[key][0] <= observed <= as_of, "feed row outside snapshot interval")
            required_text(row, "evidence")
            if feed == "reports":
                require(row.get("status") in ("preliminary", "final"), "unknown report status")
                if row["status"] == "final":
                    final.add(key)
            elif feed == "cancellations":
                required_text(row, "authorized_by")
                required_text(row, "reason")
                require(key not in final, "final report and active cancellation for the same order item")
                cancelled.add(key)
            else:
                require(key not in worklist_items, "multiple current worklist rows for the same order item")
                worklist_items.add(key)
                owner = required_text(row, "owner", allow_null=True)
                receipt = required_text(row, "queue_receipt", allow_null=True)
                next_review = required_text(row, "next_review", allow_null=True)
                review_by = timestamp(next_review) if next_review else None
                assignment = assignments.get(key)
                matches_assignment = assignment is None or (owner == assignment[0] and observed >= assignment[1])
                if owner and receipt and review_by and review_by > as_of and matches_assignment:
                    owned.add(key)

    items = []
    for key, (_, deadline) in sorted(due.items()):
        if key in final or key in cancelled:
            status = "final-result-or-authorized-cancellation"
        elif deadline > as_of:
            status = "within-expected-window"
        else:
            require(not require_assignment or key in assignments,
                    "missing independent owner and effective time for an overdue item")
            status = "overdue-tracked" if key in owned else "overdue-unowned-or-stale"
        items.append({**dict(zip(keys, key)), "status": status})
    failures = sum(item["status"] == "overdue-unowned-or-stale" for item in items)
    exercised = any(item["status"].startswith("overdue-") for item in items)
    verdict = "fail" if failures else ("pass" if exercised else "inconclusive")
    return {"verdict": verdict, "revision": snapshot["revision"], "items": items,
            "overdue_without_current_followup": failures, "overdue_case_exercised": exercised}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="synthetic evidence JSON or - for standard input")
    parser.add_argument("--require-assignment", action="store_true",
                        help="verify each overdue item's owner against an independent accepted assignment")
    args = parser.parse_args()
    try:
        if args.snapshot == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.snapshot, encoding="utf-8") as handle:
                data = json.load(handle)
        report = review(data, require_assignment=args.require_assignment)
    except (OSError, ValueError) as error:
        report = {"verdict": "inconclusive", "reason": str(error)}
    print(json.dumps(report, indent=2))
    return {"pass": 0, "fail": 1, "inconclusive": 2}[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
