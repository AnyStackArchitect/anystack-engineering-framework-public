# Getting started

## 1. Obtain the framework

Clone this repository or download the versioned framework ZIP from its Releases page. Use your own authorized accounts when connecting the framework to a product repository or service.

```sh
git clone https://github.com/AnyStackArchitect/anystack-engineering-framework-public.git
cd anystack-engineering-framework-public
python -B framework/scripts/verify_distribution.py
```

Prerequisites: Git, Python 3.10+ for the portable scripts, and a supported coding agent. Native tool checks have additional requirements in the [tool registry](framework/TOOL-REGISTRY.md). Review all scripts and runtime assets before executing them. Do not run untrusted code in a production environment.

## 2. Choose how the agent will use the framework

| Mode | Setup |
| --- | --- |
| ChatGPT with Skills | Generate individual skill ZIPs, upload the selected skills if your account supports it, and supply the workflow files or authorized repository access. |
| Codex | Use an authorized checkout of the product repo. Install whole desired skill folders in the supported skill directory. Merge the framework's portable AGENTS template with existing project guidance. |
| Other agent / manual | Provide the relevant skill and reference files plus the workflow docs explicitly. Ensure the agent can access the actual product repository and run approved tools; otherwise obtain real evidence in your own environment. |

For ChatGPT, from this repository root, build the five starter skill ZIPs into a separate sibling directory:

```sh
python -B framework/scripts/package_skills.py --out ../individual-skill-zips --skill software-build-core --skill implementation-contract-compiler --skill software-build-controller --skill software-test-architect --skill software-release-gatekeeper
```

Upload the individual ZIPs only where your account supports native skills. Do not upload this entire repository as one skill. Add other specialists as the task requires. See the complete [installation guide](framework/INSTALLATION.md) for more detail, including P1 reconstruction and native runtime constraints. For Codex, use [framework/AGENTS.md](framework/AGENTS.md) as a product-repo template, not the root AGENTS.md which governs this framework repo itself. The framework can remain in a separate checkout; do not copy the entire distribution into your product tree by default.

## 3. Try the example

From the repository root, run:

```sh
python -B framework/scripts/run_example.py
```

Read [the sample walkthrough](framework/examples/retention-cli/WALKTHROUGH.md). It reconstructs a synthetic baseline and candidate in a temporary repo and runs actual development checks. It does not use your product checkout, certify release readiness or test the behavior of your AI client. Complete the proposed [behavior evaluations](framework/evaluations/README.md) on your own agent before adopting the process for production.

## 4. Start your own project

Open a new planning session and paste [SEED-PROMPT.md](SEED-PROMPT.md). Identify the product repository and desired outcome. Review and lock the feature outline, then invoke the compiler. Authorize implementation only after the contract is ready. Keep build state in the product project's own approved record. Ask for separate independent validation on the exact candidate before any approved release.

The seed prompt is the entry point. [Skill routing](framework/SKILL-ROUTING.md) tells the agent which specialists to load; the user does not need to memorize every skill name.
