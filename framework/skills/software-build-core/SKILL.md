---
name: software-build-core
description: >-
  Maintain canonical, evidence-backed software build state and provenance across chats, branches,
  fixes, tests, gates, merges, and releases. Use for where are we, resume this project, exact
  repo/branch/SHA/tree/version truth, frozen scope, defect and validation state, gate
  invalidation, and new-chat handoffs. This is the lifecycle state record only:
  software-build-controller owns implementation/orchestration and software-release-gatekeeper owns
  final approval.
---

# Software Build Core

Maintain the canonical working truth for a software build. Treat build state as evidence, not narrative memory.

## Operating boundary

- Own project/build state, lineage, evidence pointers, gate status, and handoffs.
- Treat `software-build-controller` as the owner of build execution/orchestration; do not compete with it for implementation work.
- Do not implement product features unless another skill owns that work.
- Do not independently approve a release. Release approval belongs to the release gatekeeper.
- Do not call a build clean merely because defects were fixed.
- Never infer a branch, SHA, version, deployment target, test result, or release status from an older chat when repository evidence is available.

## Optional shared evidence exchange (additive)

Retain `references/state-schema.md` and the project's existing build-state record as canonical. When another investigator returns a [v1 evidence exchange envelope](references/EVIDENCE-CONTRACT.md), map `run_id` to an existing validation attempt, `case_id` to the project/case and `target` to the **exact** candidate SHA/tree/package. Reference original `source_artifacts` hashes and REA/lab/incident owner IDs through `imported_ids` instead of creating a competing ledger. Example: [synthetic stale build](references/synthetic-build-stale.evidence.json) (never an actual gate result).

If candidate bytes, runtime dependencies, relevant environment, input artifacts or proof method change, mark dependent evidence `stale` and reopen the applicable existing gate. A missing original hash or unknown baseline is `unknown`, not current. Preserve superseded attempt IDs and prior FAIL/PASS as history; changed proof needs a new attempt and exact-candidate verification. An exchange record being schema-valid never approves a release. Use [evaluation cases](references/skill-behavior-evaluations.json) to test this rule without touching a repository.

## Workflow

1. Identify the project and intended lifecycle action: start, resume, inspect, record a change, reopen a gate, or hand off.
2. Establish current source truth from the repository or supplied artifacts:
   - repository
   - default branch
   - current branch
   - exact product commit SHA
   - current version/build number
   - open PRs/branches relevant to the build
3. Load or reconstruct the current build record using `references/state-schema.md`.
4. Reconcile stale or conflicting state against current repository evidence.
5. Record only facts supported by evidence. Keep decisions, assumptions, and recommendations separate.
6. Update lifecycle status when work materially changes:
   - scope change
   - product-code change
   - test change
   - defect found
   - defect fixed
   - deployment changed
   - release artifact created
7. Reopen downstream proof whenever an upstream change invalidates it.
8. Produce a compact handoff containing exact state and the next valid action.

## Candidate identity rules

The phrase **exact candidate** always means the exact code/artifact intended to advance.

Track at minimum:

- product SHA
- branch/tag
- version/build
- tree/artifact identity when available
- test attempt identity
- deployment artifact identity when relevant

After a squash merge, do not assume the tested PR commit and `main` are equivalent. Verify tree or artifact identity when possible.

A test result belongs only to the exact candidate it exercised. Never carry a green result across a product-code change without explicit proof that the tested content is identical.

## Gate invalidation rules

A clean gate is invalidated by any material change to:

- production code
- calculations/business logic
- runtime dependencies
- database/schema migrations
- security/authentication/authorization logic
- installer/deployment logic
- bundled runtime/static assets
- release package contents that affect behavior

Documentation-only or metadata-only changes may preserve functional proof only when they cannot affect the runtime artifact. Record that determination explicitly.

If a defect is found during a final gate:

1. Mark the gate failed/open.
2. Record the defect.
3. Allow the appropriate builder to fix it.
4. Mark prior final-gate proof stale.
5. Require a complete new final gate on the post-fix candidate.

**Fixes make a candidate ready to retest; only a subsequent clean no-change pass makes it complete.**

## State persistence strategy

Prefer an existing project-native state mechanism when one already exists.

If no durable mechanism exists, use the least intrusive available option:

1. Existing build-state file or project package.
2. Dedicated GitHub issue/project record or metadata branch.
3. Structured handoff in the conversation when no writable project system exists.

Do not silently add build-state files to a product repository merely for convenience.

After code freeze, avoid state-only commits to the exact release branch if those commits would change the candidate SHA. Keep release metadata outside the candidate tree or record the candidate product SHA separately.

## Frozen-scope handling

Track areas the user explicitly freezes, such as:

- calculation logic
- accepted UI design
- API contract
- database schema
- release packaging

A later request does not automatically unfreeze these areas. If work would cross a frozen boundary, surface the conflict before modifying it.

## Handoff format

Default handoff:

### Build identity
Repository, branch, product SHA, version/build.

### Locked scope
Current goals, frozen areas, explicit non-goals.

### Current state
What is implemented and what is still open.

### Defects
Open defects and fixed defects that still require regression proof.

### Validation state
Targeted tests, full regression, bug/edge testing, smoke, platform validation, security/UI/deployment checks, and whether each result is current or stale.

### Gate state
OPEN / FAILED / CLEAN, with exact candidate identity and reason.

### Release/deployment state
What has been built, merged, packaged, deployed, published, or not yet proven.

### Next valid action
One concrete next step that does not skip a lifecycle gate.

## Quality rules

- Prefer exact SHAs and artifact identities over phrases such as "latest" or "current one".
- Distinguish "tests pass after fixes" from "clean no-change final pass".
- Preserve failures and superseded evidence; do not rewrite history to make the project look cleaner.
- Keep build state concise enough to use at the start of a new chat.
- Never let project-state administration become a reason to mutate the candidate under test.

## Resources

Read `references/state-schema.md` when creating, normalizing, or auditing build state.
