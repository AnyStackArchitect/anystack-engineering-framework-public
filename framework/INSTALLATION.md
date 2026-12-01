# Install and use the framework

## 1. Check the distribution

Unzip into a new directory. Do not execute an arbitrary ZIP or overwrite a live project. Read `THIRD-PARTY.md`, `VALIDATION.md` and the individual skill instructions. From the repository or ZIP extraction root (the directory containing `GETTING-STARTED.md` and `framework/`), with Python 3.10+:

```text
python -B framework/scripts/verify_distribution.py
```

A file inventory/hash PASS checks the supplied bytes only. It is not a trust signature or model-behavior certification. Use your own execution policy, access and account. Keep the original ZIP as a versioned backup.

## 2. ChatGPT native mode

If your account/workspace offers Skills, open Plugins > Skills > Add > Upload from your computer. Upload each desired **individual** skill ZIP, not this multi-skill framework archive. The feature, scan, upload limits and sharing controls depend on the account/workspace. Review any upload warning or block; do not bypass it.

Generate individual `skill.zip` archives outside the source folder:

```text
python -B framework/scripts/package_skills.py --out ../individual-skill-zips --skill software-build-core --skill implementation-contract-compiler --skill software-build-controller --skill software-test-architect --skill software-release-gatekeeper
```

Omit `--skill` to package all 21 skills. Archives contain manifested skill files only. Restore the exact P1 engine after extracting its skill into a local installation. Use the appropriate specialist skills as needed; you may generate/upload the rest at once as separate files. The packager creates one folder per skill, each containing `skill.zip`. It does not install or upload anything. If a client rejects a large or executable-containing skill, use an authorized local coding environment or the manual mode; do not pretend the tool is available.

Make the `framework/ENGINEERING-WORKFLOW.md`, `framework/SKILL-ROUTING.md` and supporting docs accessible to the project/session if the agent cannot read them otherwise. Use the bootstrap instructions in `framework/START-HERE.md` or `SEED-PROMPT.md`. Connect your own GitHub and optional tools via approved account settings. Installed skills alone do not grant filesystem, CI or MCP access.

## 3. Codex native mode

In a clean authorized project, copy the desired whole skill folders into `.agents/skills/` (or your chosen user skill directory). Do not copy only their SKILL.md; references, tests, scripts and assets matter. Avoid committing large native runtime folders to a product repo unless explicitly intended. Merge `framework/AGENTS.md` (the portable template, not this repository's top-level `AGENTS.md`) into your existing repository-specific `AGENTS.md`; preserve stronger project constraints and point to the framework docs or installed skills. Open a new Codex session in that project, confirm the intended skills are visible, and give the bootstrap prompt. Set repo-specific build/test commands and supported platforms in the existing project documentation.

Suggested minimal set: Build Core, Build Controller, Implementation Contract Compiler, Test Architect, Release Gatekeeper. Add Release Publisher for release tasks and other specialists as required. To install all source folders, review tool size/license/runtime requirements first.

## 4. Other agents and manual mode

A tool that supports the Agent Skills convention can use the individual skill directories under its documented configuration. For example, Claude Code supports a project `.claude/skills/` directory; check your client/version and merge its existing project guidance instead of assuming it reads AGENTS.md. For clients without native skill discovery, explicitly provide the relevant Markdown files and references, with access to the corresponding files/scripts when execution is necessary. Run actual checks in your authorized local environment and provide source-bound evidence. Do not ask a text-only model to simulate the tools.

## 5. Optional native tools

Read TOOL-REGISTRY.md. P1 requires local reconstruction from exact official upstream archives. Provision the pinned Betterleaks and Vale archives separately as described in the tool registry. SlopVac also requires an approved CPython 3.13 interpreter. They must be qualified on the actual worker; do not expect their native binaries to run on every Windows or macOS host. REA and the optional engineering MCP gateway require separate setup. All account, SSH, repo, runner, and external-service configuration belongs to the recipient.

## 6. First-project qualification

Run the included example, verify the integrity/packaging tools, and exercise the proposed behavior evaluations on your actual agent client. Confirm that missing tools block results, changed candidates invalidate evidence, and unauthorized scope expansion is rejected. Record observed outcomes, not just expected outcomes. Before relying on a workflow for production, test its platform and gate behavior on a disposable sample repo.

## Official product documentation

- OpenAI Help Center, Skills in ChatGPT: https://help.openai.com/en/articles/20001066-skills-in-chatgpt
- OpenAI developer guidance, repo-local skills and AGENTS.md: https://developers.openai.com/blog/skills-agents-sdk
- OpenAI CLI documentation, example skill directory conventions: https://developers.openai.com/api/reference/cli

Installation guidance checked against these sources on 2026-12-01. No account-specific installation or upload was performed for the recipient.
