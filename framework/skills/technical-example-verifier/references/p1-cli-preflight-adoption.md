# P1 ShellCheck integration for copyable examples

Invoke `software-cli-preflight` only for applicable scripts and complete extracted shell code examples. Do not execute commands merely to lint them. For a Markdown fenced block, record article file/hash, fenced block ID, original start line, export file/hash, shell dialect/shebang, and the deterministic line-offset rule before lint. Map each SC diagnostic back to the original article line. After a prose/code edit, regenerate extraction and rerun; an earlier export scan does not prove the edited content.

ShellCheck v0.11.0 is pinned and runs offline via the tool skill; its P0 evidence checker binds the exact extracted source bytes. Treat PASS as static syntax/lint evidence, not as proof that a command is safe, has correct vendor semantics, or will execute successfully on a target production platform. PowerShell examples require a Windows-compatible parser or independent manual verification.
