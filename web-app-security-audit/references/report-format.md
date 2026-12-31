# Audit report format

Create HTML, Markdown, and JSON files unless the user explicitly requests another location or format. Use ISO 8601 timestamps and stable IDs such as `WASA-001`.

## `report.html`

Generate from the completed `findings.json`:

```bash
python scripts/render_report.py security-audit/findings.json security-audit/report.html
```

Run the command using the path to this skill's script when the audit working directory differs from the skill directory. The renderer validates the JSON, escapes report content, and produces a self-contained responsive/printable document with summary counts, priority and severity badges, detailed findings, remediation, validation, third-party notes, and limitations. It loads no external assets and requires no JavaScript. Do not embed raw JSON as the primary presentation.

## `report.md`

```markdown
# Web Application Security Audit

## Executive summary
Brief application description, overall risk, and the most important actions.

## Scope and authorization
- Repository/application and commit or version, when available
- Local runtime origins tested
- Assessment date and duration
- Permissions granted and checks declined
- Explicit exclusions

## Methodology
Offline, local runtime, and optional read-only internet checks actually performed.

## Findings by priority
Table with ID, priority, severity, exploitability, confidence, title, and location.

## Detailed findings
### WASA-001: <title>
- Priority / Severity / Exploitability / Confidence
- Affected locations or routes
- Description and realistic impact
- Evidence, with secrets and sensitive data redacted
- Remediation steps
- Validation steps
- References or advisory identifiers, when known

## Third-party and domain attack surface
Inventory, observations, unanswered ownership questions, and checks not assessed.

## Remediation roadmap
Immediate, short-term, and longer-term actions ordered by priority and effort.

## Limitations and coverage gaps
Unavailable dependencies, declined checks, unauthenticated coverage, untested roles, and uncertainty.
```

If there are no findings, say **No findings within the assessed scope**, not that the application is secure. Preserve the same sections and list coverage gaps.

## `findings.json`

Use this top-level shape:

```json
{
  "schema_version": "1.0",
  "audit": {
    "title": "Web Application Security Audit",
    "target": "local application identifier",
    "started_at": "2026-01-01T00:00:00Z",
    "completed_at": "2026-01-01T00:00:00Z",
    "permissions": {
      "offline": true,
      "non_destructive_local": false,
      "fuzzing_injection_local": false,
      "internet_checks": []
    },
    "scope": [],
    "exclusions": [],
    "limitations": []
  },
  "summary": {
    "total": 0,
    "by_priority": {"P0": 0, "P1": 0, "P2": 0, "P3": 0},
    "by_severity": {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}
  },
  "third_party_attack_surface": [],
  "findings": []
}
```

A permission value of `false` means only that the check was not authorized and performed; it does not distinguish **not requested** from **declined**. Record that distinction in the scope or limitations, including a brief reason when higher-risk testing was not requested. The HTML renderer labels false permission flags **Not authorized; not performed**.

Each finding must use:

```json
{
  "id": "WASA-001",
  "title": "Concise root-cause title",
  "priority": "P1",
  "severity": "High",
  "exploitability": "Medium",
  "confidence": "Likely",
  "status": "open",
  "categories": ["OWASP A03:2021 Injection"],
  "locations": ["src/example.js:10-20"],
  "description": "What is wrong and why it matters.",
  "impact": "Realistic impact with prerequisites.",
  "evidence": ["Redacted, verifiable observation."],
  "remediation": ["Ordered remediation step."],
  "validation": ["How to verify the fix safely."],
  "references": ["CVE-YYYY-NNNN or a known source, if supported"]
}
```

Use only the enumerated rating values. `summary.total` must equal the number of findings and each count must match the findings array. Every finding requires nonempty description, impact, evidence, remediation, and validation. Empty findings arrays are valid when nothing was identified. Do not add raw secrets to metadata or other fields.
