# Restore the P1 native engine

The combined original zipapp is not distributed in this framework. Obtain these exact, official Linux x86-64 assets yourself from the release pages in `../assets/upstream-manifest.json`:

- actionlint 1.7.12: `actionlint_1.7.12_linux_amd64.tar.gz`
- zizmor 1.30.1: `zizmor-x86_64-unknown-linux-gnu.tar.gz`
- ShellCheck 0.11.0: `shellcheck-v0.11.0.linux.x86_64.tar.gz`

Place the archives in a separate directory. From this skill root run `python3 scripts/restore_engine.py --archives /path/to/archives`. The byte recipe contains the original Python zipapp framing/adapter, not the native archives. Every archive and final zipapp SHA-256 must match. No internet call, installation or execution occurs in the restore helper. It refuses overwrite. Native wrapper still verifies executable versions and source coverage. Run the original test suite on a clean Linux x86-64 worker before relying on it. If you redistribute a locally restored engine, you must address GPLv3 corresponding-source obligations. Do not substitute a different version or weaken the checks. The initial distribution manifest permits only the exact restored asset as a locally added file.
