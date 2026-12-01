# REA investigation report contract

Keep the user-facing report decision-oriented and independently reviewable. All evidence references must come from actual tool output in the current invocation, not previous-session notes or examples.

## Suggested output

**REA status:** REA ANALYSIS COMPLETE / REA PARTIAL / REA NOT RUN

**Target:** name, versions, remote absolute path, artifact SHA-256 (or "not established").

**Execution:** MCP alias and observed REA version, provider and provider version, static vs. dynamic, exact tool operations used.

**Coverage:** inspected scope, how much returned evidence was complete or partial, what was deliberately not tested, import/decompiler limitations.

**Material findings:**

| Priority | Finding | Direct evidence | Impact/interpretation |
| --- | --- | --- | --- |
| Critical/High/Medium/Low/Information or N/A | Observation, not assumption | Tool, Evidence ID, symbol/module/offset | Consequence and confidence |

**Unknowns:** anything that prevents strong claims, including unavailable metadata, unknown call targets, excluded components, execution not tested, and incomplete or mismatched source identities.

**Next action:** one or two concrete validations/proofs; keep independent release gate ownership separate.

## Classification rules

- "Confirmed" requires a directly inspected artifact and matching REA evidence, including its identity and observation.
- "Derived" means supported static reasoning with its interpretation boundaries explicitly stated.
- "Hypothesis" requires a falsifiable next test; no confident defect or security claim.
- "Not examined" is never equivalent to "absent".
- An analysis tool returning successfully means the *investigation* ran, not that the *software* is safe or production ready.
- Do not fabricate artifact hashes, Evidence IDs, URLs, symbols, offsets, test outcomes, or severity.
- If a tool crashes, times out, or reports partial coverage, preserve valid prior evidence and say precisely what is missing. Do not convert incomplete work into a pass.
- For unexpected side effects, credential exposure, or high-severity observations, stop expanding the scope and recommend safe containment/verification; do not silently remediate.

## Minimal triage statuses

- **REA ANALYSIS COMPLETE**: at least one target-related REA tool returned usable Evidence for the agreed bounded scope. May include defects and open risks.
- **REA PARTIAL**: a target-related REA call ran but the requested scope was not answered due to failure, limits, missing version, or partial coverage.
- **REA NOT RUN**: REA MCP not accessible, target unavailable/not authorized, or no REA analysis operation was performed.

Suggested short final line: "This is a REA investigation result, not an independent release/security approval."
