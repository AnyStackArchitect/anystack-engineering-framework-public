---
name: run-through-rea
description: "Run an evidence-backed software investigation when the user says 'run through REA', 'run this through REA', 'REA pass', or '$run-through-rea'. Use an authorized, configured REA MCP connection to inspect authorized executables, installers, libraries, .NET assemblies, JavaScript/Electron bundles, SQLite snapshots, and binary/build comparisons on the analysis worker. Record artifact identity, scope, REA Evidence, findings, uncertainty, and next actions. Do not trigger for ordinary source review or claim REA analysis if the remote MCP tools were unavailable."
---

# Run Through REA

Turn the user's phrase **"run through REA"** into a scoped, evidence-backed inspection of a specific software target. Act as the investigation orchestrator; REA is the analysis engine, not a release-approval authority. Default to static inspection only.

## 1. Resolve the request

1. Identify the artifact, app, version pair, or narrow engineering question from the current request and context. Examples: an application installer, its bundled components, a log-analysis application build, a DLL, an ELF executable, a JavaScript bundle, or two releases to compare.
2. Prefer the named target over a guessed repository-wide sweep. If the user says only "run through REA" and exactly one previously selected target is apparent, use that target. If no target is identifiable, ask one direct target question.
3. Require that the user owns or is authorized to inspect the target. Keep external/customer artifacts and secrets outside public repositories and AI-visible outputs.
4. Identify the answer sought: composition, dependencies, suspected behavior, feature trace, unexpected release delta, or general baseline. For a general request, produce a useful bounded baseline instead of an exhaustive dump.

## 2. Establish the actual REA connection

1. In **Codex**, prefer the recipient's explicitly configured REA MCP server (example alias `rea-analysis`). Verify the actual host, executable, provider and versions; the example is not a live registration. Inspect the currently available MCP tools; do not guess tool namespaces or argument schemas.
2. Call `binary_session` with `{}` through that server first. Record the **observed**, not assumed, version, provider availability, and warnings. Prior tool inventory is not proof that this session works.
3. The remote REA process reads **the analysis worker filesystem paths**. A Windows drive path, user-upload, and GitHub URL are not automatically remote files. If not staged, ask for approval before copying, downloading, cloning, or exposing the artifact; name the destination and privacy implications. Use approved authenticated transfer and verify source/destination SHA-256. See [Target routing and staging](references/rea-routing.md).
4. If the current ChatGPT or Codex runtime cannot reach the REA MCP server, explicitly say **REA NOT RUN — tool access unavailable**. Do not label ordinary source inspection or hypothetical CLI commands as a REA pass. Offer the smallest actionable reconnection or local Codex route.
5. If MCP connectivity fails, do not change registered servers or install/upgrade tools on the user's behalf unless separately requested. Report the exact failure.

## 3. Select the smallest useful REA workflow

Read [REA workflow routing](references/rea-routing.md) for tool choices, analysis coverage, and target-specific limits.

1. Establish the target's actual format and identity using the appropriate tool (`inspect_artifact` where useful). Preserve SHA-256, path, time/version, and the tool's Evidence ID if returned.
2. Match capability to target. Examples: `analyze_javascript_application` for extracted JavaScript/Electron; `inspect_managed_artifact` plus targeted `inspect_managed_members` for PE/CLI assemblies; `open_binary` with `provider_id: "ghidra"` followed by relevant native inspections for supported binaries; `inspect_sqlite_database` for a user-supplied snapshot.
3. For installers or application ZIPs, inventory the package and inspect selected components. **Do not claim that inspecting a package proves clean installation, correct permissions, or actual runtime behavior.**
4. For two versions, verify both identities and use a compatible REA comparison workflow only when its source/coverage requirements are met. If comparison coverage is partial, do not claim equality or absence.
5. Prefer `detail: "summary"` where supported, and use retained Evidence with `inspect_analysis_view` for targeted pages instead of emitting megabytes of data. Preserve source-bound evidence references.
6. Never substitute synthesized pseudocode for original source. Distinguish source facts, static derivation, hypothetical behavior, and runtime observations.

## 4. Bound authority and side effects

- **Default: static, read-only analysis.** Do not run the target executable or installer; launch browser/desktop scenarios; attach/inject into a process; capture live traffic; mutate a device; patch binaries; alter Ghidra metadata; install prerequisites; or run third-party code merely because a tool exists.
- Before any active/dynamic step, describe exact target, environment, execution authority, possible changes, and evidence to capture; require explicit user authorization. Run suspect software only in a separate least-privileged disposable analysis environment, never on production hosts or the trusted GitHub runner.
- Check REA tool effect information; an MCP tool being exposed does not make it safe or necessary. Session evidence recording and local files may still have effects.
- Never stage credentials, private keys, unredacted support bundles, customer binaries, databases, or sensitive logs unless specifically authorized and a safe handling boundary is established. Never publish raw evidence to a public repository.
- Avoid automatic GitHub pushes, releases, code changes, or pass/fail gate attestations. REA findings may inform existing review, hardening, test, and independent release workflows but never replace them.
- Close analysis sessions opened by this invocation when complete; preserve user-owned files and evidence. Do not delete staged artifacts without explicit instruction.

## 5. Deliver the report

Follow [Report contract](references/report-contract.md). Keep the answer compact but auditable:

- **Status:** `REA ANALYSIS COMPLETE`, `REA PARTIAL`, or `REA NOT RUN` (a completed pass does **not** mean the software passed a release gate).
- **Target and provenance:** exact artifact/version, Rocky path and SHA-256 when observed, REA/server and provider versions; identify missing facts.
- **Scope and coverage:** what REA inspected and did not inspect, static vs. observed runtime, incomplete coverage and limits.
- **Findings:** evidence-backed observations and severity/impact when warranted; for each material claim cite tool name, Evidence ID, relevant symbol/module/offset, and why it matters.
- **Unknowns and next action:** highest-value follow-up test or comparison; avoid invented findings.

If no material issue appears, say **"No material issue identified in the inspected scope"**, not "clean," "secure," or "production ready." Do not call the skill successful until a real REA tool returned actual target-related Evidence.
