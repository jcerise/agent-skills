#!/usr/bin/env python3
import json
import re
import sys
from collections import Counter
from pathlib import Path

PRIORITIES = {"P0", "P1", "P2", "P3"}
SEVERITIES = {"Critical", "High", "Medium", "Low", "Informational"}
EXPLOITABILITY = {"High", "Medium", "Low", "Unknown"}
CONFIDENCE = {"Confirmed", "Likely", "Unverified"}


def validate(path):
    errors = []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [str(exc)]

    findings = data.get("findings")
    if not isinstance(findings, list):
        return ["findings must be an array"]

    ids = []
    for index, finding in enumerate(findings):
        label = finding.get("id", f"findings[{index}]") if isinstance(finding, dict) else f"findings[{index}]"
        if not isinstance(finding, dict):
            errors.append(f"{label}: must be an object")
            continue
        ids.append(finding.get("id"))
        for field, allowed in (("priority", PRIORITIES), ("severity", SEVERITIES), ("exploitability", EXPLOITABILITY), ("confidence", CONFIDENCE)):
            if finding.get(field) not in allowed:
                errors.append(f"{label}: invalid {field}")
        for field in ("description", "impact"):
            if not isinstance(finding.get(field), str) or not finding[field].strip():
                errors.append(f"{label}: {field} must be nonempty")
        for field in ("locations", "evidence", "remediation", "validation"):
            if not isinstance(finding.get(field), list) or not finding[field]:
                errors.append(f"{label}: {field} must be a nonempty array")
        serialized = json.dumps(finding)
        if "[REDACTED:" in serialized and not re.search(r"\[REDACTED:[A-Za-z0-9_. -]+\]", serialized):
            errors.append(f"{label}: malformed redaction marker")

    if len(ids) != len(set(ids)):
        errors.append("finding IDs must be unique")

    summary = data.get("summary", {})
    if summary.get("total") != len(findings):
        errors.append("summary.total does not match findings length")
    for field, key in (("by_priority", "priority"), ("by_severity", "severity")):
        expected = Counter(f.get(key) for f in findings if isinstance(f, dict))
        actual = summary.get(field, {})
        if any(actual.get(value, 0) != expected.get(value, 0) for value in (PRIORITIES if key == "priority" else SEVERITIES)):
            errors.append(f"summary.{field} does not match findings")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: validate_findings.py findings.json", file=sys.stderr)
        sys.exit(2)
    problems = validate(sys.argv[1])
    for problem in problems:
        print(problem, file=sys.stderr)
    sys.exit(bool(problems))
