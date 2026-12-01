# Context Readiness Gate

Declare `CONTEXT READY` only when all applicable questions below are answered from repository evidence or explicit locked decisions.

## Repository identity

- Correct repository identified.
- Default/stable branch identified.
- Exact current SHA recorded.
- Target version/build known or explicitly unspecified.
- Conflicting open work checked when relevant.

## Product contract

- User-visible behavior is explicit.
- Inputs/outputs are explicit where applicable.
- Locked non-goals are recorded.
- Frozen UI/API/schema/calculation behavior is recorded.
- Backward-compatibility expectations are known.

## Code path

- Feature entrypoint is identified.
- Core implementation path is identified.
- Relevant callers and consumers are identified.
- Important interfaces/types/contracts are identified.
- Registration/configuration path is identified where applicable.

## Data and state

- Persistence/schema impact is known.
- State transitions/invariants are known.
- Migration/upgrade implications are known.
- Null/unknown/stale-state semantics are known where material.

## Runtime and dependencies

- Supported runtime/platform constraints are known.
- Relevant dependencies/manifests are known.
- External service/integration contracts are known where applicable.

## Failure and security behavior

- Validation/error behavior is explicit.
- Authorization/authentication impact is known.
- Retry/timeout/idempotency/concurrency implications are known where material.
- Fail-open/fail-closed expectations are explicit where relevant.

## Test surface

- Existing tests covering adjacent behavior are identified.
- Required new regression tests are identified.
- Integration/smoke/platform proof needed at completion is identified.

## Readiness result

Use only:

- `CONTEXT READY` - enough evidence exists to compile a trustworthy build contract.
- `CONTEXT INCOMPLETE` - one or more material unknowns would force the builder to invent behavior or architecture.

Minor implementation details may remain for the builder when they are safely constrained by established repository patterns. Material product behavior, contracts, persistence, security, or compatibility questions may not remain implicit.
