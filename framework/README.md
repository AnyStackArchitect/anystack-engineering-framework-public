# AnyStack Software Engineering Framework

Version 1.0.1 is a portable revision of the existing software engineering methodology. Its goal is an evidence-based engineering cycle that another developer can use without access to the originating projects or machines. The skill implementations, resource files, fixtures and tools are organized by their actual roles. No live credentials, repository checkouts or private build evidence are included.

## Principles

- Establish repository truth before planning or implementation. Maintain the exact candidate's source and artifact identity throughout.
- Lock the requirements, non-goals, compatibility and frozen functionality; compile a dependency-ordered implementation contract from the actual relevant code.
- Implement small, coherent changes on a dedicated branch. Retain regression coverage and never weaken valid tests simply to pass CI.
- Separate developer checks from independent final verification. A fix invalidates affected proof; clean means a fresh full applicable independent pass with zero additional fixes.
- Verify the merged tree and distributed artifacts; keep project state and evidence durable across sessions.
- Use real tools for real tool results. A blocked or unavailable specialist is never a fabricated pass. Manual assessment, structural checks and executed behavioral tests are distinct.

## Distribution layout

| Path | Purpose |
| --- | --- |
| START-HERE.md | Quick start and bootstrap |
| ENGINEERING-WORKFLOW.md | Orchestration and handoff boundaries |
| SKILL-ROUTING.md | Specialist selection and authority |
| AGENTS.md | Portable repository instruction template |
| INSTALLATION.md | ChatGPT, Codex and manual use |
| TOOL-REGISTRY.md | Runtime and integration inventory |
| skills/ | 21 full skill directory exports with targeted portability adaptations |
| templates/ | Build records, contract, requirements, tests and release forms |
| prompts/ | Copyable user triggers and handoffs |
| integrations/ | User-owned access and execution environment guidance |
| examples/ | A small reproducible sample, no originating project data |
| scripts/ | Integrity verifier and individual native ZIP packager |
| evaluations/ | Proposed behavior evaluation cases and structural/runner tests |
| references/ | Portability notes and source links |
| MANIFEST.json | File inventory and SHA-256 pins |
| VALIDATION.md | Validation scope, results and limitations |

## Scope and licensing

This distribution includes third-party notices and available provenance. The repository MIT license covers first-party material. Keep the applicable third-party notices with redistributions. See [THIRD-PARTY.md](THIRD-PARTY.md). The P1 native engine is reconstructed locally from exact upstream assets; no GPL-containing combined engine is shipped. REA, MCP, GitHub and project environments require the recipient's own configuration and authorization. Native tool compatibility and model behavior need qualification on the recipient's actual target.
