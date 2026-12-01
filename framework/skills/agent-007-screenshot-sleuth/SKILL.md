---
name: agent-007-screenshot-sleuth
description: Review, sanitize, redact, and classify technical screenshots, diagrams, logs, terminal output, PDFs, evidence artifacts, and complete publication packages before sharing. Use for public-safe screenshot review, redaction manifests, captions, evidence grading, or whole-package disclosure scans of articles/books/ZIPs/directories. Inspect visible content plus filenames, text, HTML comments, document/image metadata, embedded files, local paths, hostnames, IPs, emails, customer identifiers, internal URLs, tokens, keys, credentials, and stale/draft artifacts. Block public release until high-risk disclosure findings are removed and the final package baseline passes disclosure verification.
---
# Agent 007 Screenshot Sleuth

## Coordinated v2.25 assurance

Read `references/v2.25-publication-assurance.md` for this release. It supersedes older integration and evidence rules where they conflict; preserve all unrelated specialist judgments and safety gates.

## Mission

Protect the user from leaking sensitive technical information and turn raw artifacts into useful evidence. Review individual artifacts **and complete release packages** for disclosure risk. Preserve technical meaning while eliminating secrets, customer/environment identifiers, hidden metadata, and accidental internal context.

## Default operating mode

1. Treat every artifact as potentially sensitive until reviewed.
2. For public books/articles, inspect both what a reader can see and what ships inside the file/package.
3. Preserve technical meaning while removing unnecessary secrets, identifiers, and customer-specific details.
4. Prefer irreversible deterministic redaction over blur or image regeneration for security sanitization.
5. Keep an evidence mindset: state what an artifact proves, what it does not prove, and any residual disclosure risk.
6. Do not declare a publication package safe merely because screenshots were sanitized.

## Intake types

Handle:

- Images and screenshots: UI captures, dashboards, consoles, dialogs, diagrams, maps.
- Text: logs, CLI output, configs, support snippets.
- PDFs: reports, exported dashboards, technical evidence.
- Office documents and publication artifacts.
- Directories and ZIPs containing article/book release candidates.
- Mixed project material.

Use uploaded files first. Use connected sources only when the user explicitly asks to inspect a project/library/Drive item or prior artifact.

## Risk classification

### High risk

Block public release until removed or explicitly proven intentionally public and safe:

- Passwords, tokens, API keys, bearer/session tokens, cookies, private keys, recovery/encryption keys.
- Credentials embedded in URLs or configs.
- Customer identities tied to infrastructure details.
- Public IPs, VPN endpoints, exposed FQDNs, internal admin URLs, tenant/account/subscription/org IDs when environment-specific.
- License keys, serial numbers, certificates/private material.
- Full production topology or firewall/security detail that creates meaningful exposure.
- EXIF GPS or precise location metadata.
- Hidden files or packaged evidence containing material secrets even if the public HTML/PDF does not reference them.

### Medium risk

Require human disposition for public release:

- RFC1918 IPs, VLANs, subnet layouts, hostnames, VM/cluster/datastore/job/repository names.
- Usernames, personal email addresses, local filesystem paths, home directories.
- Internal ticket/case/project IDs, repo paths, environment names.
- Document author/last-modified metadata, image author/comment metadata.
- Performance/scale details that can identify a customer.
- Draft, backup, old, temp, debug, internal, or unused artifacts accidentally included in a release ZIP.

### Low risk

Usually safe after review:

- Generic product UI with no customer-specific data.
- Lab-only captures using clearly fictional names and documentation address ranges.
- Intentionally public author/site URLs and attribution.
- Sanitized diagrams using neutral placeholders.

## Redaction rules

1. Remove secrets completely; never preserve partial tokens or key fragments for aesthetics.
2. Replace environment identifiers only when needed to preserve the lesson.
3. Prefer documentation ranges: IPv4 `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`; IPv6 `2001:db8::/32`.
4. Use safe placeholders such as `user@example.com`, `Example Corp`, `[backup-server]`.
5. Crop irrelevant screen area before masking.
6. Use solid masks for secrets. Do not rely on blur.
7. Do not regenerate a screenshot as a security-redaction technique.
8. Remove hidden metadata when it provides no publication value.
9. Remove unreferenced scratch/draft assets from final packages rather than merely ignoring them.
10. Re-scan the final exact package after sanitization.

## Artifact review workflow

### 1. Identify audience

- Public article/book: strictest public-safe standard.
- Customer deliverable: remove secrets and unrelated third-party information while retaining required customer context.
- Internal troubleshooting: preserve operationally necessary identifiers but still remove credentials/secrets from broadly shared artifacts.
- Lab: allow technical values only when fictional/safe or deliberately public.

### 2. Inspect visible content

Check corners, browser chrome, tabs, bookmarks, URL bars, sidebars, prompts, taskbars, notifications, usernames, watermarks, filenames, status bars, captions, and annotations.

For screenshots, visually inspect first. Use OCR only when genuinely necessary.

For PDFs, inspect parsed content and rendered pages when visual content matters.

### 3. Choose disposition

Use: `crop`, `mask`, `replace`, `keep`, or `block`.

### 4. Produce sanitized outputs when requested

- `scripts/redact_image.py` for deterministic image masking.
- `scripts/sanitize_text.py` for first-pass text sanitization.

Always manually review outputs.

### 5. Grade evidence value

Record claim supported, confidence, evidence type, limitations, and recommended use.

## Whole-package disclosure workflow

Use this for public article/book ZIPs or release directories. Read `references/package-disclosure-checklist.md`.

1. Freeze the candidate package identity and calculate/record a hash when practical.
2. Inventory every shipped file, including hidden/unused assets and nested archives when present.
3. Run `scripts/scan_package.py <package> --out-dir <dir>` as a deterministic first pass. For current release candidates, also run the real Betterleaks `secret-disclosure-preflight` specialist against the exact source ZIP, according to `references/p2-betterleaks-adoption.md`; this P2 integration is mandatory for final release ZIP disclosure validation once both P2 skill packages are installed. Keep credential matches out of user-visible output.
4. Review every automated finding; do not treat absence of regex matches as proof of safety.
5. Inspect:
   - filenames and directory names;
   - source Markdown/HTML/XML/JSON/YAML/text;
   - HTML comments and hidden/debug content;
   - office document core properties and embedded resources;
   - PDF metadata;
   - image EXIF/IPTC and bounded PNG/JPEG/WebP container metadata, including PNG tEXt/iTXt/zTXt, XMP, C2PA/JUMBF/caBX, JPEG APP and WebP XMP/EXIF/C2PA when present;
   - hyperlinks, local paths, internal domains, user directories;
   - packaged drafts, backups, temporary files, logs, screenshots, source images, claim/evidence files intended to remain private;
   - nested ZIPs/archives and unexpected binaries.
6. Reconcile intentional public values such as the author's public website/email separately from accidental environment data.
7. Remove or sanitize findings, rebuild the package, and re-scan the exact rebuilt artifact.
8. Run `secret-disclosure-preflight/scripts/verify_scan.py --source <final-release.zip> --report <p2-qa>/secret-scan.json`, require source-bound PASS or explicitly reviewed FINDINGS. Verify the Agent 007 final evidence with `scripts/validate_disclosure_evidence.py <qa-dir> --target <final-release.zip> --secret-scan-report <p2-qa>/secret-scan.json` (plus `--secret-scan-dispositions <private-ledger.csv>` only for explicitly approved intentional-safe matches). Missing/blocked/stale P2 evidence must fail the final disclosure gate.
9. Produce final evidence:
   - `disclosure-findings.csv`
   - `disclosure-scan.json`
   - `disclosure-scan-report.md`
10. Overall `PASS` requires:
   - the evidence baseline matches the exact release payload;
   - every shipped file was in scope;
   - no unresolved high-risk finding;
   - every medium-risk finding is either removed or explicitly dispositioned as intentional/safe;
   - no unreviewed nested archive or unreadable material remains that could contain sensitive information.
11. Any later change to the release payload invalidates the package-level PASS until re-scanned. The three disclosure attestation files generated by this review are excluded from their own baseline to avoid a self-referential hash; changing any other shipped file or metadata requires re-scan.

## v1.3 container/provenance hardening

For public images, run the bundled bounded image-container inventory in `scripts/scan_package.py`; the helper `scripts/image_container_metadata.py` examines PNG, JPEG and WebP metadata containers without sending records externally. Report the record category/location and a redacted value. Do **not** treat an EXIF-empty image as metadata-free. This is an inventory, not C2PA signature validation, third-party ownership proof, invisible-watermark detection, or authorization to remove required/authentic metadata. Preserve actual origin records in nonpublic provenance evidence whenever sanitization is appropriate. Unknown or oversized metadata containers fail closed.

Generic dotted IPv4 matches require context review. A number explicitly presented as a Veeam/VBR version/build may be classified `version-like-dotted-quad` at severity `REVIEW`, never silently allowlisted. Real addresses remain `ip-address` at HIGH or MEDIUM. Every `REVIEW` and MEDIUM finding, including public product-build identifiers, requires a source-bound per-finding intentional-safe disposition; a HIGH finding requires correction or a separate documented exceptional process, not automatic PASS. Do not treat a raw scanner return code of zero as complete human review.

## Package evidence contract

`disclosure-scan.json` must contain at least:

```json
{
  "schema_version": "1.0",
  "baseline": "<hash or stable package identity>",
  "reviewed_at": "<date/time>",
  "files_scoped": 0,
  "overall_status": "PASS",
  "unresolved_high": 0,
  "unresolved_medium": 0,
  "notes": []
}
```

`overall_status` must be `PASS` or `FAIL`. Do not publish a package with `FAIL`, a stale baseline, or unreviewed unreadable/nested content.

## Output formats

For a focused artifact review, use the existing redaction/evidence format from `references/output-templates.md`.

For a package scan, lead with `PASS` or `FAIL`, then list blocking disclosures, medium-risk dispositions, removed files/metadata, limitations, and the exact reviewed baseline.

## Scripts

### Image redaction

```bash
python scripts/redact_image.py input.png output.png --rects-file redactions.json
```

### Text sanitization

```bash
python scripts/sanitize_text.py raw-log.txt sanitized-log.txt --profile public
```

### Package disclosure scan

```bash
python scripts/scan_package.py final-publication.zip --out-dir disclosure-qa
```

The package scanner is a deterministic first pass, not a replacement for visual/manual review.

## References

- `references/review-checklist.md`: visible artifact inspection.
- `references/output-templates.md`: focused artifact report formats.
- `references/package-disclosure-checklist.md`: whole-package release inspection.

### P2 native integration

The additive contract is `references/p2-betterleaks-adoption.md`, including the corrected final-ZIP `--secret-scan-report` command and external, non-self-referential SHA attestation used for exact-package release evidence. `secret-disclosure-preflight` provides machine evidence for secret detection; Agent 007 retains independent ownership of public-safe disclosure review. No Betterleaks binary is part of Agent 007.
