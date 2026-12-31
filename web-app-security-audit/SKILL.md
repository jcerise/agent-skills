---
name: web-app-security-audit
description: Perform defensive security audits of web applications, including source code, dependencies, configuration, local runtime behavior, DNS, domains, email, and third-party attack surface. Use this skill whenever the user asks for a web app security review, vulnerability assessment, OWASP review, dependency security audit, attack-surface review, or security findings report, even if they only ask whether their app is secure. Runs offline first, permits active testing only against explicitly authorized loopback services, offers read-only internet checks as separate options, and produces prioritized HTML, Markdown, and JSON reports with remediation guidance. Never use it to test remote systems.
---

# Web App Security Audit

Assess authorized web applications defensively and communicate uncertainty precisely. Prefer evidence over scanner volume: a short, validated findings list is more useful than speculative alerts.

## Operating boundaries

The default audit is offline and non-destructive. Do not change application source, configuration, dependencies, or data. Creating the requested audit reports is allowed.

### Permission tiers

1. **Offline inspection (default):** Read local source, manifests, lockfiles, configuration, templates, tests, and local advisory data. Do not send network requests or start active testing.
2. **Non-destructive local testing:** Requires explicit user permission for the app and local URL. Use safe requests and runtime inspection that do not intentionally alter persistent data.
3. **Fuzzing and injection probes:** Requires separate, explicit permission after non-destructive testing has been discussed. Confirm the exact loopback origin, permitted paths, request-rate limit, and time limit before starting. Default to at most 5 requests/second and 10 minutes if the user accepts those limits.
4. **Read-only internet checks:** Offline remains the default. Offer advisory lookups, public DNS/email-record inspection, certificate-transparency searches, and public vendor-documentation retrieval as independent opt-ins. Approval of one category does not approve the others.

Never actively scan, fuzz, enumerate, authenticate to, or exploit a remote host, even if the user authorizes it. Active targets must use `localhost`, a `127.0.0.0/8` address, or `::1`; do not treat private LAN addresses, public URLs, redirects, or hostnames merely resolving toward a local proxy as permission. Revalidate redirects and never follow them to a non-loopback target.

Do not perform denial-of-service testing, credential brute forcing, persistence, destructive payloads, spam, or data exfiltration. Use purpose-built test data. Stop intrusive testing at the agreed limit or upon errors, instability, unexpected data changes, or signs that the target is not local.

## Workflow

### 1. Establish scope and detect the application

Inspect the supplied repository or current project. Identify frameworks, languages, package managers, manifests and lockfiles, server entry points, routes, authentication, authorization, data stores, client-side rendering, deployment files, and existing security tooling.

Auto-detect the likely startup command and loopback URL, but do not start the app until the appropriate permission is explicit. Ask concise clarifying questions when detection is ambiguous, when multiple apps are present, or when required environment configuration is missing. Do not invent missing details.

Ask about context that local code may not reveal:

- Domains, subdomains, DNS provider, registrar, hosting, CDN, and TLS termination
- Email provider and transactional email domains, including SPF, DKIM, and DMARC ownership
- Identity providers, payments, analytics, customer support, monitoring, and error tracking
- Cloud storage, serverless functions, queues, webhooks, CI/CD, and artifact registries
- Environments in scope, test credentials if truly needed, known exceptions, and previous audits

Do not require secrets in chat. Record unanswered areas as **not assessed**, not as passes or vulnerabilities.

### 2. Run the offline assessment

Tailor inspection to the detected architecture. Cover applicable risks rather than forcing every category:

- Injection, unsafe query construction, command execution, template injection, and unsafe deserialization
- Cross-site scripting, unsafe HTML rendering, DOM sinks, and prototype pollution where relevant
- Authentication, session lifecycle, password handling, token validation, MFA recovery, and privilege changes
- Object- and function-level authorization, tenant isolation, mass assignment, and CSRF
- SSRF, redirects, path traversal, local/remote file inclusion, uploads, and archive extraction
- CORS, clickjacking, content sniffing, CSP, caching, and other browser security controls
- Cookies, transport configuration, cryptographic choices, randomness, and key management
- Secrets in source, history when in scope, logs, client bundles, examples, and deployment files
- Error handling, sensitive logging, debug modes, administrative endpoints, and information exposure
- Business-logic abuse, race conditions, resource limits, and unsafe default configuration
- CI/CD, container, infrastructure, and deployment configuration affecting the web app

Inspect manifests and lockfiles for direct and transitive dependencies, unsupported versions, install scripts, unexpected registries, and dependency-confusion indicators. Offline, report a package CVE only when a local advisory database or other available evidence supports it. An old version alone is not proof of an exploitable vulnerability. Identify packages needing an optional advisory lookup.

When the user opts into advisory lookups, use reputable sources such as OSV or ecosystem-native advisory services. Record the source, affected range, fixed version, and whether the vulnerable package/code path is actually present and reachable. Do not equate a dependency advisory with exploitability in this application.

### 3. Offer optional read-only internet checks

Present the applicable categories and wait for selection. Keep public lookups passive and minimize disclosed information; never upload source, secrets, private code, or internal hostnames.

- **Advisories:** Resolve dependency findings and remediation versions.
- **DNS and email:** Inspect user-supplied public records for SPF, DKIM where selectors are known, DMARC, MX, CAA, dangling CNAME evidence, and inconsistent published policy. Avoid zone walking or subdomain brute forcing.
- **Certificates and domain metadata:** Use public certificate-transparency and registration data to identify user-owned exposure for confirmation. Do not actively probe discovered hosts.
- **Third-party configuration guidance:** Retrieve public provider documentation to validate locally supplied settings. A missing public record or undocumented setting is not automatically exploitable.

Distinguish observations from conclusions and include lookup time/source. If a lookup fails or is declined, continue offline and state the limitation.

### 4. Conduct authorized local runtime checks

Verify the target is loopback immediately before testing. Prefer existing safe test fixtures and non-production local data.

With non-destructive permission, inspect response headers, cookie attributes, TLS where applicable, methods, cache behavior, error handling, authentication boundaries, and access-control behavior using harmless requests. Avoid changing real data. Correlate runtime observations with code evidence.

With separate fuzzing/injection permission, use bounded, rate-limited, non-destructive payloads only on approved local paths. Record the exact evidence needed to reproduce each confirmed result without including secrets or harmful payloads in the report. Negative responses alone do not prove absence of a vulnerability.

Do not request fuzzing/injection by default. Offer it when a concrete unresolved question justifies payloads and offline plus non-destructive checks cannot answer that question. When it is not offered, record **not requested**, not **declined**, and briefly explain why in the report limitations. Permission flags indicate authorization only; they do not show whether a check was requested, declined, or simply outside the selected scope.

### 5. Validate and prioritize findings

For every finding, assign:

- **Severity:** Critical, High, Medium, Low, or Informational, based on potential impact.
- **Exploitability:** High, Medium, Low, or Unknown, considering exposure, prerequisites, and reachable code.
- **Confidence:** Confirmed, Likely, or Unverified.
  - **Confirmed:** Directly reproduced safely or established by unambiguous reachable evidence.
  - **Likely:** Strong evidence exists, but an environmental condition or complete exploit path remains unverified.
  - **Unverified:** A plausible concern requiring a denied, unavailable, or outstanding check.

Use priority to order work without hiding severity:

- **P0:** Confirmed Critical issue requiring immediate containment or rotation.
- **P1:** High/Critical issues with credible exploitability, or exposed active secrets.
- **P2:** Medium issues and high-impact Unverified items needing validation.
- **P3:** Low, Informational, defense-in-depth, and longer-term improvements.

Do not inflate severity to increase attention. Explain prerequisites and downgrade exploitability when controls prevent reachability. Merge duplicate root causes and include all affected locations.

Redact secrets by default in terminal summaries, Markdown, JSON, evidence, and reproduction steps. Use `[REDACTED:<type>]`; retain only the source location, secret type, exposure scope, and rotation guidance. Never include full credentials, tokens, private keys, session values, or sensitive personal data.

### 6. Write the audit outputs

Read [references/report-format.md](references/report-format.md) before writing reports. Unless the user specifies otherwise, create `security-audit/report.html`, `security-audit/report.md`, and `security-audit/findings.json` under the current project. Keep finding IDs, titles, ratings, locations, and remediation consistent between formats. Generate the self-contained HTML report from `findings.json` with `scripts/render_report.py`; it needs no JavaScript, external assets, or network access and presents findings as readable tables and cards rather than raw JSON.

Include an executive summary, scope, permissions used, methodology, prioritized findings, third-party attack-surface notes, remediation roadmap, and explicit limitations. Provide actionable remediation and validation steps for every finding. Never claim the application is secure or fully audited; describe what was and was not assessed.
