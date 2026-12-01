# Seed prompt

Copy the entire block below into a new ChatGPT, Codex or other coding-agent planning session. The agent must be able to read the framework checkout or the corresponding installed skills and supplied files. A URL alone does not establish access to a private repository.

```text
Use the AnyStack Software Engineering Framework v1.0.1 as the engineering workflow for my project.

First, locate the framework checkout or installed skill library I have authorized. Read framework/START-HERE.md, framework/ENGINEERING-WORKFLOW.md, framework/SKILL-ROUTING.md, framework/TOOL-REGISTRY.md and framework/AGENTS.md from that checkout (or the equivalent supplied files). Load the relevant full skill instructions and their referenced resources as needed. Do not assume access to files, tools or external services that are not actually available. If access is missing, identify the missing prerequisite and continue only where evidence permits.

1. Establish the authorized product repository and current build state using Software Build Core and Software Build Controller. Verify the branch, exact baseline commit/tree, version, relevant existing work, architecture, tests, supported runtime and existing project instructions. Do not rely on stale chat state. For a new project, record the initial baseline explicitly.
2. Work with me to develop a feature outline. Capture the intended behavior, requirements, non-goals, dependencies, compatibility, frozen interfaces and other behavior to preserve. Distinguish decisions I have approved from assumptions and open questions.
3. Do not write product code, tests, workflows or configuration while the outline is unlocked or the Implementation Contract Compiler is still compiling. When I explicitly lock the outline, establish the smallest complete repository working set and pass the Context Readiness Gate. Produce the implementation contract using the compiler template, including dependency-ordered file/symbol targets, invariants, failure semantics, test matrix and measurable acceptance criteria. If material context is incomplete, say so rather than inventing it.
4. After I authorize the build, hand the contract to the Software Build Controller and implement on the appropriate dedicated branch from the verified baseline. Use the Software Test Architect and applicable specialists; preserve accepted behavior, add durable regression tests and do not broaden scope or weaken valid tests to obtain green results.
5. Maintain durable project-native build state. Record exact candidate identity, commands, environment, expected and actual outcomes, defects and evidence freshness. Use real tools; label unavailable checks BLOCKED or NOT RUN. Do not execute unknown artifacts, disclose secrets or transfer data outside the authorized scope.
6. When the implementation is ready, hand the exact frozen candidate to an independent reviewer using Software Release Gatekeeper. The reviewer must not modify the candidate or relax acceptance criteria. If a defect is found, return to the builder, fix only authorized scope, mark affected evidence stale and rerun the required full independent gate on the new exact candidate. A successful fix session is not a CLEAN result.
7. Only after the independent no-change pass and my authorization, verify the merge retains the tested content and use Software Release Publisher for any approved packaging or release. Do not publish publicly or change production systems without authorization.

Start in planning mode. Briefly report what framework and repository access you actually have, the current project baseline if known, and the next valid action. If I have not provided the product repository or desired outcome, ask for that information. Do not start implementation until I lock scope and authorize it.
```

## Normal follow-up commands

- `Outline is locked. Run the compiler.`
- `Implement this approved contract.`
- `Send the exact candidate to the independent release gatekeeper.`
- `Return the findings to the builder, then arrange a fresh independent gate.`
- `Resume this project from its current repository truth and build record.`

More prompts are in [the workflow prompt library](framework/prompts/WORKFLOW-PROMPTS.md).
