---
name: secret-disclosure-preflight
description: Run real Betterleaks v1.9.0 offline local-file and publication-ZIP secret scans with pinned official executable hashes, safe nested-ZIP staging, redacted source-bound evidence, and incomplete-coverage reporting. Use for P2 public-release credential scans delegated by Agent 007 Screenshot Sleuth or Software Production Hardener. Not a complete disclosure, Git-history, remote-provider or live-credential validation.
---

# Secret Disclosure Preflight — P2

Use the **official Betterleaks v1.9.0** local filesystem scanner, not a simulation. Provision the approved Linux x86-64 release archive separately. Its upstream SHA-256 is pinned; the extracted native binary has its own SHA-256 pin. `scripts/tool_gate_runtime.py` provides the P0 bounded process launch and timeout contract. No shell execution of scanned files is permitted.

## Perform an exact-source scan

1. Choose a frozen **directory or ZIP**. This mode scans staged eligible text only; it does **not** inspect Git history, browser-visible secrets, PDF content, Office content, images, remote repositories, or cloud credentials. Those require separate specialist review.
2. From this installed skill's directory, use a fresh external QA directory:

   ```bash
   export ANYSTACK_BETTERLEAKS_ARCHIVE=/absolute/path/to/betterleaks_1.9.0_linux_x64.tar.gz
   python3 scripts/run_scan.py --source /path/to/final-package.zip --out /mnt/data/qa-p2-unique
   ```

3. The wrapper verifies the native archive, executable SHA and version; inventories and stages supported source entries with path/size/depth/ratio limits; rejects symlinks, path traversal, duplicate names, unsupported archives, and native configuration/ignore controls; calls Betterleaks `dir` with `--config` pinned to **trusted built-in defaults**, `--ignore-gitleaks-allow`, `--redact=100`, `--validation=false`, no provider credentials and a bounded subprocess. It never passes an uploaded executable to a shell. It never promises OS-enforced network isolation.
4. Check `secret-scan.json` plus the short `secret-scan.md`. The regular report contains only safe rule IDs, pseudonymous file IDs, lines, counts, and hash/evidence metadata. Never copy raw native JSON, `Match`, `Secret`, `Fingerprint`, log context, or token substrings to the user's chat or public package. Even redacted native data is confidential and the temporary original is discarded.
5. **Reverify** against the final unchanged source, not a prior staged copy:

   ```bash
   python3 scripts/verify_scan.py --source /path/to/final-package.zip --report /mnt/data/qa-p2-unique/secret-scan.json
   ```

6. Treat PASS as a successful **selected-text credential scan only**. `FINDINGS` requires remediation or explicit per-finding independent disposition by Agent 007. `INCOMPLETE` means unsupported material, native config controls, unknown file types, or unsafe/empty scope. `BLOCKED` or `ERROR` is never a pass. Opaque PDF/Office/image materials may be explicitly delegated and still allow a text-scan PASS; Agent 007 must independently review them before approving public release.
7. Record input identity, finding IDs, selected file coverage, version, archive/binary SHA, and the exact scope limitations in the Agent 007 review. Any source ZIP or directory content change invalidates the scan. The preflight's native JSON digest is evidence metadata, **not** a signature or proof of source provenance.
8. Never silently allowlist findings, infer fake credentials from shape, or validate secrets against live endpoints. Use Git history scanning only in a separately approved workflow.

Keep the operator-provisioned archive outside the installed skill and use the same path for the scan and verifier. Read `references/integration.md` for boundaries and `licenses/BETTERLEAKS-MIT.txt` for upstream redistribution terms. The installed `agent-007-screenshot-sleuth` owns final public disclosure decisions.

## Verify the packaged tool after updates

Run `python3 -m unittest discover -s tests -v` from a fresh extracted ZIP, including genuine clean/bad/nested-ZIP scans, output redaction, source tampering, executable tampering, timeouts/incomplete coverage, and exact-final-source verification. If the runtime or binary pin is unavailable, report BLOCKED rather than substituting regexes or guessing results.
