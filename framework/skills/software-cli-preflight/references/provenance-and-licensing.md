# Upstream provenance, licenses, and redistribution

All three embedded release archives came from files uploaded by the user. Their SHA256 values matched GitHub's official release asset digest properties for the exact version/tag and asset name at build time (2026-10-09). This verifies byte equality against those release assets, **not** independently audited source-code security or authenticity of the upstream project account.

| Tool | Release | License | Official source |
|---|---|---|---|
| actionlint | v1.7.12 Linux amd64 | MIT | https://github.com/rhysd/actionlint/releases/tag/v1.7.12 |
| zizmor | v1.30.1 x86_64 linux gnu | MIT | https://github.com/zizmorcore/zizmor/releases/tag/v1.30.1 |
| ShellCheck | v0.11.0 Linux x86_64 | GPL-3.0 | https://github.com/koalaman/shellcheck/releases/tag/v0.11.0 |

Retain `licenses/ACTIONLINT-MIT.txt`, `licenses/ZIZMOR-MIT.txt`, and `licenses/SHELLCHECK-GPL3.txt`. The bundled binary releases are unmodified; the new Python orchestration code is separate, not a fork of those projects.

**ShellCheck GPL-3.0**: Distribution of its object code carries corresponding-source obligations. The exact upstream source tag is https://github.com/koalaman/shellcheck/tree/v0.11.0 and an upstream source archive is linked from the GitHub release/tag. Publicly redistributing this packaged skill requires checking that complete corresponding-source access is properly supplied under GPLv3 section 6. Merely including the GPL text and an upstream link may not satisfy every distribution arrangement; the redistributor must close that obligation. Do not claim that legal rights review is independently certified.

This skill is Linux x86-64 only. actionlint/ShellCheck are static-linked binaries; this zizmor build uses the GNU Linux dynamic loader. Its `--offline` flag prevents online audits and repository lookup, but the P0 process runner is *not* an OS-enforced network sandbox. The outer zipapp is SHA256-pinned by three trusted manifests, each embedded archive hash is verified, and the extracted native binary hash is also verified.

Runtime and packaging are reviewed for the given binary set and Python 3 shell environment. Do not replace a dependency version or download a new executable silently.
