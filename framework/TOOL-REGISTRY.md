# Tool registry

Use actual observed tool capabilities. The framework may be used without every optional tool; a check required for the selected candidate remains BLOCKED if unavailable, not automatically waived.

| Tool | Role | Included / acquisition | Preconditions / proof |
| --- | --- | --- | --- |
| ChatGPT / Codex / compatible agent | Planning, coding and independent review sessions | Recipient account or agent client | Actual access to authorized files and installed skills |
| Git + GitHub (connector or CLI) | Repository identity, diffs, issues, branches, PRs, checks | Recipient installation/account | Record SHA/tree; read first; writes require approved scope |
| Native build/test tools, GitHub Actions | Compile, run regression and platform matrix | Per-project toolchain, CI and runner configuration | Record exact versions, commands and input identity |
| Google Drive or other project store | Optional durable decisions/handoffs | Recipient-owned account | Existing project-native state preferred; no duplicate ledger |
| Engineering MCP gateway | Optional specialized evidence collection | External integration, not shipped | Configure authorized endpoint; discover live tools and bounds |
| REA + optional Ghidra | Optional static binary analysis | External integration, not shipped | Recipient-owned approved MCP worker, actual session and artifact hash |
| actionlint 1.7.12, zizmor 1.30.1, ShellCheck 0.11.0 | P1 static executable checks | Original wrapper, manifests, licenses and byte-exact restoration recipe included; native archives acquired by recipient | Linux x86-64; verify archive, engine and binary hashes, versions, selected files |
| Betterleaks 1.9.0 | P2 local credential scan | Wrapper and MIT notice included; provision pinned release archive externally | Linux x86-64; source-bound scan; no live secret validation |
| SlopVac 2.11.0 + Vale 3.24.0 | Editorial lint | SlopVac source, wheel dependencies and notices included; provision Python and pinned Vale archive externally | GIL-enabled CPython 3.13 on Linux x86-64; preflight READY is not lint PASS |
| Screenshot Sleuth | Disclosure, deterministic text/image sanitization | Original scripts included | Python dependencies vary by selected script (Pillow for image operations); manual review required |
| Technical Example Verifier | Copyable technical examples | Original helper scripts included | Validate execution authority, product version, prerequisites and side effects |
| Standard Python + Git | Framework inventory, example project and ZIP packager | Recipient installs Python 3.10+ and Git | No dependency installer or network needed for framework helpers |

## Exact native commands (examples)

Execute from each skill's own root, in an approved disposable/local execution environment. Replace paths with actual targets and fresh external QA directories. Do not scan unsupported mixed input merely to obtain a green result.

### P1 (after restoring)

Use `skills/software-cli-preflight/references/portable-setup.md`. The restore script verifies the three upstream archives and final pinned zipapp; original run/verify wrappers retain their own validation. Example:

```text
python3 scripts/run_gate.py --manifest assets/actionlint-manifest.json --input /path/to/workflows --report-dir /path/to/qa/actionlint
python3 scripts/verify_gate.py --manifest assets/actionlint-manifest.json --input /path/to/workflows --gate-summary /path/to/qa/actionlint/gate-summary.json --tool-report /path/to/qa/actionlint/tool-report.json --out /path/to/qa/actionlint/verification.json
```

Run analogous exact-source checks with the zizmor and shellcheck manifests. Actionlint may invoke ShellCheck for workflow shell fragments. P1 reports are not a release decision.

### P2

Set ANYSTACK_BETTERLEAKS_ARCHIVE to the absolute path of the [official Betterleaks v1.9.0 Linux x86-64 archive](https://github.com/betterleaks/betterleaks/releases/tag/v1.9.0) outside the installed skill.

```text
python3 scripts/run_scan.py --source /path/to/final-package.zip --out /path/to/qa/p2
python3 scripts/verify_scan.py --source /path/to/final-package.zip --report /path/to/qa/p2/secret-scan.json
```

Follow the original P2 and Agent 007 contracts. Text scan coverage does not include all opaque binary and unsupported formats or Git history; blocked/incomplete is not PASS.

### SlopVac

Set ANYSTACK_VALE_ARCHIVE to the absolute path of the [official Vale v3.24.0 Linux 64-bit archive](https://github.com/vale-cli/vale/releases/tag/v3.24.0) outside the installed skill. Run both commands under the approved CPython 3.13 interpreter.

```text
python3.13 scripts/preflight_runtime.py --out /path/to/qa/slopvac-preflight.json
python3.13 scripts/run_gate.py --profile normal --report-dir /path/to/qa/slopvac /path/to/document.md
```

Read both reports; triage rule hits without rewriting technical claims or user voice. Do not replace a pinned engine silently.

See [integrations/README.md](integrations/README.md) and the original skill references for complete constraints.
