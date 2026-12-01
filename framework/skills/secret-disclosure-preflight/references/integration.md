# P2 integration boundaries

Betterleaks is a real executable from an official v1.9.0 release, not an LLM heuristic. Configure the approved upstream release archive with `ANYSTACK_BETTERLEAKS_ARCHIVE` outside the skill directory for both scanning and verification. The current candidate stages source files defensively, prevents plain secret values from entering public-normalized findings, and refuses to claim native execution when its asset is missing. The final adapter must be tested against the true upstream JSON on the same source it hashes.

File/ZIP scans are current-state only. Git history, remote repositories, live validation, cloud storage and remote providers require separately scoped workflow and explicit user authorization. P0's runner alone is not kernel sandboxing or network isolation.

Agent 007 owns public disclosures beyond credentials: personal/customer identifiers, URLs, screenshot and PDF text, metadata, nested archives, filenames and context. A secret scan with zero matches does not approve publication.

The native upstream JSON may include secrets. Do not attach it to chat or ship it in the public ZIP. Use only normalized allowlisted fields for ordinary reports. Preserve original report if required for internal investigation in a restricted private directory and make that retention an explicit operator decision.

## Proven v1.9.0 execution contract

- Release archive `betterleaks_1.9.0_linux_x64.tar.gz` SHA256 `f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7` from GitHub release digest.
- Extracted native `betterleaks` SHA256 `0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1`.
- Linux x86_64, Python3 tested; `scripts/tool_gate_runtime.py` is a copy of the P0 bounded subprocess implementation used by P1, with its timeout/process-group and output-size protections.
- The actual default embedded rules are enabled through a private config containing `[extend] useDefault = true`. User-provided `.betterleaks.toml`, `.gitleaks.toml`, `.betterleaksignore`, `.gitleaksignore` cannot change runtime policy: such inputs make the scan INCOMPLETE.
- No native secret text or raw report is shipped to final publication ZIP; original temp native JSON is destroyed after allowlisted normalization.
- Only explicitly scanned current-state eligible files are covered. Opaque PDF/image/Office files require independent Agent 007 review.
