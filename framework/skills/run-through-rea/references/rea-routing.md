# Target routing and remote staging

Use the tool schemas returned by the live REA MCP server; these are *operation names*, not fixed namespaces or guaranteed arguments. Do not infer capabilities solely from a name.

## Environment and access

- Intended Codex MCP alias: `rea-analysis`.
- Example only: `analysis-user@analysis-host.example`; substitute your own authorized host and account.
- REA entrypoint example: $HOME/.local/bin/rea.
- Ghidra installation example: $HOME/tools/ghidra.
- Analysis report directory example: $HOME/rea-reports.
- Example REA/Ghidra versions and paths are illustrative; verify the **active** connection. No recipient connection is preconfigured or qualified.
- `binary_session({})` is target-free discovery. Check per-tool availability and requirements instead of assuming Ghidra works for every target.
- Codex MCP registration is *client-local*. Installing a skill in ChatGPT or in a cloud Codex runtime does not automatically make the analysis worker's SSH-backed MCP endpoint reachable.

## Source-to-target planning

| Given input | Remote precondition | Safe next action |
| --- | --- | --- |
| Absolute Rocky path to existing artifact | Confirm readable regular file/valid directory and identity | Analyze directly through `rea-analysis` |
| Local Windows file (e.g., `C:\\...\\Setup.exe`) | Not directly readable by the analysis worker | Explain remote staging; obtain consent before SSH/SCP; verify SHA-256 at both ends |
| Two release archives | Both exact artifacts staged and identifiable | Compare inventories/selected components, then targeted binary or managed differences |
| GitHub repository URL | Repo itself is not an executable artifact | Identify compiled artifact or a supported JS directory; avoid downloading private repo content by surprise |
| ChatGPT upload | Not automatically present on the analysis worker | Request approved transfer route or use Codex-connected local file first; never invent a Rocky path |
| Website or running Windows app | Browser/process belongs to a different host | No claims of live inspection from the analysis worker without verified accessible browser endpoint/capture and permission |
| Sensitive/customer file | Authorization and safe-data-handling boundary | Decline unapproved transfer; propose sanitized or synthetic fixture |

When approved to stage a file, use an existing SSH identity/host-key trust configuration. Preserve file contents, do not follow symlinks into unrelated locations, restrict destination access, compute both source and destination SHA-256 and compare. Record target's remote absolute path. Do not overwrite existing artifacts or transfer raw support bundles without a scoped purpose. Avoid hardcoding host credentials, SSH private keys, or source binaries in this skill.

## Analysis selection

### Binary/container identity

- Use `inspect_artifact` for packaged artifact/directory inventory where supported. Root and container-entry coverage differ; presence/absence of children depends on the reported scope and completeness.
- Work from actual returned format. An `.exe` extension does not prove .NET; a `.dll` extension does not establish a native-only target.

### Windows/.NET assemblies

- Use `inspect_managed_artifact` for PE/CLI metadata, ideally with `detail: "summary"` where supported.
- Use `inspect_managed_members` with exact type names for member bodies, references, call edges and strings where relevant.
- Use `inspect_managed_native_boundaries` for P/Invoke and related declarations; use `verify_managed_native_boundaries` only with adequate native evidence.
- Use `compare_managed_members` for selected managed builds, respecting its limitations: unchanged members do not prove unchanged literal strings, packaged behavior, or runtime equivalence.
- NativeAOT, .NET single-file hosts, and unpacked managed deployment forms have explicit limits; do not claim complete coverage when REA did not admit them.

### Native binaries

- Choose the `ghidra` provider explicitly when supported and available through `open_binary`.
- Follow with `binary_overview`, selected `list_procedures`, `analyze_function`, and references/call-site inspection only as needed for the question.
- The first deep Ghidra query can take minutes. Avoid declaring failure solely because import was not complete when client timeout occurred; report timeout and use approved retry/recovery guidance.
- Ghidra pseudocode is a reconstruction, not original code. Static calls do not prove executed runtime paths.
- Use `close_binary` after an owned session when practical; do not close another investigator's session.

### JavaScript / Electron

- Use `analyze_javascript_application` for extracted package directories, bundles or ASAR-compatible inputs on the analysis worker. Request a summary when supported and page module evidence with `inspect_analysis_view`.
- Narrow semantic/feature questions with `trace_application_feature` or `trace_javascript_semantics` against authenticated earlier Evidence.
- Use `compare_application_versions` for version deltas with preserved artifact identities and compatible coverage; do not substitute static graphs for dynamic UI behavior.

### Other supported types

- Use `inspect_sqlite_database` only on a supplied authorized snapshot (preserve database/WAL context and read limits).
- For Go/Rust binaries, inspect embedded build/dependency metadata if corresponding tools are offered.
- For HAR/SAZ or website analysis, separate offline capture parsing from live network observation. Do not attach to a remote browser without explicit consent and a verified reachable endpoint.

## Analysis examples

1. **"Run through REA on ExampleApp-Setup.exe"**: Confirm file exists on the analysis worker or obtain staging permission; inventory installer and inspect supported internal binaries. No installer execution. State that installation success/security remain unproven.
2. **"Run through REA and compare the v1.3.5 and v1.3.6 packages"**: Verify two exact hashes, inspect selected package deltas and report changed dependencies/components. Do not infer build authenticity from version labels alone.
3. **"Run through REA on an application's JS bundle"**: Locate the extracted remote JS directory, collect module graph, inspect chosen parsing boundary, list partial/unknown coverage.
4. **"Run through REA"** with no unique target: Ask exactly which file, archive, app or build to inspect.
5. **"Run through REA"** when the server isn't exposed in a ChatGPT session: Report tool access unavailable. Point to an authorized local client connection, if one has been configured; do not invent results.
