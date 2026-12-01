# Whole-package disclosure checklist

## Package identity
- Record exact candidate path/name and cryptographic hash when practical.
- Confirm this is the artifact intended for public distribution.
- Re-run after any release-payload rebuild or file/metadata change. Exclude the disclosure attestation files themselves from their own baseline.

## File inventory
- Inventory every file, including hidden files and nested archives.
- Flag `.bak`, `.old`, `.tmp`, `.log`, draft, debug, internal, copy, backup, scratch, and unused assets.
- Confirm claim ledgers/source manifests included intentionally do not expose internal/customer context.

## Text and markup
- Credentials, tokens, keys, cookies, auth headers.
- Customer/company names not intended for publication.
- Emails/usernames.
- Public/private IPs and MACs.
- Hostnames/FQDNs, tenant/account/subscription IDs.
- Internal URLs, repo paths, ticket/case IDs.
- `C:\Users\...`, `/home/...`, `/Users/...`, UNC paths, mounted shares.
- HTML comments, debug blocks, hidden DOM content, source-map references.

## Documents
- Author, last modified by, company, manager, template, custom properties.
- Tracked comments/notes or hidden text when applicable.
- Embedded attachments or unused media.

## Images
- EXIF GPS.
- Author/artist/copyright/comment/software/device metadata where unnecessary.
- Visible identifiers, notification chrome, tabs, URLs, filenames, timestamps, QR codes/barcodes.

## PDFs
- Author/creator/producer/title/subject/keywords metadata.
- Attachments and annotations when supported by inspection tooling.
- Rendered pages for visible disclosure.

## Archives and binaries
- Nested archives must be opened and reviewed or treated as unresolved.
- Unexpected executables/databases/support bundles should not ride along in public publication packages without explicit need and review.

## PASS rule
A public package passes only when every shipped file is scoped, no high-risk finding remains, every medium-risk item is removed or intentionally dispositioned, and the evidence baseline matches the exact release artifact.

## Final evidence files

`disclosure-findings.csv` columns:

```text
finding_id,severity,kind,file,location,disposition,notes
```

Use `REMOVED`, `SANITIZED`, or `INTENTIONAL_SAFE` for resolved findings. Do not leave `UNREVIEWED` in a PASS package.

`disclosure-scan-report.md` must state exactly:

`Disclosure gate: PASS`

when the final package passes.
