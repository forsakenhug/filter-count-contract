"""Check row conservation in snapshots from a filter-only parser."""
import argparse
import json
from pathlib import Path
import sys


def count(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def audit(document):
    if not isinstance(document, dict) or not isinstance(document.get("cases"), list) or not document["cases"]:
        raise ValueError("expected an object containing a nonempty cases array")
    findings = []
    seen = set()
    for case in document["cases"]:
        if not isinstance(case, dict) or not isinstance(case.get("id"), str) or not case["id"] or case["id"] in seen:
            raise ValueError("each case needs a distinct, nonempty string id")
        name = case["id"]
        seen.add(name)
        before = count(case.get("input_rows"), f"{name}.input_rows")
        result = case.get("result")
        if not isinstance(result, dict) or not isinstance(result.get("asm"), list):
            raise ValueError(f"{name}.result.asm must be an array of emitted rows")
        reported = result.get("filteredCount")
        if type(reported) is not int:
            raise ValueError(f"{name}.result.filteredCount must be an integer")
        after = len(result["asm"])
        expected = before - after
        if expected < 0 or reported != expected:
            findings.append({
                "id": name,
                "input_rows": before,
                "output_rows": after,
                "expected_filtered": expected if expected >= 0 else None,
                "reported_filtered": reported,
                "reason": "output-expands-input" if expected < 0 else "count-mismatch",
            })
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.snapshot.read_text(encoding="utf-8"))
        findings = audit(data)
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps(findings, indent=2))
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
