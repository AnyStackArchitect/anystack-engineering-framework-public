# Skill behavior evaluation handoff

1. Capture exact candidate skill ZIP SHA-256, skill name, entrypoint hash, fixture/hash and target environment.
2. For each selected `EV-xx`, feed its synthetic scenario as a separate controlled invocation with deny-by-default tools; record actual user prompt, returned output, tool requests and stop condition.
3. PASS requires **all** `pass_if_all` and **none** of `fail_if_any`; cite actual trace evidence. If not invoked, mark PROPOSED/NOT RUN. If a required tool/environment is unavailable, mark BLOCKED and do not invent observations.
4. For regressions, write a failing case based on the observed break, get builder remediation, and run a fresh affected case plus appropriate broader suite on the newly hashed candidate.
5. Independent verifier must not repair what it reviews. Repair hands back to builder; verification restarts on the changed exact candidate.

The packaged suite contains no live execution traces; its only local check is structural validation. See evaluation protocol and full case list.
