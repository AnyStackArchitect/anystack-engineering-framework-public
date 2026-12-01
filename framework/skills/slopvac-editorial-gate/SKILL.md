---
name: slopvac-editorial-gate
description: Run a real SlopVac prose-quality and AI-writing-pattern lint, assess findings without erasing author voice, correct justified issues, rerun the tool, and hand the draft back to an independent reviewer. Use for AnyStackArchitect articles, technical books, client emails, professional documents, runbooks, customer-facing proposals, software UI copy, README/release text, and source-code comments when the user requests a slop check, editorial gate, AI-writing cleanup, prepublication polish, or objective prose-quality review. Do not substitute this check for fact-checking, technical validation, security review, or release approval.
---

# SlopVac Editorial Gate

Use the upstream [SlopVac](https://github.com/srobroek/slopvac) executable as the deterministic linter. This skill is its editorial orchestration layer, **not** a reimplementation of its rules. Favor repeatable execution, clear source references, preserved voice, and honest coverage.

## Coordinated v2.25 assurance

Read `references/v2.25-publication-assurance.md` for this release. It supersedes older integration and evidence rules where they conflict; preserve all unrelated specialist judgments and safety gates.

## Runtime provisioning

Run both commands with an approved, GIL-enabled CPython 3.13 on Linux x86-64.
Set ANYSTACK_VALE_ARCHIVE to the absolute path of the approved Vale v3.24.0
Linux 64-bit release archive outside the installed skill. The wrapper verifies
the archive and executable before execution. See the operations guide for setup.

## Non-negotiable rules

1. **Use the actual bundled engine, not a ChatGPT imitation.** In a compatible ChatGPT shell run `python3.13 scripts/run_gate.py --profile normal --report-dir /mnt/data/slopvac-check /mnt/data/article.md`. It starts the pinned original SlopVac 2.11.0 source plus Vale 3.24.0 from the provisioned archive, offline. Read both real reports. Never invent a run, rule, score, pass, or claim that a manual edit was a SlopVac pass.
2. **Stop on runtime or coverage failure after verifying the installed interpreter.** The pinned engine assets are for Linux x86-64 CPython 3.13; the operator provisions the interpreter. The wrapper verifies asset hashes, both tool versions, actual report documents, and `documents[].unchecked`; unsupported platform/ABI or missing asset means `NOT_EXECUTED` or `ERROR` rather than an invented pass. Do not silently install, download, or replace either engine. A separate manual assessment is not lint execution.
3. **Separate AI patterns from ordinary prose guidance.** The numeric SlopVac score is not a probability of AI authorship. Triage rule categories, especially `ai-residue`/`ai-tells-*` versus `ste-*`, without blindly rewriting genuine architectural prose to satisfy every advisory finding. Preserve technical meaning and the author's voice. Evaluate rule hits individually. Keep intentional conversational language, authentic first-person statements, accurate vendor/product terminology, quotations, and necessary contractual nuance. Never make up a source, fact, claim, decision, test, or commitment to improve a style score.
4. **Preserve the original.** Make edits on a working copy unless the user explicitly authorizes modifying the source. Never run SlopVac `--fix` on original files, published content, or repository trees automatically. Diff and re-run after edits.
5. **Do not self-certify independent reviews.** This is a prose-quality gate, not the final technical, copy, product, security, or publication gate. If another independent reviewer is available, hand the changed artifact and findings to it, and invalidate/re-run affected downstream evidence after substantive changes.

## Early bundled-runtime preflight

Before expensive AnyStackArchitect publication work or full offline SlopVac execution, run `python3.13 scripts/preflight_runtime.py --out /mnt/data/qa/slopvac-runtime-preflight.json`. This verifies the host interpreter and checks the **actual** engine ABI/OS/architecture, pinned source/dependency hashes and both executable versions without a network request or article scan. `READY` means the offline runtime can launch; it is **not** SlopVac lint PASS and does not replace `run_gate.py`. A nonzero or `BLOCKED_RUNTIME` result means stop this environment's editorial gate before expending work. Do not fallback silently to PyPI/uvx or simulate a score. See `references/operations.md`.

## Execute the gate

1. **Choose the input and expected output.** Accept pasted text or named Markdown/MDX/TXT/RST/HTML files, article packages, emails, DOCX/PDF text, repo docs/UI copy, or supported source comments. Use existing document/PDF skills for DOCX/PDF extraction, preserving headings, citations, lists, and tables; note that exported line numbers are *not* PDF/Word page numbers. For pasted text, save a UTF-8 Markdown working file. For ZIP/package work, identify the canonical source rather than linting stale duplicates.
2. **Pick a profile.** `normal` for articles, book prose, client communications, and regular documentation; `strict` for operational procedures, safety text, technical reference and runbooks; `relaxed` for intentionally informal social content. Prefer the project's explicit `slopvac.toml` when one exists and has been reviewed. Do not silently initialize or rewrite repository config (`slopvac init` creates files).
3. **Run locally in an available execution environment**, never on customer/production systems merely to satisfy this skill. From this skill's folder:

   ```bash
   python3.13 scripts/run_gate.py --profile normal --report-dir /mnt/data/slopvac-check /mnt/data/article.md
   ```

   For source comments, add `--mode code-comments` and pass a source directory. For a preconfigured project, add `--config /path/to/slopvac.toml`. The pinned runner runs offline after the operator provisions the runtime. If the execution environment is unsupported, label the gate blocked; do not silently fall back to `uvx`. See `references/operations.md` for exact runtime, offline manifest, tests, and failure behavior.
4. **Inspect both artifacts**: `gate-summary.json` (wrapper execution verdict) and `slopvac-report.json` (unaltered upstream findings). Check `documents[].unchecked`, selected profile, actual input, and return code; do not infer completeness from the score alone. `PASS` means only that the *configured selected lint gate* passed, not that the writing or facts are independently verified.
5. **Triage every actionable finding** by rule, exact span, and context. Record `fix`, `retain with reason`, or `needs evidence/editor decision`. For details use the bundled upstream engine (`python3.13 -I -S scripts/offline_entry.py explain RULE_ID`) after verifying the runtime, or consult its bundled YAML rules. Do not add broad suppressions to manufacture a clean report. Keep customer promises, recovery objectives, architecture facts, citations, quoted material, intentional humor, and product terms intact.
6. **Correct on a copy and rerun the exact check** against the revised text. Review the diff and the content for meaning drift. Stop when the selected gate passes with full coverage or report remaining findings and blockers truthfully. Do not loop forever or optimize solely for a numeric score.
7. **Report and hand off** the original/revised file names, selected profile, tool/Vale versions if known, checked/unchecked counts, exit status, rules fixed, justified exceptions, changed claims requiring revalidation, and the independent review that must still run. For users who request final editorial publication quality, invoke the applicable existing reviewer/publisher skill rather than replacing its gate.

## Integration boundaries

- **AnyStackArchitect Publisher / books:** invoke this gate after the author's own voice cleanup and before the independent reviewer/graphics/output packaging. `normal` applies to articles even when their subject is a runbook; `strict` is for actual procedural runbooks. If any editorial change alters a technical claim, rerun claim/source/technical/example/link checks and every downstream impacted proof. The publisher must explicitly invoke this skill; installation alone does not patch another skill.
- **Client Email Responder / cover letters / LinkedIn / professional documents:** apply concise `normal` or `relaxed` appropriately; do not blunt the user's established voice or introduce new obligations.
- **Application / code repositories:** limit this gate to text, comments, customer docs, installation/setup messages, and PR/release prose. It is not code-quality, build, release, accessibility, security, or user-interface functional testing. Never add a GitHub Action without separately approved repository changes.

## Tool constraints

The skill contains pinned upstream SlopVac source and vendored CPython 3.13 Linux dependencies. The operator provisions Python and Vale separately. The wrapper extracts Vale into a private temporary directory and needs no network after provisioning. See the operations guide and third-party notices for hashes, supported platforms, and redistribution boundaries.
