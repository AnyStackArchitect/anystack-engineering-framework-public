# Ready-to-use workflow prompts

Paste the appropriate block into your agent session after it has access to the relevant framework files. The user must still supply or approve the actual target and scope.

## New project / discovery

> Use the AnyStack Software Engineering Framework. Establish the authorized repository baseline and current build record, or identify the initial project baseline if this is a new repo. Discuss the intended feature, requirements, non-goals, existing contracts, compatibility and open decisions with me. Produce a lock-ready outline only; do not implement.

## Lock and compile

> Outline is locked. Run the compiler. Use the exact approved scope and current repository evidence. Assemble the smallest complete working set, apply the Context Readiness Gate, and compile the full implementation contract with file/symbol targets, dependency order, tests, invariants, acceptance and completion rules. Do not write product code, tests, workflows or configuration in this phase. Report unresolved material context instead of inventing it.

## Build handoff

> Use the attached locked implementation contract. Reconcile its baseline SHA against the actual repository. Implement only the approved scope on the appropriate dedicated branch. Preserve frozen behavior, add permanent regressions, run targeted tests and record the exact candidate. Report any material mismatch or needed scope change before proceeding beyond authorization.

## Independent review

> Review the exact frozen candidate as the Software Release Gatekeeper. Do not modify it or weaken criteria. Run the agreed applicable full regression, edge, smoke, static, platform and specialist checks, and verify identities. Return findings or a scoped evidence-backed CLEAN only if zero fixes were required. Block if required proof cannot be obtained. Preserve actual run evidence.

## Remediate and retest

> Return the independent findings to the builder. Fix only the approved defects, preserve scope, add durable regression coverage, and identify the new candidate. Mark affected prior evidence stale. Hand off the exact new candidate for a fresh full independent no-change gate; do not declare it clean from the fix session.

## Merge and release

> Confirm the exact candidate has current independent CLEAN evidence and the authorized release prerequisites are met. Verify the merge retains tested content and run required post-merge checks. Prepare release notes, version/tag, artifacts, hashes and channel verification. Do not publish externally or alter product behavior without the applicable authorization.

## Resume in a new session

> Use Build Core and Build Controller to establish current repository truth and reconcile the handoff. Report exact repo/branch/SHA/tree/version, locked scope, defects, current/stale/blocked evidence, gate and release status, and the next valid action. Do not assume an earlier green run still applies.

## Specialist invocations

> Route this calculation change to the Calculation Engine Verifier; derive expected results independently of production code.

> Run the production hardening pass on the exact candidate; separate findings from any approved remediation.

> Review this exact UI as an operator; use the UI Experience Reviewer without silently editing the candidate.

> Run the applicable native P1 or P2 check using the pinned tool and record exact-source verification. If missing, report BLOCKED, not an invented lint pass.

> Run through REA on this authorized artifact; verify identity, actual MCP access, static analysis boundaries and evidence. Do not execute the target or transfer it without permission.
