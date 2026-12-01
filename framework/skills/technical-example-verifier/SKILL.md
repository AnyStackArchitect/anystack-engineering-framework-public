---
name: technical-example-verifier
description: Independently verify executable and copyable technical examples in books, articles, documentation, publication packages, and review candidates. Use when content contains shell commands, PowerShell, YAML, JSON, XML, API calls, SQL, registry edits, configuration fragments, manifests, scripts, code blocks, or step sequences that readers may copy or execute. Inventory every material example, verify syntax and product/version applicability, classify mutability and blast radius, confirm prerequisites/permissions, validate placeholders, expected results, rollback and safety notes, distinguish executed proof from desk review, and block publication on unsafe, materially wrong, ambiguous, stale, or unverified examples.
---
# Technical Example Verifier

Independently prove that technical examples are safe, applicable, and usable before publication. Treat every copyable example as an operational claim, not formatting.

## Independence

Do not accept author intent, a claim ledger, prior technical review, or successful rendering as proof that an example is correct. Reconstruct what a competent reader would actually do if they copied the example.

Do not claim execution unless the command or configuration was actually run in an appropriate environment and evidence is available. Label desk review, parser validation, lab execution, vendor-documented example, and inferred behavior separately.

## Required workflow

1. Establish the publication baseline.
   - Record title, edition/article identity, source file/package, target product/platform versions, operating system or shell where relevant, and review date.
   - Hash the reviewed source or record another stable identifier when practical.

2. Inventory 100 percent of material examples.
   - Include commands, scripts, API calls, code/config blocks, registry edits, SQL, YAML/JSON/XML, manifests, firewall examples, paths, service operations, destructive maintenance steps, and numbered procedures containing copyable values.
   - Do not sample when the user requests publication verification.
   - Run `scripts/inventory_examples.py` for Markdown/HTML/text inputs when useful, then manually reconcile the inventory against the rendered/public artifact.
   - Assign stable IDs `EX-001`, `EX-002`, and so on.

3. Classify each example before evaluating it.
   - `read-only`: queries, status checks, inventory commands.
   - `state-changing`: modifies configuration or runtime state.
   - `destructive`: deletes, overwrites, resets, formats, revokes, truncates, or can strand service.
   - `security-sensitive`: changes identity, credentials, ACLs, firewall, encryption, trust, certificates, or secrets.
   - `recovery-sensitive`: affects backup, restore, replication, failover, failback, retention, immutability, or recovery state.
   - Multiple classifications may apply.

4. Verify every material claim in the example.
   Use `references/verification-matrix.md`.
   At minimum verify:
   - command/tool/module/API name and syntax;
   - product/version/edition/platform applicability;
   - required role, privilege, module, package, path, feature, or prior state;
   - parameter meaning, defaults, units, quoting, case, escaping, indentation, and ordering;
   - placeholders and sample values are unmistakably safe to replace;
   - command side effects and scope;
   - expected success signal/output;
   - meaningful failure signal or validation check;
   - rollback/recovery guidance when the action changes state and rollback is realistic;
   - destructive/security/recovery warnings where omission could mislead a reader;
   - surrounding prose does not overstate what the example proves.

5. Use the strongest available verification method.
   Preferred order depends on the claim:
   - actual lab execution against the stated version when safe and available;
   - official vendor/upstream documentation for exact syntax and supported behavior;
   - local parser/linter/schema validation for syntax/structure;
   - authoritative standards or API schemas;
   - desk review only when stronger proof is unavailable.

   Never execute destructive, credential-changing, externally impactful, or environment-specific commands merely to satisfy the review. Build a safe lab test or leave the item unverified.

6. Record evidence status for every example.
   Use exactly one terminal status:
   - `PASS_VERIFIED`: every material claim is verified and no publication-blocking safety issue remains.
   - `FAIL_INCORRECT`: one or more material claims are wrong.
   - `FAIL_UNSAFE`: the example can cause material harm because required constraints, warnings, prerequisites, or recovery information are absent or wrong.
   - `FAIL_AMBIGUOUS`: a competent reader could reasonably execute the wrong thing because scope, placeholders, order, context, or applicability is unclear.
   - `BLOCKED_EVIDENCE`: a material claim cannot be verified responsibly.
   - `NOT_EXECUTABLE`: illustrative/pseudocode only, clearly labeled as such; still verify that it does not falsely imply supported syntax.

   There is no conditional publication pass for a material example.

7. Cross-check context.
   - Compare the example to prose, captions, tables, screenshots, diagrams, prerequisites, version statements, and source notes.
   - Flag examples that are technically valid in isolation but wrong for the surrounding scenario.
   - If one correction changes a command, parameter, output, or sequence, mark dependent examples and explanatory text for regression.

8. Produce the verification package defined in `references/output-contract.md`.
   - `example-inventory.csv`
   - `example-verification.csv`
   - `example-verification.json`
   - `example-verification-report.md`

9. Apply the publication gate.
   - Overall `PASS` requires 100 percent inventory coverage and every material example to be `PASS_VERIFIED` or legitimately `NOT_EXECUTABLE`.
   - Any incorrect, unsafe, ambiguous, or evidence-blocked material example makes the overall result `FAIL`.
   - A publication with no executable/copyable examples must still produce a zero-example PASS evidence set when this verifier is a required gate.

10. Reverify after change.
   - Any edit to an example, its prerequisites, target version, surrounding procedure, screenshot, output, or related technical claim invalidates the affected verification.
   - Preserve prior evidence as historical; do not silently reuse it as current proof.

## P1 ShellCheck parser/static evidence

When the inventory contains Bash/POSIX-compatible shell code, use the installed `software-cli-preflight` skill's bundled **ShellCheck 0.11.0** as one real syntax/static validation method. Export each complete code block or script to a temporary `.sh`/`.bash` file with a documented original source-line mapping, preserve the exact bytes and source/extract identity, run the offline check, and verify the report's exact-source hash after edits. Do not scan PowerShell, CMD, Python, YAML, SQL, or prose as shell code. A ShellCheck PASS is only static evidence: independently verify commands' target OS/version, prerequisites, side effects, rollback, and surrounding prose. See `references/p1-cli-preflight-adoption.md`.

## Safety rules

- Never normalize a dangerous command into something more convenient without explicitly recording the behavioral change.
- Never replace an environment-specific value with a plausible invented production value.
- Prefer documentation IP ranges, example domains, obviously fictional object names, and explicit placeholders.
- Flag commands that disable security controls, bypass verification, weaken TLS, erase data, reset clusters, alter quorum, revoke identity, expose secrets, or bypass supported workflows.
- Require an explicit boundary between demonstration and production guidance.
- If a command is only valid in a lab, say so in the publication evidence and recommend visible reader-facing labeling when needed.

## Publication integration

This verifier is intended to be consumed by both article and book pipelines. Controllers/publishers should treat its PASS evidence as independent technical assurance, not as a replacement for broader architecture review, fact checking, visual verification, or proofing.

Read `references/verification-matrix.md` for the claim checklist and `references/output-contract.md` for exact deliverables.
