# Third-party components and sharing boundaries

The repository MIT license covers the first-party framework. Bundled third-party components retain their respective licenses. Keep the applicable notices with redistributed copies. The [native inventory](skills/slopvac-editorial-gate/licenses/native/NATIVE-NOTICE-INVENTORY.json) records the source, license, and build evidence for the vendored native extensions.

| Component | Notice and provenance | Disposition |
| --- | --- | --- |
| P1 actionlint, zizmor, ShellCheck | `skills/software-cli-preflight/licenses/`, `references/provenance-and-licensing.md`, `assets/upstream-manifest.json` within that skill | All three native archives and the combined original executable are excluded. Recipient obtains the pinned release archives and reconstructs the original engine locally. ShellCheck is GPL-3.0; do not redistribute a restored binary without addressing corresponding-source obligations. |
| Betterleaks | `skills/secret-disclosure-preflight/licenses/BETTERLEAKS-MIT.txt` and pinned release manifest | MIT notice retained; the operator acquires the pinned archive separately. |
| SlopVac / Vale / CPython / dependencies | `skills/slopvac-editorial-gate/licenses/THIRD-PARTY.md`, individual license texts, vendored dist-info notices and offline manifest | SlopVac source and vendor wheel notices are retained. Vale and the CPython interpreter are provisioned separately. The upstream SlopVac license is reproduced in full. |
| REA, Ghidra, engineering gateway, Git, hosted services | Their respective official projects, terms and licenses | Not bundled; configure/install separately under recipient authority. |

No credentials, executable product builds, original repository source trees, production topology or account bindings are included. Skill names and release references do not imply vendor endorsement. Preserve applicable notices in downstream copies.
