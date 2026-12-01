# Sample implementation contract

## Mission and baseline
Add independent copy count to the fictional retention calculator. Target 0.2.0 from sample 0.1.0. This is a teaching example, not a real backup sizing model.

- Repository: temporary, synthetic Git repository created from `baseline/`.
- Default branch: `main`.
- Observed baseline SHA: `4fe3f94fea8405c175c3a924cebdb98afdb76310`.
- Observed baseline tree: `6e920bbc61b2647a3b9491964538adedf8b7f79f`.
- Feature branch: `feature/independent-copies`.
- Reproduction identities may differ if input files or Git metadata differ; record actual values on each run.

## Locked scope and preservation
Use [FEATURE-OUTLINE.md](FEATURE-OUTLINE.md). Preserve the two positional positive-integer inputs, output unit GiB, existing two-argument function calls, existing default output, and invalid CLI input exit behavior. No new dependencies or real storage modeling. The fictional feature outline is treated as locked for the example only.

## Repository working set and context readiness
| File/symbol | Evidence from baseline | Planned change |
| --- | --- | --- |
| `capacity.py:positive` | Existing CLI input validation via argparse | Reuse unchanged |
| `capacity.py:capacity` | Multiplies daily GiB by days | Add optional `copies=1`; reject nonpositive/noninteger/bool copies; multiply by copies |
| `capacity.py:main` | Parses the two positional inputs and prints GiB | Add optional `--copies` with positive validation; pass value to calculation |
| `tests/test_capacity.py` | Four existing behavior/CLI tests | Preserve and add regression coverage for copy count |
| `README.md` | Existing sample behavior and run command | Document optional flag and example |

Context is ready for this bounded fictional change: the code path, existing tests, inputs, failure semantics and compatibility boundary are explicit. No persistence, network, authorization, packaging or new deployment path is introduced. No unsupported platform claim is made.

## Ordered implementation
1. Extend the calculation function with the optional integer copy-count parameter; preserve two-argument default behavior.
2. Add optional CLI flag using the existing parser and validator; keep stdout format and failure behavior unchanged.
3. Add permanent tests for known answers, minimum, invalid direct inputs and invalid CLI inputs; retain all previous tests.
4. Update README and run regression and CLI smoke tests on the exact candidate.
5. Record the candidate SHA/tree and hand to a separate reviewer; no release without a fresh independent applicable no-change gate.

## Acceptance map
| ID | Behavior | Expected | Development evidence |
| --- | --- | --- | --- |
| A1 | Existing CLI `10 7` | `70 GiB`, exit 0 | Observed pass |
| A2 | New CLI `10 7 --copies 2` | `140 GiB`, exit 0 | Observed pass |
| A3 | `--copies 0` and other invalid values | Exit 2, no stdout | Observed pass |
| A4 | Direct function backwards compatibility | `capacity(10,7)` equals 70 | Observed pass |
| A5 | Direct invalid copy count | ValueError | Observed pass |
| A6 | Existing regression suite | All retained tests pass | Observed pass |

These expected values derive from 10 × 7 = 70 and 70 × 2 = 140, not from a second call to the implementation. The observed checks are in `OBSERVED-DEVELOPMENT-CHECKS.json`. Independent final gate: NOT RUN.

## Completion and handoff
Observed candidate `c22edcdcbf20988794ee602c8a2ea8738480b518` (tree `2e6ecaa0251665226f65c879330adebc7b435399`) passed developer checks. Freeze the candidate and let an independent reviewer examine behavior and execute the applicable full suite with zero fixes required. If a defect is corrected, record a new candidate and invalidate prior affected evidence. The sample is not marked CLEAN, merged or released.
