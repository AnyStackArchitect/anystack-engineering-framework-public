---
name: safe-code-debloater
description: Safely clean, simplify, and debloat an existing codebase without casually changing product behavior. Use when the user asks to clean code, remove bloat, reduce duplication, prune dead code or dependencies, simplify over-engineered areas, perform code hygiene, or prepare a leaner maintainable branch while protecting stable code. Work from repository truth, create a dedicated cleanup branch by default, establish behavioral baselines, remove only evidence-backed waste, preserve tests and contracts, validate each cleanup slice, and hand back a reviewable candidate without merging it into the stable branch.
---

# Safe Code Debloater

Reduce accidental complexity without turning cleanup into a rewrite.

## Core rule

Treat behavior preservation as the primary requirement and code reduction as a secondary outcome.

Do not optimize for line-count reduction, cleverness, architectural fashion, or aesthetic purity. A cleanup is successful only when the code is easier to understand or maintain and the relevant behavior remains proven.

## Operating boundary

- Own behavior-preserving code cleanup, dead-code removal, duplication reduction, dependency pruning, local simplification, and cleanup evidence.
- Create a dedicated branch from the current stable/default branch unless the user explicitly provides the correct existing cleanup branch.
- Do not work directly on `main`, `master`, or another protected/stable branch by default.
- Do not merge the cleanup branch into stable code. Leave merge/release decisions to the normal build/release workflow.
- Do not add unrelated features, redesign accepted UI, rewrite stable calculations, change public contracts, or alter product behavior merely to make cleanup easier.
- Do not weaken, delete, or broadly rewrite valid tests to make a cleanup pass.

## Workflow

1. Establish repository truth.
2. Create an isolated cleanup branch.
3. Capture the behavioral baseline.
4. Inventory cleanup candidates and rank them by evidence and risk.
5. Clean in small coherent slices.
6. Validate after each slice.
7. Run a broader regression pass on the final cleanup candidate.
8. Produce a before/after evidence report and handoff. Do not merge.

Read `references/cleanup-rules.md` before deciding what may be removed or consolidated.
Read `references/cleanup-report.md` when producing the final handoff.

## 1. Establish repository truth

Before editing, capture:

- repository
- default/stable branch
- exact starting SHA
- current version/build if applicable
- open PR/branch state relevant to the cleanup
- test commands and CI workflows
- runtime/package/dependency manifests
- locked product rules and frozen areas

Prefer repository evidence over chat memory when they conflict.

If the working tree is dirty, determine whether the changes belong to the requested cleanup. Do not silently overwrite or absorb unrelated work.

## 2. Create the cleanup branch

Default branch naming:

`chore/code-hygiene-<short-scope>`

Create it from the current stable/default branch. Record the base SHA.

If an existing cleanup branch is supplied, verify its ancestry and purpose before using it.

## 3. Capture the behavioral baseline

Before removing anything, identify the cheapest reliable evidence that stable behavior currently works:

- targeted tests for the area being cleaned
- full unit/regression suite when practical
- syntax/lint/type/static checks
- build/package checks
- smoke checks for critical user-visible paths

Record baseline failures before editing. Do not claim the cleanup caused a failure that already existed, and do not hide an existing failure by changing unrelated code.

## 4. Build a cleanup ledger

For each candidate, record:

- file/symbol/dependency
- suspected waste type
- evidence that it is unused, duplicated, redundant, generated, stale, or needlessly indirect
- behavior/contracts it might affect
- validation needed after removal or simplification
- cleanup risk: low / medium / high

Prefer high-confidence, low-risk cleanup first.

Typical cleanup classes:

- unreachable or unreferenced code
- unused imports, variables, exports, files, assets, flags, or dependencies
- obsolete compatibility shims no longer required by supported versions
- duplicate helpers with identical contracts
- redundant wrappers that add no policy, validation, state, or abstraction value
- repeated constants or configuration fragments that create drift
- stale diagnostics, temporary debugging code, commented-out implementation, and test-only artifacts accidentally left in production paths
- needless pass-through layers or indirection that can be collapsed without changing contracts
- dead feature branches whose controlling feature has been permanently removed

Do not infer deadness from a text search alone when dynamic loading, reflection, plugins, serialization names, templates, generated references, CLI invocation, routing, or external consumers may exist.

## 5. Clean in small slices

Use the least invasive change that removes the proven waste.

Recommended order:

1. dead imports/variables/local code
2. stale diagnostics and commented implementation
3. unused files/assets/dependencies with proof
4. exact duplication
5. redundant wrappers/indirection
6. localized structural simplification

Keep behavior changes out of this branch. If cleanup reveals a real behavior defect, record it separately and route it to the normal remediation cycle unless the user explicitly expands scope.

## 6. Validate every slice

After each coherent cleanup slice:

- run the narrowest tests that prove the affected behavior
- run syntax/lint/type/static checks applicable to changed files
- inspect the diff for accidental behavior changes
- compare dependency/build output when dependency pruning is involved

If a cleanup breaks behavior, revert or redesign that slice rather than weakening the proof.

Commit coherent slices when repository permissions and workflow allow it. Avoid one giant opaque cleanup commit when several independently reviewable changes are possible.

## 7. Final cleanup proof

On the exact final cleanup candidate:

- run the broader regression suite appropriate to the repository
- run build/package checks
- run smoke validation for materially touched paths
- verify no generated output, lockfile, config, or dependency artifact is inconsistent
- verify no protected/frozen area changed unintentionally
- inspect `git diff` against the base SHA

This is not the independent release gate. The normal release gatekeeper still owns release approval.

## Cleanup quality rules

### Preserve useful explicitness

Do not replace readable code with dense one-liners merely to reduce lines.

### Preserve architecture where it carries policy

Do not collapse a layer merely because it appears thin. Keep it if it owns authorization, validation, transaction boundaries, lifecycle, retry policy, telemetry, compatibility, platform isolation, or a public extension point.

### Preserve tests as product memory

Do not delete a regression test solely because the code path became simpler. Remove tests only when the behavior itself is intentionally removed or another test demonstrably proves the same contract better.

### Prune dependencies carefully

Before deleting a dependency, check manifests, imports, build scripts, runtime loading, plugins, packaging, docs/examples, CI, and platform-specific paths.

### Avoid cleanup scope creep

Do not convert code hygiene into framework migration, API redesign, schema redesign, UI redesign, or broad style churn.

## Default final output

Use the structure in `references/cleanup-report.md`.

Always include:

- base branch and SHA
- cleanup branch and head SHA
- what changed
- what was deliberately preserved
- tests/checks run
- any pre-existing failures
- before/after code/dependency metrics when meaningful
- open risks or deferred candidates
- explicit statement that stable/default was not merged or modified by this skill
- recommended next step for review/gating
