#!/usr/bin/env python3
import html
import json
import sys
from pathlib import Path

from validate_findings import validate


def esc(value):
    return html.escape(str(value), quote=True)


def items(values, ordered=False):
    if not values:
        return "<p class=\"muted\">None recorded.</p>"
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{esc(value)}</li>" for value in values) + f"</{tag}>"


def text_or_list(value):
    if isinstance(value, list):
        if all(isinstance(entry, str) for entry in value):
            return items(value)
        return "".join(render_record(entry) for entry in value)
    if isinstance(value, dict):
        return render_record(value)
    return f"<p>{esc(value)}</p>"


def render_record(record):
    if not isinstance(record, dict):
        return f"<p>{esc(record)}</p>"
    rows = []
    for key, value in record.items():
        label = key.replace("_", " ").title()
        if isinstance(value, list):
            rendered = text_or_list(value)
        elif isinstance(value, dict):
            rendered = render_record(value)
        else:
            rendered = esc(value)
        rows.append(f"<dt>{esc(label)}</dt><dd>{rendered}</dd>")
    return '<dl class="record">' + "".join(rows) + "</dl>"


def finding_html(finding):
    severity = esc(finding.get("severity", "Informational"))
    priority = esc(finding.get("priority", "P3"))
    confidence = esc(finding.get("confidence", "Unverified"))
    exploitability = esc(finding.get("exploitability", "Unknown"))
    sections = []
    for key, label, ordered in (
        ("description", "Description", False),
        ("impact", "Impact", False),
        ("evidence", "Evidence", False),
        ("remediation", "Remediation", True),
        ("validation", "Validation", True),
        ("references", "References", False),
    ):
        value = finding.get(key)
        if not value:
            continue
        content = esc(value) if isinstance(value, str) else items(value, ordered)
        sections.append(f"<section><h4>{label}</h4>{content}</section>")
    categories = finding.get("categories", [])
    category_html = f'<p class="categories">{esc(" · ".join(categories))}</p>' if categories else ""
    locations = items(finding.get("locations", []))
    return f"""
<article class="finding" id="{esc(finding.get('id', ''))}">
  <div class="finding-heading">
    <div><span class="eyebrow">{esc(finding.get('id', ''))}</span><h3>{esc(finding.get('title', 'Untitled finding'))}</h3></div>
    <span class="badge severity-{severity.lower()}">{severity}</span>
  </div>
  <div class="ratings"><span class="badge priority">{priority}</span><span>Exploitability: <strong>{exploitability}</strong></span><span>Confidence: <strong>{confidence}</strong></span></div>
  {category_html}
  <section><h4>Affected locations</h4>{locations}</section>
  {''.join(sections)}
</article>"""


def render(data):
    audit = data.get("audit", {})
    summary = data.get("summary", {})
    findings = data.get("findings", [])
    by_priority = summary.get("by_priority", {})
    by_severity = summary.get("by_severity", {})
    permissions = audit.get("permissions", {})
    permission_rows = []
    for key, value in permissions.items():
        if key == "internet_checks":
            rendered = ", ".join(value) if value else "None"
        else:
            rendered = "Granted" if value else "Not authorized; not performed"
        permission_rows.append(f"<dt>{esc(key.replace('_', ' ').title())}</dt><dd>{esc(rendered)}</dd>")
    priority_cards = "".join(f'<div class="count"><strong>{esc(by_priority.get(key, 0))}</strong><span>{key}</span></div>' for key in ("P0", "P1", "P2", "P3"))
    severity_cards = "".join(f'<div class="count"><strong>{esc(by_severity.get(key, 0))}</strong><span>{esc(key)}</span></div>' for key in ("Critical", "High", "Medium", "Low", "Informational"))
    if findings:
        table_rows = "".join(
            f'<tr><td><a href="#{esc(f.get("id", ""))}">{esc(f.get("id", ""))}</a></td><td>{esc(f.get("priority", ""))}</td><td><span class="badge severity-{esc(f.get("severity", "informational").lower())}">{esc(f.get("severity", ""))}</span></td><td>{esc(f.get("exploitability", ""))}</td><td>{esc(f.get("confidence", ""))}</td><td>{esc(f.get("title", ""))}</td></tr>'
            for f in findings
        )
        finding_content = "".join(finding_html(finding) for finding in findings)
    else:
        table_rows = '<tr><td colspan="6">No findings within the assessed scope.</td></tr>'
        finding_content = '<p class="empty">No findings within the assessed scope. This does not establish that the application is secure.</p>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{esc(audit.get('title', 'Web Application Security Audit'))}</title>
<style>
:root {{ color-scheme: light; --ink:#172033; --muted:#5d6678; --line:#dce1e9; --surface:#f5f7fa; --accent:#275dc1; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; color:var(--ink); background:#fff; font:15px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }}
main {{ width:min(1120px,calc(100% - 40px)); margin:0 auto; padding:48px 0 72px; }}
header {{ border-bottom:4px solid var(--accent); padding-bottom:28px; margin-bottom:30px; }}
h1 {{ font-size:2.25rem; line-height:1.2; margin:8px 0; }} h2 {{ margin-top:38px; font-size:1.45rem; }} h3 {{ margin:3px 0; font-size:1.2rem; }} h4 {{ margin:18px 0 6px; font-size:.9rem; text-transform:uppercase; letter-spacing:.04em; }}
p {{ margin:6px 0 12px; }} a {{ color:var(--accent); }} ul,ol {{ margin:6px 0; padding-left:24px; }}
.eyebrow {{ color:var(--muted); font-size:.75rem; font-weight:700; letter-spacing:.09em; text-transform:uppercase; }}
.muted {{ color:var(--muted); }} .meta {{ color:var(--muted); }}
.counts {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(110px,1fr)); gap:10px; margin:16px 0; }}
.count {{ background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:14px; text-align:center; }} .count strong {{ display:block; font-size:1.65rem; }} .count span {{ color:var(--muted); }}
.table-wrap {{ overflow-x:auto; }} table {{ width:100%; border-collapse:collapse; font-size:.9rem; }} th,td {{ padding:11px 10px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }} th {{ background:var(--surface); }}
.badge {{ display:inline-block; padding:2px 9px; border-radius:999px; font-size:.76rem; font-weight:750; white-space:nowrap; }} .priority {{ background:#e6ebf5; }} .severity-critical {{ background:#7f1d1d; color:#fff; }} .severity-high {{ background:#fee2e2; color:#991b1b; }} .severity-medium {{ background:#fef3c7; color:#92400e; }} .severity-low {{ background:#dbeafe; color:#1e40af; }} .severity-informational {{ background:#e5e7eb; color:#374151; }}
.finding {{ border:1px solid var(--line); border-radius:12px; padding:22px; margin:20px 0; break-inside:avoid; }} .finding-heading {{ display:flex; justify-content:space-between; gap:18px; align-items:flex-start; }} .ratings {{ display:flex; flex-wrap:wrap; gap:16px; align-items:center; margin:12px 0; color:var(--muted); }} .categories {{ color:var(--muted); font-size:.85rem; }}
.record {{ display:grid; grid-template-columns:minmax(130px,200px) 1fr; gap:6px 16px; }} .record dt {{ font-weight:650; }} .record dd {{ margin:0; }} .empty {{ padding:22px; background:var(--surface); border-radius:10px; }}
footer {{ margin-top:42px; padding-top:20px; border-top:1px solid var(--line); color:var(--muted); font-size:.85rem; }}
@media (max-width:600px) {{ main {{ width:min(100% - 24px,1120px); padding-top:24px; }} h1 {{ font-size:1.7rem; }} .finding {{ padding:16px; }} .record {{ grid-template-columns:1fr; }} }}
@media print {{ main {{ width:100%; padding:0; }} body {{ font-size:10pt; }} .finding {{ break-inside:avoid; }} a {{ color:inherit; text-decoration:none; }} }}
</style>
</head>
<body><main>
<header><span class="eyebrow">Defensive security assessment</span><h1>{esc(audit.get('title', 'Web Application Security Audit'))}</h1><p class="meta">{esc(audit.get('target', 'Local application'))}</p><p class="meta">{esc(audit.get('started_at', ''))} – {esc(audit.get('completed_at', ''))}</p></header>
<section><h2>Executive summary</h2><p><strong>{esc(summary.get('total', len(findings)))} findings</strong> within the assessed scope. Review the limitations before treating any area as covered.</p><div class="counts">{priority_cards}</div><div class="counts">{severity_cards}</div></section>
<section><h2>Scope and authorization</h2><dl class="record">{''.join(permission_rows)}</dl><h3>Scope</h3>{text_or_list(audit.get('scope', []))}<h3>Exclusions</h3>{text_or_list(audit.get('exclusions', []))}</section>
<section><h2>Findings by priority</h2><div class="table-wrap"><table><thead><tr><th>ID</th><th>Priority</th><th>Severity</th><th>Exploitability</th><th>Confidence</th><th>Finding</th></tr></thead><tbody>{table_rows}</tbody></table></div></section>
<section><h2>Detailed findings</h2>{finding_content}</section>
<section><h2>Third-party and domain attack surface</h2>{text_or_list(data.get('third_party_attack_surface', []))}</section>
<section><h2>Limitations and coverage gaps</h2>{text_or_list(audit.get('limitations', []))}</section>
<footer>Generated from findings.json. Secrets and sensitive values should already be redacted at the source.</footer>
</main></body></html>"""


def main():
    if len(sys.argv) != 3:
        print("Usage: render_report.py findings.json report.html", file=sys.stderr)
        return 2
    source, destination = map(Path, sys.argv[1:])
    errors = validate(source)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    data = json.loads(source.read_text(encoding="utf-8"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render(data), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
