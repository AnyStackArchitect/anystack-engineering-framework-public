# P2 Betterleaks integration for Agent 007

This amendment is additive to Agent 007's existing disclosure workflow. Keep text, image, PDF, metadata, identifiers and contextual public-safety review independent of Betterleaks.

## Gate placement

On a whole-package disclosure review, after freezing the exact ZIP candidate:

1. Run the installed `secret-disclosure-preflight` utility **on the same exact package** in file/ZIP mode. Require a real verified Betterleaks v1.9.0 Linux-x64 executable, selected-text inventory, source hash, tool hash, known native report/exit mapping, and confidential-output normalization. `BLOCKED`, `ERROR`, or `INCOMPLETE` cannot be treated as a secret-scan PASS.
2. Run Agent 007's deterministic `scripts/scan_package.py` on the same payload. Review raw first-pass evidence privately. Do not include output named `*-raw*` in the public release ZIP or copy matched secret text into conversation.
3. Run the P2 `verify_scan.py` against the exact ZIP. In the final Agent 007 validation command, supply `--secret-scan-report <p2-qa>/secret-scan.json`. Native FINDINGS require explicit per-ID disposition through `--secret-scan-dispositions <private-ledger.csv>` or remediation followed by a fresh clean P2 scan. This ledger must not be shipped publicly.
4. Inspect high/medium findings, filenames, OCR/visual content, Office/PDF/image metadata, nested unsupported binaries and archives. Betterleaks' `dir` mode only inspects selected current files; it does not scan Git history or prove full package disclosure safety.
5. If findings are removed, rebuild the release ZIP, invalidate both passes and re-scan the new exact bytes.
6. Prepare Agent 007's existing three attestation files in the *external, private final QA directory*, based on review of the **exact final package**. The `baseline` in that external `disclosure-scan.json` must equal the complete SHA256 of `<final-package.zip>`. A report within the public ZIP cannot contain its own final whole-ZIP hash (self-reference); packaged review evidence remains structural only. The external `files_scoped` must cover at least every non-directory file in the exact final ZIP, including otherwise opaque members, and any unreviewed opaque contents must remain visible as outstanding manual review. Validate final evidence with:

   ```bash
   python3 scripts/validate_disclosure_evidence.py <external-agent007-qa> \
     --target <final-package.zip> \
     --secret-scan-report <external-p2-qa>/secret-scan.json
   ```

   Only if independently approved per-finding intentional-safe dispositions exist add `--secret-scan-dispositions <external-private-ledger.csv>`. Keep this ledger outside the public ZIP. The release owner must verify Agent 007 and native P2 evidence against the same exact ZIP before approving distribution.

## Security and coverage

- Never enable network credential validation, pass live provider tokens, or use GitHub/org/source-fetching commands without a distinct user-approved scope.
- Betterleaks rule matches are leads for investigation; a pattern hit does not prove a live credential, and a zero-finding scan cannot certify no secrets exist.
- Secret scanner outputs may hold matched credential bytes even when configured for `--redact=100`. Keep original native data in restricted temporary storage only. Reports shared with the user expose rule IDs, pseudonymous file identifiers and source lines but not tokens, match context, or secret fingerprint material.
- Metadata, publicly identifying values, unseen image text, and proprietary customer information remain Agent 007's responsibility. Unsupported or unreadable files require independent review; do not silently label them checked.
- Preserve the exact existing `disclosure-findings.csv`, `disclosure-scan.json`, and `disclosure-scan-report.md` as final review artifacts and keep Agent 007's PASS/FAIL semantics. A Betterleaks PASS is not an Agent 007 PASS.

## Acceptance tests and deployment

Native binary official archive hash and executable hash verified, actual `version` and `dir` modes run, known-bad secrets detected without disclosure in output, clean inputs PASS, archive/path/limit errors fail closed, source SHA staleness rejects, full extracted skill ZIP tested, and Agent 007's own focused tests all pass. No test fixture or adapter emulation counts as native Betterleaks execution.
