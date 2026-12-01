# P1 GitHub workflow hardening adapter

Use `software-cli-preflight` (real bundled zizmor 1.30.1 in explicitly offline mode) when reviewing `.github/workflows` files. Analyze high/medium/low native audit results contextually. Preserve per-rule and per-file evidence; after a remediation invalidate evidence and rerun against the changed exact sources. Missing tool, parse failure, incomplete coverage and unscanned online audits must be named. Do not label a static-analysis result as proof of broad production security. Actionlint syntax checks complement, never replace, manual hardening.
