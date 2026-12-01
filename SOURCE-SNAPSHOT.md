# v1.0.1 publication snapshot

This repository contains a history-free publication snapshot of the qualified v1.0.1 distribution. The input archive SHA-256 was:

    666a8d38bbe1847d504aa02f4f56468057c8fe4b5d69c068fa087e87f7e112c4

The publication snapshot preserves the framework scripts, runtime pins, native extension bytes, workflow and prompt templates, and sample project. It adds public onboarding and supplemental native notices. See [Distribution QA](DISTRIBUTION-QA.md) and the [native notice inventory](framework/skills/slopvac-editorial-gate/licenses/native/NATIVE-NOTICE-INVENTORY.json).

Release checksums identify the public archive. Run the integrity verifier from the repository root after extraction:

    python -B framework/scripts/verify_distribution.py
