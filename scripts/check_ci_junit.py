"""Check exactly the expected pytest JUnit cases; write a safe count-only summary."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def evaluate(path: Path, expected: int) -> dict:
    root = ET.parse(path).getroot()
    cases = root.findall(".//testcase")
    counts = {"expected": expected, "reported": len(cases), "passed": 0,
              "failed": 0, "errors": 0, "skipped": 0}
    keys = [(case.get("classname"), case.get("name")) for case in cases]
    duplicate = len(set(keys)) != len(keys) or any(not a or not b for a,b in keys)
    for case in cases:
        error = case.find("error") is not None
        failure = case.find("failure") is not None
        skipped = case.find("skipped") is not None
        counts["errors"] += error
        counts["failed"] += failure
        counts["skipped"] += skipped
        counts["passed"] += not (error or failure or skipped)
    counts["identity_conflict"] = duplicate
    counts["complete"] = (not duplicate and len(cases) == expected
                          and counts["passed"] == expected)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("junit", type=Path)
    parser.add_argument("--expected", type=int, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    if args.expected < 1:
        parser.error("Expected count must be positive")
    try:
        counts = evaluate(args.junit, args.expected)
    except (OSError, ET.ParseError):
        counts = {"expected": args.expected, "complete": False,
                  "reason": "missing_or_invalid_junit"}
    out = json.dumps(counts, indent=2, sort_keys=True)
    args.summary.write_text(out + "\n", encoding="utf-8")
    print(out)
    return 0 if counts["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
