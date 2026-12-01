---
name: implementation-contract-compiler
description: Convert a locked feature outline, roadmap item, issue, or agreed design into a complete repository-grounded implementation instruction set before coding begins. Trigger when the user says "Outline is locked. Run the compiler.", "outline locked, run compiler", says the outline is locked, wants a build prompt/instruction set, wants the work thought through before code is written, wants the right repository context loaded first, or wants to prevent shallow/sloppy implementation caused by missing context. Inspect repository truth, assemble the minimum complete working context, resolve constraints and dependencies, define file/test/change order, produce acceptance criteria and guardrails, and hand a ready-to-execute build contract to the software build cycle without writing product code itself.
---

# Implementation Contract Compiler

Turn a locked idea into an executable engineering contract before any product code is changed.

## Core rule

Do not write product code under this skill.

The output is a repository-grounded build contract detailed enough that a builder can implement the feature without inventing requirements, rediscovering architecture, or starting from a half-loaded context window.

## Operating boundary

- Own pre-implementation analysis, repository context assembly, dependency mapping, change planning, acceptance criteria, implementation sequencing, and the final build instruction set.
- Do not edit production code, tests, workflows, or configuration as part of contract compilation.
- Do not silently turn an unlocked brainstorm into an implementation contract. If the outline is not locked, produce a lock-ready draft and clearly identify unresolved decisions.
- Do not replace the software build controller, test architect, hardener, or release gatekeeper. Prepare their inputs.
- Prefer current repository evidence over prior-chat assumptions.

## State model

Use:

`OUTLINE -> LOCKED -> REPO GROUNDED -> CONTEXT READY -> CONTRACT READY -> BUILD HANDOFF`

Do not advance to `CONTRACT READY` while material ambiguities remain unresolved in the available evidence.

Read `references/context-readiness.md` before declaring `CONTEXT READY`.
Read `references/build-contract-template.md` when producing the final instruction set.

## Workflow

1. Confirm the locked outline and non-goals.
2. Establish repository truth.
3. Translate the outline into explicit product/engineering requirements.
4. Build the repository working set.
5. Pass the Context Readiness Gate.
6. Design the implementation sequence and file-level plan.
7. Design tests and acceptance evidence.
8. Compile the full build contract.
9. Hand the contract to the normal build controller. Do not code.

## 1. Lock the outline

Capture exactly what has been agreed:

- feature/problem statement
- intended user-visible behavior
- target version/build if known
- explicit must-haves
- explicit non-goals
- frozen UI/API/calculation/schema behavior
- compatibility requirements
- deferred ideas that must not leak into this build

If the user has said phrases such as "lock it in", "this is the roadmap", "use this outline", or otherwise clearly finalized scope, treat that as the locked outline.

If not locked, produce a concise proposed contract skeleton and list the decisions that still prevent implementation. Do not write code.

## 2. Establish repository truth

Before planning implementation, inspect and record:

- repository and default branch
- exact current SHA
- version/build metadata
- architecture/readme/developer docs relevant to the feature
- current implementation of adjacent behavior
- open PRs/issues/branches that could conflict
- supported runtime/platform matrix
- existing tests and CI workflows
- persistence/schema/configuration/runtime manifests as applicable

Do not plan from a stale branch or chat summary when current repository evidence is available.

## 3. Expand the outline into requirements

For every outline item, define as applicable:

- externally observable behavior
- inputs and outputs
- state transitions
- data/persistence impact
- API/CLI/UI/report/export surfaces
- validation and error semantics
- auth/security implications
- concurrency/idempotency/retry behavior
- backward compatibility
- migration/upgrade behavior
- logging/telemetry/observability
- configuration/defaults
- deployment/runtime dependencies
- documentation changes
- failure and degraded-mode behavior

Separate facts, locked decisions, derived implementation implications, and unresolved questions.

Do not invent environment-specific values, APIs, schema, routes, or contracts that the repository does not support.

## 4. Build the repository working set

The goal is not to dump the repository into context. The goal is to load the smallest complete set of evidence needed to reason correctly.

Construct a **Working Set** containing:

- entrypoints that reach the feature
- core implementation files expected to change
- interfaces/types/contracts those files depend on
- direct callers and downstream consumers
- relevant tests and fixtures
- configuration and feature registration
- persistence/schema/migration definitions when applicable
- build/package/runtime manifests when applicable
- neighboring patterns that establish repository conventions
- docs or decisions that freeze behavior

For each file/symbol, record why it matters.

Use targeted symbol/file inspection rather than broad repository dumping. Avoid generated output, vendored dependencies, large logs, and unrelated modules unless they materially constrain the change.

## 5. Context Readiness Gate

Do not compile the final build instructions until the gate in `references/context-readiness.md` passes.

If the working context becomes too large, compress it into an **Implementation Capsule** that preserves:

- exact repository identity
- locked scope/non-goals
- key architectural facts
- file/symbol map
- data/API contracts
- invariants
- test obligations
- unresolved items
- implementation order

Discard low-signal prose before high-signal code contracts and evidence.

This is the practical meaning of "fill the buffer correctly": load and retain the code, tests, contracts, and constraints that determine correctness before generating implementation instructions.

## 6. Design the implementation sequence

Plan the change in dependency order rather than in conversational order.

Typical sequence:

1. contracts/types/schema decisions
2. core domain/state logic
3. persistence/integration adapters
4. API/CLI/service boundary
5. UI/report/export surfaces
6. configuration/registration
7. targeted regression tests
8. broader integration/smoke tests
9. docs/version/release notes when applicable

Adapt the sequence to the repository. Do not force layers that do not exist.

For every planned edit, identify:

- exact file or likely file set
- symbols/areas affected
- intended change
- contracts that must remain stable
- risks
- test evidence required

## 7. Build the test and acceptance map

For each requirement, define the proof needed.

Include where applicable:

- happy path
- malformed/null/empty/boundary input
- dependency failure/timeouts
- stale/partial/unknown state
- authorization/security boundaries
- restart/persistence behavior
- concurrency/duplicate requests
- upgrade/backward compatibility
- UI/API/CLI/report parity
- platform/runtime matrix

Use behavior-level acceptance criteria. Avoid vague criteria such as "works correctly" or "looks good".

Identify which tests should be added during implementation and which belong to the final release gate.

## 8. Compile the build contract

Use `references/build-contract-template.md`.

The contract must be executable by another competent engineering agent without requiring it to rediscover the feature intent.

Include exact repository identity and current SHA so stale handoffs are obvious.

The contract must explicitly state:

- create/use a dedicated implementation branch
- preserve locked areas and non-goals
- implement the smallest coherent change
- add durable regression coverage
- never weaken valid tests to get green
- treat any discovered defect as invalidating stale final-gate evidence
- require a full clean no-change final pass on the exact final candidate before release completion

## Quality rules

### Think before file edits

Do not produce a build prompt that starts with "edit X" unless the repository working set proves why X is the correct location.

### No pseudo-certainty

Use `TBD` or an explicit open decision when repository evidence cannot determine a value. Never fabricate a route, class, table, service, flag, runtime, or platform behavior.

### No architecture fan fiction

Prefer the repository's established patterns unless the locked outline explicitly requires an architectural change.

### No context theater

Do not read dozens of files merely to appear thorough. Every loaded file must answer a concrete planning question or constrain implementation.

### No slop prompts

The final instruction set must contain concrete behavior, file/symbol targets where supported by evidence, tests, acceptance criteria, invariants, and completion rules. Avoid filler such as "ensure best practices" unless it is tied to a specific repository rule.

## Default output

If the outline is locked and context is ready, output one **Build Contract** using the template.

If context is not ready, output:

### Current state
OUTLINE / LOCKED / REPO GROUNDED / CONTEXT READY

### Missing evidence
Only the missing material that blocks a trustworthy contract.

### Working-set findings
What is already known from repository evidence.

### Next valid action
The smallest evidence-gathering step required. Do not write product code.
