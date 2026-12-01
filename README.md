# AnyStack Software Engineering Framework

An evidence-based, AI-assisted software engineering process for planning, implementing, testing, reviewing and releasing software. Use it with your own authorized repository and coding agent. The framework is not an application, a hosted service, or a substitute for engineering judgment.

**Framework version:** v1.0.1 | **Distribution:** public release snapshot.

## Start here

1. Read [Getting started](GETTING-STARTED.md) and [the framework quick start](framework/START-HERE.md).
2. Choose ChatGPT, Codex or another compatible agent. Configure only your own repository, accounts and tools.
3. Give the agent access to this checkout (or install the relevant skills and supply the workflow documents).
4. Copy [the seed prompt](SEED-PROMPT.md) into a new planning session.
5. Discuss the feature and explicitly lock the outline. Then say **Outline is locked. Run the compiler.**

The compiler establishes repository truth, selects the necessary working context, and creates a detailed implementation contract. It does not write product code. Implementation starts only after the user authorizes the build. A build is not complete until the exact post-fix candidate passes an independent, applicable final validation cycle with zero additional fixes.

## Repository map

| Location | Purpose |
| --- | --- |
| [SEED-PROMPT.md](SEED-PROMPT.md) | Copy-ready first-session instructions |
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation and first-project walkthrough |
| [framework/](framework/) | Current portable framework distribution |
| [Workflow](framework/ENGINEERING-WORKFLOW.md) | Stages, evidence boundaries and handoffs |
| [Skill routing](framework/SKILL-ROUTING.md) | 21 skill roles and invocation guidance |
| [Skills](framework/skills/) | Full skill source folders, references, scripts and included assets |
| [Templates](framework/templates/README.md) | Outline, implementation contract, build state, regression and release records |
| [Tool registry](framework/TOOL-REGISTRY.md) | GitHub, native validators and optional integration requirements |
| [Installation](framework/INSTALLATION.md) | ChatGPT, Codex and manual mode |
| [Example](framework/examples/retention-cli/WALKTHROUGH.md) | Small worked example using a disposable Git repo |
| [Validation](DISTRIBUTION-QA.md) | Original source-distribution evidence and limitations |
| [Source snapshot](SOURCE-SNAPSHOT.md) | Original archive identity and preservation rules |

## Verify the checkout

With Python 3.10+ and Git available, from the root of this repo:

```sh
python -B framework/scripts/verify_distribution.py
python -B framework/scripts/run_example.py
```

The first command verifies all files in the preserved framework directory against its manifest. The second runs the synthetic sample in a temporary Git repository, not your product repo. Neither is an independent release gate or proof that an AI client will behave identically.

## Distribution and rights

The framework’s first-party code and documentation are distributed under the repository MIT license. Third-party components retain their own license terms. Keep their notices with redistributions. See [third-party notices](framework/THIRD-PARTY.md) and [distribution verification](DISTRIBUTION-QA.md). Provision the pinned native tools separately as described in the [tool registry](framework/TOOL-REGISTRY.md).
