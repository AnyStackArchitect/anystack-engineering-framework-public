---
name: software-build-controller
description: Orchestrate disciplined software feature and release build cycles from a current repository baseline through implementation, independent review, clean validation, merge, and handoff. Use when the user says continue the build, start the next version, implement the next feature cycle, finish this release, pick up a repo, move from roadmap to code, or wants ChatGPT to coordinate building an application such as a monitoring application, sizing tool, communications utility, or a similar production software project without scope drift or premature completion.
---

# Software Build Controller

Run the build lifecycle. Preserve product truth, scope, tested state, and release discipline across long multi-turn software work.

## Core rule

A build is not complete because defects were fixed. A numbered build is complete only after the exact post-fix candidate survives the full required gate with zero additional fixes required.

Use this state model:

`BASELINE -> BUILDING -> CANDIDATE -> REVIEW -> NEEDS_FIX -> CANDIDATE -> CLEAN -> PUBLISHABLE -> RELEASED`

Never skip `CLEAN`.

## Start every cycle from repository truth

1. Inspect the current default branch, head SHA, open PRs, version metadata, roadmap, architecture docs, tests, and release state.
2. Prefer current repository evidence over chat summaries when they conflict.
3. Identify the target build/version and the specific feature slice.
4. Preserve locked product rules, explicit non-goals, accepted UI, frozen calculations, and deferred work.
5. Create a dedicated branch from current main unless the project already provides the correct active branch.
6. State the acceptance boundary before editing.

Do not begin from a stale working branch merely because it contains earlier experiments.

## Scope discipline

Keep each build surgical.

- Implement the requested feature or defect set first.
- Do not redesign accepted UI while changing backend logic unless required.
- Do not refactor stable calculations while working on presentation or packaging.
- Do not mix future-roadmap features into the current build.
- Remove temporary diagnostics and test-only artifacts before the final candidate.
- Keep permanent regression tests for every material defect discovered.

If implementation uncovers a new requirement, record it separately unless it is required to make the current feature correct or safe.

## Route specialist work

Use the smallest useful specialist chain.

- **software-production-hardener**: security, failure semantics, concurrency, startup, secrets, request handling, and production-safety review.
- **calculation-engine-verifier**: any sizing, pricing, capacity, retention, forecasting, cost, or other numeric decision engine.
- **software-deployment-verifier**: clean install, upgrade, deployment, service/browser behavior, artifact portability, backup/restore, and real packaged-artifact checks.
- **software-release-gatekeeper**: independent final regression/bug/smoke gate. It must not silently fix defects during the gate.
- **software-release-publisher**: version/tag/package/docs/release work only after independent proof is clean.

Use existing disclosure/screenshot sanitization skills when preparing public artifacts instead of duplicating that work.

## P1 offline CLI preflight (additive)

During development of GitHub Actions workflows or supported shell scripts, delegate early syntax/security/static checks to the installed `software-cli-preflight` skill: `actionlint` + offline `zizmor` on the exact selected `.github/workflows` files and `ShellCheck` on shell scripts. Retain its raw reports, source hashes, checked/unchecked inventory and source-bound verification; treat FINDINGS as remediation work. This is an early development check, **not** evidence of a final independent CLEAN release. Do not invoke shell lint for PowerShell or treat absent workflow files as a PASS. See `references/p1-cli-preflight-adoption.md`.

## Build workflow

### 1. Baseline

Capture:

- repository and default branch
- exact starting SHA
- target version/build
- target feature or defect list
- locked requirements
- explicit exclusions
- expected runtime/platform matrix
- required outputs

### 2. Implement

Make the smallest coherent change.

Add tests with the implementation, especially for:

- the original defect
- boundaries and malformed inputs
- error paths and dependency failure
- UI/API/CLI/report/export parity where relevant
- backward compatibility where promised
- race/state transitions where relevant

### 3. Form a candidate

Before independent review:

- remove temporary test artifacts
- update version metadata only when the candidate warrants it
- ensure docs match actual behavior
- ensure generated or packaged outputs are reproducible
- record the exact candidate SHA/tree/artifact identity

### 4. Review and harden

Run the applicable specialists. Treat every finding as reopening the candidate.

If a finding causes code, configuration, test, docs, or packaging changes, the prior proof is stale.

### 5. Independent clean gate

Send the exact post-fix candidate to `software-release-gatekeeper`.

The minimum final gate must include:

- regression tests
- deliberate bug/edge-case checks
- full smoke test
- syntax/lint/type/static checks applicable to the project
- platform/runtime matrix applicable to the release
- feature-specific validation
- security/manual review where relevant

A pass that found a bug and then fixed it is not the clean pass.

Required sequence:

`test -> find defect -> fix -> rerun complete gate -> zero fixes required`

Only the final no-change pass can set state to `CLEAN`.

### 6. Merge and verify identity

When clean:

1. Merge using the project's established method.
2. Verify the merged tree contains the exact tested content. A squash merge may change commit history while preserving the tree; compare the tree/content rather than assuming SHA equality.
3. Run the required post-merge sanity check on the actual merged SHA where the project requires it.
4. Do not call the build complete if the merge introduced or changed content not covered by the clean gate.

### 7. Publish

Only then route to `software-release-publisher` when a tag, package, image, Pages deploy, public release, or formal release documentation is needed.

## Preserve durable project state

Keep roadmaps and architecture decisions authoritative.

When a user locks a rule, version sequence, release gate, or non-goal:

- write it into the canonical project documentation when authorized
- avoid treating it as casual chat guidance later
- carry it into new-chat handoffs

## Handoff format

When pausing or moving to a new chat, include:

### Repository state
- repo
- branch
- exact main/head SHA
- open PR if any
- current version

### Completed
- what is proven
- which gates passed

### Locked rules
- product constraints
- build/release constraints
- explicit exclusions

### Next step
- exact next build number
- exact feature scope
- acceptance criteria

### Completion rule
Repeat the clean no-change final-pass requirement explicitly.

## Never do these

- Never declare a build complete from an earlier green CI run after code changed.
- Never count carried-forward matrix status as a fresh rerun when a fresh run was required.
- Never merge unrelated cleanup into a surgical defect fix unless necessary.
- Never replace evidence with confidence language such as "looks good enough."
- Never tell the user the answer is to stop checking; the answer is a clean candidate.

Read `references/build-state.md` when determining whether a candidate may advance.
