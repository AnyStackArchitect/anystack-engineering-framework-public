# Integration and execution setup

Use [ENVIRONMENT-PROFILE.md](ENVIRONMENT-PROFILE.md) in the recipient's project; do not publish filled environment/credential details. Integration configuration is not a portable secret. Do not register MCP servers, enroll credentials, install packages, open firewall rules or deploy agents automatically.

## Repository and CI

Use an authenticated GitHub connector or a local authorized Git clone. Start read-only: inspect current default branch, head, exact tree, open PRs/issue scope and CI/test definitions. A shallow checkout may lack needed history. Before editing, confirm approved branch, worktree cleanliness and scope; do not overwrite existing changes. Use a dedicated branch from the agreed baseline. On merge, compare tree/content identities and run required post-merge checks. CI, secrets, hosted runners and protected branches are configured by the recipient in their own repository. Do not create workflow files or runner credentials merely by loading this framework.

## Optional engineering MCP

Install or connect your own approved gateway/service under its documented deployment process. Record endpoint identity, server version, transport, reachable tool list, effect scopes, data-handling policy and authorization. Use the live tool descriptions and schemas, not guessed namespaces. Verify the actual connection from the client that will execute the task. Never substitute an unapproved connection just because the intended endpoint is inaccessible. Record required unavailable tools as BLOCKED; the core workflow still works for ordinary source builds.

## Optional REA

Follow `skills/run-through-rea/references/rea-routing.md`. Example alias `rea-analysis` is a placeholder. Configure your own REA MCP worker and optional provider; discover target-free capabilities using the actual supported session call. Verify provider/version and static inspection support. A file on the client is not automatically readable on a remote worker. Explicitly authorize staging, verify hashes before/after transfer, restrict permissions and avoid unapproved customer data. Never run unknown binaries by default. Static analysis cannot prove runtime behavior or release safety. No preconfigured worker or private connection is shipped.

## Execution environments

Record OS, architecture, Python/tool versions, supported runtime matrix, access scope, disposable test host or container, build/test commands, artifact output location and retention. Native P1/P2/SlopVac assets require compatible Linux x86-64 workers. Actual isolation (network, credentials, mounts, privilege, CPU/memory, cancellation) is a property to test, not infer. A VM or container does not itself prove isolation. Keep secrets outside the framework tree and QA reports.
