# AnyStack Software Engineering Framework
**v1.0.1 | Portable engineering workflow**

This is a software development process, not an application or an autonomous service. Use it with a coding agent and your own authorized repository. It separates the decisions about what to build from implementation and independent verification.

## Get started in 10 minutes

1. Read [README.md](README.md) and [INSTALLATION.md](INSTALLATION.md). Unpack the framework into its own folder, outside your project until you choose what to install. Review the files before allowing code execution.
2. Choose ChatGPT (individual skill uploads if supported), Codex (repo-local skills and `AGENTS.md`), or another agent (explicitly read the workflow and skills). Start with the four core skills plus the Release Gatekeeper. The router will select optional specialists as needed.
3. Connect your own GitHub account or give the coding agent an authorized checkout. Configure your own test environments. Do not transfer someone else's credentials or production configuration.
4. For a new feature, explain the outcome you want. Read [ENGINEERING-WORKFLOW.md](ENGINEERING-WORKFLOW.md), [SKILL-ROUTING.md](SKILL-ROUTING.md), and the feature-outline template. Ask the agent to identify and reconcile decisions. Approve the outline yourself.
5. Say **Outline is locked. Run the compiler.** Review the completed implementation contract and give it to the builder. No product code is changed by compilation.
6. Authorize the bounded build. When ready, ask a separate reviewer to validate the exact candidate. A failed check goes back to the builder. Only an unchanged candidate that passes all applicable independent checks may advance.

## Copy this into your first planning session

> Use the AnyStack Software Engineering Framework for this project. Read START-HERE.md, ENGINEERING-WORKFLOW.md, SKILL-ROUTING.md and the applicable skill files. Start by establishing the repository identity, current build state and intended outcome. Work with me to develop a feature outline. Do not write product code until I lock the scope and the implementation contract is ready. Identify unavailable tools explicitly; never invent evidence.

## The included example

[examples/retention-cli/WALKTHROUGH.md](examples/retention-cli/WALKTHROUGH.md) follows a small Python CLI feature from requirements to repository-grounded plan and observed tests. It is intentionally not marked independently release-approved. Try it first if the process is new to you.

## Where to go next

- [Workflow and state transitions](ENGINEERING-WORKFLOW.md)
- [Skill routing](SKILL-ROUTING.md)
- [Tool registry](TOOL-REGISTRY.md)
- [Ready-to-use prompts](prompts/WORKFLOW-PROMPTS.md)
- [Templates](templates/README.md)
- [Integration setup](integrations/README.md)
- [Distribution verification](VALIDATION.md)
