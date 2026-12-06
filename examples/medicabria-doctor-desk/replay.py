"""Recheck two captured React views against a frozen, synthetic SQL census."""
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from quality.consultation_queue import review


def snapshot(build, desk):
    with (HERE / "synthetic-census.csv").open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    # The desk's documented FIFO tie breaker is its stable item identifier.
    ordered = sorted(rows, key=lambda row: (int(row["arrival"]), row["id"]))
    classifications = {"routine": [], "stat": ["immediate"], "urgent": ["urgent"]}
    entries = [{"id": row["id"], "facility": row["tenant_id"] + "/" + row["facility_id"],
                "point": row["queue"], "live": row["status"] == "open",
                "in_scope": True, "disclosure_allowed": True, "priority_group": 0,
                "arrival_sequence": position, "summary_categories": classifications[row["priority"]]}
               for position, row in enumerate(ordered)]
    common = {"build": build, "reader": "qa-doctor", "snapshot": "frozen-synthetic-1",
              "facility": "q-a/q-site-a", "point": "doctor", "complete": True}
    return {"synthetic": True,
            "census": {**common, "evidence": "independent database census", "policy": "FIFO then item ID",
                       "entries": entries, "summary_definition": {"scope": "eligible_queue",
                                                                  "categories": ["immediate", "urgent"]}},
            "view": {**common, "evidence": "Chromium doctor desk over loopback HTTP", "first_page": True,
                     "limit": 20, "entry_ids": desk["ids"], "truncated": desk["last_page"] > 1,
                     "summary": {"total": int(desk["stats"]["Waiting"]), "immediate": int(desk["stats"]["Immediate"]),
                                 "urgent": int(desk["stats"]["Urgent"])}}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", choices=["baseline", "candidate"])
    parser.add_argument("--export", action="store_true", help="print a snapshot for the installed standalone checker")
    args = parser.parse_args()
    desk = json.loads((HERE / (args.capture + "-desk.json")).read_text())
    revisions = json.loads((HERE / "revisions.json").read_text())
    evidence = snapshot(revisions[args.capture], desk)
    report = evidence if args.export else review(evidence)
    print(json.dumps(report, indent=2))
    sys.exit(0 if args.export or report["verdict"] == "pass" else 1)
