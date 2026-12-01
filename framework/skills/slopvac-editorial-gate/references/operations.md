# SlopVac offline execution and integration

## What ships and what gets executed

The skill includes unmodified SlopVac **2.11.0** source and its pinned Python dependencies for **GIL-enabled CPython 3.13 on Linux x86-64**. Provision that interpreter through an approved host toolchain. Obtain the separately approved [Vale v3.24.0 Linux archive](https://github.com/vale-cli/vale/releases/tag/v3.24.0) and keep it outside the skill directory.

```sh
export ANYSTACK_VALE_ARCHIVE=/absolute/path/to/vale_3.24.0_Linux_64-bit.tar.gz
python3.13 scripts/preflight_runtime.py --out /path/to/qa/slopvac-preflight.json
```

The wrapper checks the archive and executable SHA-256 pins in `assets/offline-manifest.json`, stages Vale in a private temporary directory, and launches the bundled source with `-I -S`. Missing or changed assets, an unsupported OS or interpreter, or a failed version probe block execution. Provisioning is separate from the offline lint run. The explicit `--no-bundle` and `--cli` paths select a different runtime. Any `uvx` fallback requires separate authorization.

## Early runtime preflight

```bash
python3.13 scripts/preflight_runtime.py --out /mnt/data/qa/slopvac-runtime-preflight.json
```

Requires GIL-enabled CPython 3.13 on Linux x86-64. It checks the source, dependency, and archive hashes and verifies SlopVac and Vale with local version probes. Reports `launcher_python`, `runtime_python`, `python_selection` and the selected executable. A temporary executable path is evidence of the completed invocation, not a reusable installation. `READY` is only environmental readiness. `BLOCKED_RUNTIME` is an early integration stop, not a failed prose score. No network or article content is involved in the preflight.

## Default commands

Run from this skill folder or use its absolute script path:

```bash
python3.13 scripts/run_gate.py --profile normal --report-dir /mnt/data/slopvac-check /mnt/data/article.md
python3.13 scripts/run_gate.py --profile strict --report-dir /mnt/data/runbook-check /mnt/data/runbook.md
python3.13 scripts/run_gate.py --profile relaxed --report-dir /mnt/data/social-check /mnt/data/post.md
python3.13 scripts/run_gate.py --profile normal --mode code-comments --report-dir /mnt/data/comments-check /repo/src
```

For extracted ZIPs, use the canonical Markdown source once, not generated Ghost HTML or stale copies of the same article. For DOCX/PDF first extract text to Markdown with a clear extraction record. Do not treat exported line numbers as DOCX/PDF page numbers. For TOML, the full runtime only considers relevant comments.

If a reviewed `slopvac.toml` exists, include `--config /path/to/slopvac.toml`. Do not run `slopvac init` or `--fix` on original content. To inspect a rule use bundled source YAML or the pinned CLI in a controlled shell.

## Evidence and semantics

`gate-summary.json` contains the wrapper status, actual SlopVac and Vale versions, engine source (`bundled-offline`), input file SHA-256, explicit document/unchecked counts, upstream return code, the check's exact selected profile, and hash-verification evidence. `slopvac-report.json` is the raw upstream report and is not recomputed by the skill. Never present a simulated test report as upstream evidence.

- `PASS`: exit 0; selected configured enforced checks passed, actual document(s) reported, Vale verified, `unchecked=[]`. Advisory suggestions may remain. Not a technical publication approval.
- `FINDINGS`: exit 1; full selected checks ran but quality gate did not pass. Keep severity/rule detail; do not interpret as AI-author likelihood.
- `INCOMPLETE`: exit 2; report indicates unchecked selected rules, missing mandatory documents, or missing Vale coverage.
- `NOT_EXECUTED` / `ERROR`: executable missing/incompatible/tampered, invalid JSON, timeout, or process failure.

Do not optimize the numeric score at the expense of the author's argument, facts, tone, vendor terms, or necessary complexity. Review each issue. Record corrected, intentionally retained, and evidence-required findings. Work on a copy, diff, then rerun the same exact profile. After factual edits reopen corresponding independent review and downstream publication gates.

## Acceptance tests

```bash
python3.13 -m unittest discover -s tests -v
```

The suite includes the original stubbed launcher contract and separate *real* offline engine acceptance: a known-bad AI-residue fixture triggers `ai-residue.chat-leakage`; an innocuous backup sentence passes configured mandatory checks; inputs remain immutable; offline assets tampering fails before lint. The acceptance tests do not publish articles or make a production release claim. Run the actual uploaded article through the wrapper before calling the environment provisioned.

## AnyStackArchitect integration contract

The publishing workflow must call this skill **after draft and voice verification, before first independent review and Ghost assembly**. Record SlopVac results and triage decisions outside the release ZIP unless its package contract explicitly includes them. No silent rule suppressions; if the tool cannot execute in this environment, mark this new editorial gate blocked instead of silently substituting a manual cleanup. The publisher's existing claim, technical-example, source/link, graphics, rights, consistency, disclosure, and independent-review gates remain in force. Installing this skill does not rewrite the publisher skill automatically; that requires its own reviewed skill update.

## Privacy, licensing, portability

Normal bundled CLI processing is local to the executable environment. It does not send article content to a third party; do not infer guarantees about different SlopVac versions or alternate runtimes. Reports may contain excerpts of unpublished content. Do not upload those to a third party without authorization. Assets include vendored native `.so` modules for Linux CPython 3.13. The Vale executable is provisioned separately. File/manifest hashes detect package tampering but are not digital signatures; the included SlopVac source matches the pinned PyPI distribution. Vale's archive hash matches the official v3.24.0 GitHub asset `sha256:` digest.
