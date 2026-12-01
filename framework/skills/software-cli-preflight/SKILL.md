---
name: software-cli-preflight
description: Run real offline actionlint, zizmor, and ShellCheck scans with hash-verified bundled executables, known-answer diagnostics, exact-source evidence and fail-closed coverage checks. Use for a targeted GitHub Actions workflow syntax/security preflight, shell-script lint, or when Software Release Gatekeeper, Software Production Hardener, Software Build Controller, or Technical Example Verifier delegates these executable checks. This tool skill supplies evidence, never independent release approval.
---

# Software CLI Preflight (P1)

## Portable distribution setup

This export omits the combined executable because it contains GPL ShellCheck. Before executing or installing this skill, acquire the three exact upstream archives listed in `assets/upstream-manifest.json` and run `python3 scripts/restore_engine.py --archives /path/to/archives`. The helper reconstructs and verifies the exact original zipapp without downloading or executing code. See `references/portable-setup.md`. Missing or mismatched runtime is BLOCKED, never PASS.

This tool skill implements the locked P1 actionlint/zizmor/ShellCheck integrations, using the **Tool Gate Runtime v1.0 contract** vendored as `scripts/run_gate.py` and `scripts/verify_gate.py`. Do not replace any specialist's judgment with a zero-finding scan.

## Mandatory operating rules

1. **Run the real binaries.** The offline Python zipapp `assets/preflight-engine.pyz` contains the user-supplied official actionlint v1.7.12, zizmor v1.30.1, and ShellCheck v0.11.0 Linux x86-64 release archives. Their uploaded archive hashes were matched against official GitHub release asset digests. The adapter verifies embedded tar hashes, extracted binary hashes, and real native version output. The P0 runner separately hashes the outer adapter before executing a private copy. Read `references/provenance-and-licensing.md` before redistribution or asset changes.
2. **Never execute an uploaded binary or unreviewed manifest.** Manifests reside only in this trusted installed skill. The tool does not install software on the user's computer. It needs a Linux x86-64 execution environment with Python 3 and suitable GNU loader for zizmor. If missing, mark BLOCKED; no silent network downloads, replacement binaries, or invented scans.
3. **Use the correct scope.** For actionlint and zizmor scan a single GitHub workflow `.yml`/`.yaml` or **only** the selected `.github/workflows` directory, not the whole repository. ShellCheck scans `.sh/.bash/.dash/.ksh` scripts (or extensionless shell-shebang scripts), never PowerShell or Python. Copy selected eligible files out of mixed publication/code trees if required, preserving a source-to-selected-files manifest. Noneligible files cause INCOMPLETE, never a false PASS. A nonapplicable file should be recorded as NOT_APPLICABLE by its owning specialist without claiming a CLI PASS.
4. **No repo mutation or online inspection.** zizmor is run with `--offline`, `--no-config`, `--no-ignores`, `--no-exit-codes`; actionlint runs its pinned bundled ShellCheck integration and disables pyflakes; ShellCheck runs with `--norc`. All source is staged read-only and the upstream tools are invoked without a shell or autofix. Network isolation is NOT guaranteed by the P0 wrapper; only zizmor's offline mode explicitly forbids network use. Do not claim online audit, dependency-resolution or credential verification coverage.
5. **Run the scoped tool and verify final source.** For each scan, use a fresh QA folder outside source/skill:

   ```bash
   python3 scripts/run_gate.py --manifest assets/actionlint-manifest.json --input /repo/.github/workflows --report-dir /mnt/data/qa/actionlint
   python3 scripts/run_gate.py --manifest assets/zizmor-manifest.json --input /repo/.github/workflows --report-dir /mnt/data/qa/zizmor
   python3 scripts/run_gate.py --manifest assets/shellcheck-manifest.json --input /repo/scripts --report-dir /mnt/data/qa/shellcheck
   ```

   ShellCheck directory scopes must contain only selected shell scripts. For exact-source validation use `scripts/verify_gate.py` with `--manifest`, `--input`, `--gate-summary`, `--tool-report`, and `--out`, against the **final** reviewed files. Use a new report directory on any rerun; P0 rejects reused nonempty destinations.
6. **Report truthful native evidence.** `tool-report.json` is P0's normalized JSON and includes the *actual original native tool stdout per file*, its SHA256, native return code and offline flags. `gate-summary.json` includes selected input digest, coverage, finding counts, binary hashes, and explicit PASS/FINDINGS/INCOMPLETE/BLOCKED/ERROR state. `gate-report.md` is for readability. A scan of zero selected eligible files or a mixed unsupported directory is INCOMPLETE. A configured error or security finding is not waived by changing severity or dropping rules.
7. **Keep ownership boundaries.** Build Controller may consume development-time preflight evidence. Production Hardener interprets security findings; Technical Example Verifier determines example usability and safe execution; Release Gatekeeper requires its own clean no-change exact-candidate run. Any edit to the scanned source invalidates old evidence. These tools do not independently validate runtime behavior, security, correct business logic, or publication readiness.
8. **Prove extracted package execution.** After changes, run `python3 -m unittest discover -s tests -v`, package with Skill Creator and extract the ZIP, rerun native clean/bad probes and stale-evidence rejection. Do not claim coverage outside the supported Linux environment.

## Relevant supporting material

- `references/integration.md`: exact usage and owner handoff, severity and coverage semantics.
- `references/provenance-and-licensing.md`: upstream digests, license notices, GPL corresponding-source obligations.
- `assets/upstream-manifest.json`: official release artifact hashes and extracted native binary hashes.

The user installs this **one tool skill**; specialized owner skills can invoke it as needed. No separate P0 runtime installation is required because its small runner is vendored here. This is not a fifth release gate; it supplies reproducible evidence for existing gates.
