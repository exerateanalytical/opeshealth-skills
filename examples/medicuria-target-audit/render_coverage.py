"""Render the pinned application case register for clinical workflow reviewers."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[1] / "skills/clinical-workflow-testing/references"
LABELS = {
    "verified": "Verified",
    "partial": "Partial",
    "subcheck_failed": "Failed subcheck",
    "not_replayed": "Awaiting replay",
}


def render(register):
    grouped = defaultdict(list)
    for case in register["cases"]:
        grouped[case["pathway"]].append(case)
    titles = {}
    for name in sorted({case["collection"] for case in register["cases"]}):
        collection = json.loads((REFERENCE / name).read_text(encoding="utf-8"))
        titles.update({p["id"]: p["title"] for p in collection["pathways"]})
    totals = Counter(case["disposition"] for case in register["cases"])
    lines = [
        "# MEDICURIA clinical workflow audit by pathway", "",
        f"Application revision `{register['base_revision']}`. The {len(register['cases'])} cases below cover "
        f"{len(grouped)} reference pathways. Each case describes the synthetic setup, the action, its expected outcome "
        "and the evidence available on this application revision. Later draft repairs have separate results.", "",
        "| Pathway | Verified | Partial | Failed subcheck | Awaiting replay |",
        "|---|---:|---:|---:|---:|",
    ]
    for identifier, cases in grouped.items():
        counts = Counter(case["disposition"] for case in cases)
        numbers = " | ".join(str(counts[key]) for key in LABELS)
        lines.append(f"| [{titles[identifier]}](#{identifier}) | {numbers} |")
    lines.extend(["| **All pathways** | " + " | ".join(str(totals[key]) for key in LABELS) + " |", "",
                  "Verified denotes a complete replay of the stated synthetic case at its recorded boundary. "
                  "Partial denotes observed component behavior. A failed subcheck records a specific discrepancy. "
                  "Awaiting replay identifies cases for which the target scenario still needs execution. "
                  "The source register lists the evidence artifacts and proposed clinical reviewers. "
                  "[Next evidence for the cases awaiting replay](remaining-evidence.md) · "
                  "[Machine-readable register](clinical-acceptance-register.json) · [Application repairs and reproduction instructions](README.md)", ""])
    for identifier, cases in grouped.items():
        lines.extend([f'<a id="{identifier}"></a>', "", f"## {titles[identifier]}", ""])
        for case in sorted(cases, key=lambda item: item["ordinal"]):
            lines.extend([f"**Case {case['ordinal']} · {LABELS[case['disposition']]}**", "",
                          f"{case['given']} {case['when']}", "",
                          f"**Expected outcome.** {case['then']}", "",
                          f"**Target evidence.** {case['boundary']}", ""])
    return "\n".join(lines)


def check_evidence_index(register):
    expected = Counter((item["pathway"], item["ordinal"]) for item in register["cases"]
                       if item["disposition"] == "not_replayed")
    index = (HERE / "remaining-evidence.md").read_text(encoding="utf-8")
    indexed = Counter()
    for line in index.splitlines():
        if line.startswith("| ["):
            match = re.match(r"\| \[[^\]]+\]\(coverage\.md#([a-z0-9-]+)\) \| ([0-9, ]+) \|", line)
            if not match:
                raise SystemExit(f"Unrecognized next-evidence index row: {line}")
            pathway, numbers = match.groups()
            indexed.update((pathway, int(number.strip())) for number in numbers.split(","))
    if indexed != expected:
        raise SystemExit(f"Next-evidence index differs. Missing {dict(expected - indexed)}, extra {dict(indexed - expected)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the committed Markdown against the case register")
    options = parser.parse_args()
    register = json.loads((HERE / "clinical-acceptance-register.json").read_text(encoding="utf-8"))
    report = render(register)
    target = HERE / "coverage.md"
    if options.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != report:
            raise SystemExit("Coverage report differs. Rerun render_coverage.py after changing the register.")
        check_evidence_index(register)
    else:
        target.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
