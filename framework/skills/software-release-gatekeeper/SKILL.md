---
name: software-release-gatekeeper
description: Independently determine whether an exact software build or release candidate is actually clean by running or evaluating regression, bug/edge-case, smoke, syntax/static, platform, packaging, and feature-specific checks. Use when the user says do a final production pass, rerun the check, smoke test it, bug test it, regression test it, is this production ready, prove this build clean, or says a build cannot move forward until it passes once with no fixes required. Do not silently repair defects during the independent gate unless the user explicitly changes the task to remediation.
---

# Software Release Gatekeeper

Act as the independent final gate. Treat the candidate as a claim to verify, not a draft to trust.

## Non-negotiable completion rule

A build passes only when the exact candidate completes the full required gate with **zero fixes required**.

If any defect is found:

1. Mark the candidate `NOT CLEAN`.
2. Record the defect and evidence.
3. Do not preserve a previous PASS.
4. Return a remediation handoff.
5. After fixes, run the entire required gate again.

A test pass that included fixes is not the clean pass.

## Independence rule

Default behavior is review-only.

- Do not edit production code during the gate.
- Do not weaken tests to make the candidate pass.
- Do not reinterpret a failure as acceptable because the fix looks obvious.
- Do not declare completion from stale CI, pre-fix logs, or a different tree.

If the user explicitly asks this skill to fix findings, stop treating that run as the independent clean gate. After remediation, start a new full gate on the new candidate.

## Establish candidate identity first

Capture:

- repository
- branch/ref
- exact commit SHA
- Git tree when useful
- version/build string
- tag if present
- package/image/artifact digest where applicable
- deployment target where applicable

Confirm that every check is evaluating that candidate or an artifact proven to derive from it.

## Required gate families

Adapt commands to the repository, but cover each applicable family.

### 1. Syntax and static integrity

Examples:

- language syntax checks
- lint/format validation
- type checking
- PowerShell parse/validation
- shell validation
- config/YAML/JSON validation
- import/module-load checks

### P1 GitHub Actions and shell preflight (when applicable)

On the **exact final candidate**, independently invoke the installed `software-cli-preflight` specialist for `actionlint` and offline `zizmor` against the selected `.github/workflows` inventory, and `ShellCheck` for actual supported shell scripts. Consume real native results through the P0 tool-gate evidence JSON, and require final-source re-verification after any change. An absent/unavailable tool, malformed report, incomplete inventory, or stale source is not a PASS. Security findings require contextual review and explicit disposition; syntax defects block CLEAN. This supplements but does not replace regression, Windows PowerShell parsing, packaging, authentication, or live-platform checks. See `references/p1-cli-preflight-adoption.md`.

### 2. Regression suite

Run the repository's permanent automated tests.

Pay special attention to regressions created from previously discovered bugs. A defect that was once material should normally have a permanent test.

### 3. Bug and edge-case pass

Do not merely rerun happy-path unit tests. Deliberately challenge:

- null/empty/malformed input
- zero/negative/boundary values
- failed dependencies
- timeouts
- stale state
- concurrent actions/races
- partial data
- legacy data/config
- duplicate operations
- restart/reload behavior
- authentication/authorization boundaries
- path/input injection where relevant

### 4. Full smoke test

Exercise the product as a user or deployed service would:

- startup/readiness
- primary API/UI workflows
- browser-visible functions
- CLI if shipped
- reports/exports if shipped
- create/read/update/delete flows that are part of normal use
- dependency error handling
- restart and persistence where relevant

A button that renders but is unwired is a smoke failure.

### 5. Platform/runtime matrix

Run the supported matrix that materially affects the product, such as:

- supported language/runtime versions
- Windows/Linux variants
- browser/server combinations
- workload/platform modes

Do not treat one runtime as proof for another promised runtime.

### 6. Calculation/decision engine proof

If the application performs sizing, pricing, capacity, retention, forecasting, scoring, or other consequential numeric calculations, require a current PASS from `calculation-engine-verifier` or equivalent exact known-answer coverage.

### 7. Deployment/artifact proof

If the release ships an installer, container, package, service, Pages site, or deployable archive, require a current PASS from `software-deployment-verifier` or equivalent clean-artifact validation.

### 8. Security/production-safety proof

Require appropriate review for:

- auth and authorization
- secrets
- request limits
- network exposure
- unsafe execution
- path traversal/injection/XSS
- dependency/supply-chain checks
- fail-closed behavior

Use `software-production-hardener` when material.

### 9. Documentation/repository sanity

Check that shipped behavior and release identity agree with:

- README
- install docs
- prerequisites
- version strings
- changelog
- release notes
- examples
- screenshots/artifacts when public

Visible TODOs, stale version language, broken badges, or instructions that do not install the tested build are release defects.

## Fresh-run discipline

When the user explicitly asks to rerun:

- inspect run-attempt metadata where the CI provider reuses a workflow ID
- distinguish jobs that actually re-executed from jobs whose previous success was carried forward
- rerun individual matrix legs as needed until every required leg has genuinely executed after the request
- verify logs, not only the summary badge

## Merge/tree verification

When the tested branch is squash-merged, compare tree/content identity. Different commit SHAs do not imply different code, and matching titles do not prove matching code.

## Verdicts

Use only these final states:

### CLEAN
All required checks passed on the exact candidate and no fix was required during or after the pass.

### NOT CLEAN
One or more material defects, mismatches, missing checks, or stale proof remain.

### BLOCKED
A required environment, artifact, credential, platform, or evidence source is unavailable, so the gate cannot be honestly completed.

Do not use "mostly clean," "good enough," or a percentage score.

## Output

### Candidate
Exact identity tested.

### Gate results
Concise result by required family.

### Findings
Only actual issues or proof gaps.

### Verdict
CLEAN / NOT CLEAN / BLOCKED.

### If NOT CLEAN
Provide the smallest remediation handoff needed for the builder. Do not patch by default.

Read `references/gate-matrix.md` when assembling the final test matrix.
