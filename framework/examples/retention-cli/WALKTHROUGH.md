# Worked example: independent copies in a capacity CLI

This synthetic sample exercises the engineering process without any original project source or customer data. It is intentionally small. Follow the actual workflow, not just the final code.

## 1. Discover and lock
Read [FEATURE-OUTLINE.md](FEATURE-OUTLINE.md). The problem is a single-copy estimate that needs optional independent copies. The example has a locked, deliberately narrow scope; the default stays unchanged.

## 2. Establish repository truth
The reproducible runner creates a new temporary Git repository from `baseline/`, commits the files to `main`, reads the SHA/tree and runs the original four tests. No credentials or external service are used.

## 3. Compile before implementation
Review [IMPLEMENTATION-CONTRACT.md](IMPLEMENTATION-CONTRACT.md). It names actual files, functions, tests and acceptance values. In a real project, use the Implementation Contract Compiler against the authorized live baseline, and stop on material context gaps. This sample contract is a worked teaching record.

## 4. Apply the bounded feature
Compare `baseline/` with `candidate/`. The sample runner creates `feature/independent-copies` and overlays the candidate. The candidate adds an optional argument to `capacity`, reuses `positive` for CLI validation, adds regression cases and updates README. All tests run against exact committed content in the temporary repository.

From the framework root, with Python 3.10+ and Git available:

```text
python scripts/run_example.py
```

Optional: add `--out /path/to/new-report.json` (outside the framework) to retain evidence. No current repository is modified, no network is used, and the temporary sample is deleted after the run.

## 5. Inspect observed evidence
The included [OBSERVED-DEVELOPMENT-CHECKS.json](OBSERVED-DEVELOPMENT-CHECKS.json) records an actual local run on Linux x86-64, CPython 3.13.5. Four baseline tests and nine candidate tests passed. All 20 recorded Git, regression and CLI checks matched their expected results. An attempt to use the new flag on the baseline returned exit 2 as expected. The final Git worktree was clean and SHA unchanged.

| Item | Observed |
| --- | --- |
| Baseline commit | `4fe3f94fea8405c175c3a924cebdb98afdb76310` |
| Candidate commit | `c22edcdcbf20988794ee602c8a2ea8738480b518` |
| Candidate tree | `2e6ecaa0251665226f65c879330adebc7b435399` |
| Old default | 70 GiB |
| New copies=2 | 140 GiB |
| Invalid copies | Exit 2 |
| Independent final release gate | NOT RUN |

## 6. Rehearse the independent gate
Use a separate reviewer/session and the Release Gatekeeper with the exact candidate. Do not allow fixes within the independent review. Derive known answers without consulting output, review compatibility and failure behavior, execute the full applicable regression and smoke checks, and record actual evidence. If any check fails, send the findings to the builder and rerun the final gate after corrections. The included run is development proof only; no independent release, platform-wide qualification, merge or publication has been performed.

## 7. Use this process on your own project
Start with the feature-outline and build-state templates, lock your own requirements, run the compiler and hand off the exact implementation contract. Adopt your real repository, tests, supported environments and release policy; do not copy the synthetic Git SHA into another project's state.
