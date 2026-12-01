# Distribution verification

v1.0.1 was independently reviewed and qualified using an isolated Linux x86-64 installation with CPython 3.13.16. The qualified runtime passed 139 Linux tests, the native P1, Betterleaks, and SlopVac checks, and all 20 sample-project checks on Windows and Linux.

The public package adds onboarding and third-party notices and retains the qualified runtime bytes. See the [source snapshot](SOURCE-SNAPSHOT.md) for the input archive identity and [native notices](framework/skills/slopvac-editorial-gate/licenses/native/README.txt) for upstream build and attribution evidence.

Run these checks from the repository root:

    python -B framework/scripts/verify_distribution.py
    python -B framework/scripts/run_example.py

The release download has received subsequent documentation-only corrections after the original v1.0.1 tag; the tag is preserved for historical/source-link continuity. The current downloadable ZIP, not the tag tree, is the distribution being checked. The accompanying `SHA256SUMS` records the current package identity; the historical qualification results above should not be interpreted as a new native-tool matrix run on a modified release.

Native workflows require separately provisioned tools. Use the documented worker and tool pins in the [tool registry](framework/TOOL-REGISTRY.md). Qualify optional integrations and agent behavior on the intended client before relying on them for a project.
