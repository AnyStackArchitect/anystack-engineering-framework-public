# Cleanup Handoff Template

## Candidate identity
- Repository:
- Stable/default branch:
- Base SHA:
- Cleanup branch:
- Cleanup head SHA:

## Cleanup summary
Briefly explain what complexity or bloat was removed and why the change is behavior-preserving.

## Removed or simplified
| Area | Change | Evidence it was safe | Validation |
|---|---|---|---|

## Deliberately preserved
List suspicious-looking code that was not removed because it carries policy, compatibility, dynamic behavior, or insufficient proof of deadness.

## Validation
- Baseline checks:
- Per-slice checks:
- Final regression/build/smoke checks:
- Pre-existing failures:

## Before / after
Include only meaningful metrics such as files, dependencies, net LOC, duplication, complexity, or artifact size.

## Deferred cleanup candidates
List candidates that need more proof or belong in a separate behavior-changing build.

## Stable-code protection
State whether the stable/default branch remained untouched and whether any merge was performed. The expected default is: stable/default untouched; no merge performed.

## Handoff
Recommend the next appropriate review or build-gate action.
