# P1 owner integration and evidence contract

## Scope

- `actionlint` checks GitHub Actions YAML structure, expressions, and shell fragments. The adapter passes the bundled ShellCheck binary as `-shellcheck`; pyflakes integration is disabled, not silently claimed.
- `zizmor` checks the same selected workflows using `--offline`. Online-only audits and remote repository checks are out of scope. No online capability is claimed or automatically added. Offline audit results contain rule identifiers and native locations.
- `shellcheck` validates shell scripts and exported shell examples, not Windows PowerShell/CMD, Python, or general prose. Mixed-scope directories are INCOMPLETE unless the owner explicitly selects eligible files in a separately documented snapshot.

All inputs are staged as copies by the P0 wrapper. A selected workflow directory should contain only `.yml`/`.yaml`; a selected shell directory should contain only relevant shell scripts. Empty or unsupported input cannot PASS. Known false positives remain subject to the specialist's explicit exception mechanism, not a hidden ignore flag.

## Native results and normalizing

The tool adapter serializes upstream stdout exactly as text under `tool-report.json.native.native_reports[].native_stdout`, and saves its SHA256, native return code and the relative selected input path. P0 wraps these into normalized `findings[]` with `rule_id`, `severity`, `path`, `line`, `message` and checks every requested source file is covered.

`actionlint`: all native errors are `error`; line is 1-based. A separate `actionlint.shellcheck` finding may point to an embedded script. `zizmor`: High=error, Medium=warning, Low=suggestion, Informational=info; reported native row is 0-based, normalized line 1-based. `ShellCheck`: error=error, warning=warning, info=suggestion, style=info. ShellCheck's exit 1 with warnings still maps to FINDINGS, even if none are error severity. Native `zizmor --no-exit-codes` exits 0 on findings, so adapter maps the JSON list to FINDINGS; native process failures/malformed models are ERROR, not a fabricated clean security scan.

Source SHA covers file bytes or an ordered relative-path/file-size/file-SHA inventory of the selected directory. Final exact-source verification requires the same relative paths and bytes; unrelated repo files are outside the selected scan and cannot be considered checked. Native reports may include private source snippets, so do not publish them in public release ZIPs by default.

## Owning specialists

- **Software Build Controller**: invoke preflight early after workflow or shell edits; never claim final release CLEAN.
- **Software Release Gatekeeper**: independently rerun applicable actionlint, zizmor, ShellCheck on the final exact candidate; use relevant final-verification records and full independent regression/test evidence.
- **Software Production Hardener**: assess zizmor findings, severity, confidence, and real exploitability; no automatic waiver.
- **Technical Example Verifier**: use ShellCheck on extracted Bash/POSIX code blocks; maintain line-offset/source-location mapping and separately verify prerequisites, side effects, target OS and runtime claims.
- **External technical documentation**: consume Technical Example Verifier outcomes when shell examples are present; do not run shell-specific lint on prose without shell code.

## Native test invocation examples

```bash
python3 scripts/run_gate.py --manifest assets/actionlint-manifest.json --input /repo/.github/workflows --report-dir /mnt/data/check-actionlint
python3 scripts/run_gate.py --manifest assets/zizmor-manifest.json --input /repo/.github/workflows --report-dir /mnt/data/check-zizmor
python3 scripts/run_gate.py --manifest assets/shellcheck-manifest.json --input /tmp/validated-examples/example.sh --report-dir /mnt/data/check-shellcheck

python3 scripts/verify_gate.py --manifest assets/shellcheck-manifest.json --input /tmp/final/example.sh --gate-summary /mnt/data/check-shellcheck/gate-summary.json --tool-report /mnt/data/check-shellcheck/tool-report.json --out /mnt/data/check-shellcheck/exact-source-verification.json
```

Run from the `software-cli-preflight` skill root or supply its absolute command paths. An unavailable installed skill/runtime is BLOCKED; do not guess a different installation location. A manual expert review is distinct from actual executable results.
