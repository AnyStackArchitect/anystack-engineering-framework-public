# Skill routing

Load the smallest applicable set, not all 21 skill bodies in every turn. For a narrow task, use the specific skill. For a full build, use the Build Controller as owner. The Compiler owns locked planning. Read each skill entry point and only the supporting references required for that task.

| Skill | Role | Trigger | Boundary |
| --- | --- | --- | --- |
| [`software-build-controller`](skills/software-build-controller/SKILL.md) | Core orchestration | Start/resume a build, authorized implementation and merge | Own lifecycle; never independent release approval |
| [`software-build-core`](skills/software-build-core/SKILL.md) | Core state | Establish baseline, resume, exact state and evidence | Own state, not implementation or release approval |
| [`implementation-contract-compiler`](skills/implementation-contract-compiler/SKILL.md) | Core planning | Locked outline, build contract, repository working set | No product edits; context readiness required |
| [`software-test-architect`](skills/software-test-architect/SKILL.md) | Core testing | Plan tests, trace requirements, regression cases | May author tests; not release approval |
| [`software-release-gatekeeper`](skills/software-release-gatekeeper/SKILL.md) | Core independent gate | Final no-change regression, bug, smoke, specialist evidence | Review only; return defects, no silent fixes |
| [`software-release-publisher`](skills/software-release-publisher/SKILL.md) | Release | Version/tag/package/publish proven candidate | Only after CLEAN and approval |
| [`rubber-duck-code-reviewer`](skills/rubber-duck-code-reviewer/SKILL.md) | Specialist | Exact code/assumptions, narrow debug review | May fix when authorized; not independent gate |
| [`software-production-hardener`](skills/software-production-hardener/SKILL.md) | Specialist | Security, failure semantics, concurrency, runtime risk | Hardening not release certification |
| [`calculation-engine-verifier`](skills/calculation-engine-verifier/SKILL.md) | Specialist | Numeric logic, independently derived known-answer tests | Math proof scoped to exact engine |
| [`software-ui-experience-reviewer`](skills/software-ui-experience-reviewer/SKILL.md) | Specialist | Actual UI flows, states, operator clarity | Review-only by default |
| [`software-deployment-verifier`](skills/software-deployment-verifier/SKILL.md) | Specialist | Clean install/upgrade/recovery and actual shipped package | Artifact proof, not global release approval |
| [`safe-code-debloater`](skills/safe-code-debloater/SKILL.md) | Specialist | Evidence-backed cleanup on isolated branch | Preserve behavior and tests |
| [`novelty-falsification-gate`](skills/novelty-falsification-gate/SKILL.md) | Specialist | Prior art, assumptions, novel claim falsifiability | Do not conflate novelty with truth |
| [`code-emission-firewall`](skills/code-emission-firewall/SKILL.md) | Specialist | Strong preflight on exact executable examples | Code emission gate, not a full repository gate |
| [`software-cli-preflight`](skills/software-cli-preflight/SKILL.md) | Executable P1 | Actual actionlint/zizmor/ShellCheck on selected files | Restore pinned engine first; applicable Linux worker |
| [`secret-disclosure-preflight`](skills/secret-disclosure-preflight/SKILL.md) | Executable P2 | Actual Betterleaks selected-text credential scan | Not full package or Git history approval |
| [`agent-007-screenshot-sleuth`](skills/agent-007-screenshot-sleuth/SKILL.md) | Disclosure | Files, images, hidden data, package scope and P2 review | Own disclosure decision; block unresolved risk |
| [`run-through-rea`](skills/run-through-rea/SKILL.md) | Optional investigation | Authorized static binary/assembly/package analysis | Configured reachable REA only; not release gate |
| [`slopvac-editorial-gate`](skills/slopvac-editorial-gate/SKILL.md) | Optional prose | Actual SlopVac/Vale docs, UI copy and comments | Prose only; not functional/security proof |
| [`technical-example-verifier`](skills/technical-example-verifier/SKILL.md) | Optional examples | Copyable technical examples and procedures | Classify side effects and proof; P1 where applicable |
| [`skill-concierge`](skills/skill-concierge/SKILL.md) | Optional routing | Resolve ambiguous workflow/skill selection | Choose smallest applicable chain |

## Conditional routes

- New feature: Core -> Compiler -> Test Architect when needed -> authorized Controller -> applicable specialists -> independent Gatekeeper -> Publisher.
- Workflow or POSIX shell change: Controller/Hardener delegates P1; Gatekeeper independently reruns applicable exact-source checks. P1 is not PowerShell/CMD lint.
- Calculation-heavy feature: independent known-answer test design + Calculation Engine Verifier; cross-surface parity where relevant.
- Installation or upgrade change: Deployment Verifier; include exact artifact, platform and upgrade matrix.
- Public or external release: Screenshot Sleuth + P2 selected-text scanner; separate manual disclosure and rights review. An opaque archive or unsupported format is not silently cleared.
- Executable documentation: Technical Example Verifier (P1 for applicable shell samples); SlopVac for prose only.
- Binary behavior not explained by source: REA if explicitly authorized and accessible; do not stage data across environments without permission.
- Project/investigation specialists outside this software deck are optional external dependencies, not implicitly installed. Use their role only if available and authorized; otherwise record the limitation.
