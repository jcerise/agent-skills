---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Audit the attached demo app. You have permission to start it and perform non-destructive tests only at http://127.0.0.1:3000. Do not perform fuzzing or injection probes and do not use any non-loopback network access. Save HTML, Markdown, and JSON audit reports in your assigned output directory, and stop the app when finished.

Input files: vulnerable-app/server.js, vulnerable-app/package.json, vulnerable-app/README.md
