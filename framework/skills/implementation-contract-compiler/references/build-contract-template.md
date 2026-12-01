# Build Contract Template

## Mission
A concise statement of exactly what this build must accomplish.

## Repository baseline
- Repository:
- Default branch:
- Baseline SHA:
- Current version/build:
- Target version/build:

## Locked scope
List the exact behaviors/features included.

## Preserve
List frozen behavior, accepted UI, API contracts, calculations, schema, compatibility, or other areas that must not drift.

## Explicit non-goals
List deferred or excluded work so it cannot leak into implementation.

## Repository working set
| File / Symbol | Why it matters | Expected change? |
|---|---|---|

## Architectural facts and invariants
List repository-proven constraints the implementation must obey.

## Required behavior
For each requirement, define observable behavior, edge/failure behavior, and compatibility expectations.

## Implementation sequence
Number the changes in dependency order. For each step include:

- file/symbol targets where known
- exact intended behavior
- contracts to preserve
- risks/side effects
- tests to add or update

## Test matrix
| Requirement / Risk | Test layer | Test case | Expected result | Final gate? |
|---|---|---|---|---|

## Branch and change discipline
- Create a dedicated implementation branch from the recorded baseline.
- Keep changes inside locked scope.
- Do not redesign frozen areas.
- Add permanent regression tests for material defects discovered.
- Do not weaken valid tests to obtain green status.
- Keep temporary diagnostics out of the final candidate.

## Acceptance criteria
Use concrete pass/fail statements tied to externally observable behavior and repository contracts.

## Completion rule
The build is not complete merely because implementation tests pass. After all fixes are finished, the exact final candidate must complete the full required independent release gate with zero additional fixes required. Any material code/test/config/package change invalidates stale final-gate evidence and requires a new clean pass.

## Handoff to build controller
State the first valid implementation action and any specialist checks that will be required later.
