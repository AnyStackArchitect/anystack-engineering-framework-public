# v1.0.1 publication snapshot

This repository contains a history-free publication snapshot of the qualified v1.0.1 distribution. The input archive SHA-256 was:

    666a8d38bbe1847d504aa02f4f56468057c8fe4b5d69c068fa087e87f7e112c4

The publication snapshot preserves the framework scripts, runtime pins, native extension bytes, workflow and prompt templates, and sample project. It adds public onboarding and supplemental native notices. See [Distribution QA](DISTRIBUTION-QA.md) and the [native notice inventory](framework/skills/slopvac-editorial-gate/licenses/native/NATIVE-NOTICE-INVENTORY.json).

The v1.0.1 tag is the original public source snapshot. On December 1, 2026, the existing release download was refreshed for documentation and disclosure cleanup; the downloadable ZIP therefore is not byte-identical to the immutable tag tree. This subsequent documentation-only correction fixes first-run commands while keeping v1.0.1 and the same release URL. Check the current `SHA256SUMS` asset alongside the release ZIP to identify its exact bytes. Executable scripts, test fixtures, and the sample implementation remain unchanged.

Release checksums identify the current public archive. Run the integrity verifier from the repository or ZIP extraction root after extraction:

    python -B framework/scripts/verify_distribution.py
