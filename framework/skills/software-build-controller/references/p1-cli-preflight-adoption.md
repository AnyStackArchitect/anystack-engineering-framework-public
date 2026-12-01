# P1 development-time preflight

For workflow or shell edits, invoke the installed `software-cli-preflight` tool skill by name and follow its exact manifest-backed command instructions. Only scan selected `.github/workflows` or actual shell scripts (standalone or exported). Capture `gate-summary.json`, `tool-report.json`, `gate-report.md`, and `verify_gate.py` final-source check. The tool itself owns a real offline runtime and a pinned native archive manifest. Do not recreate scanner logic inside this controller.

Do not count a CI preflight as final product behavior, security approval, or independent release. A fix invalidates prior scan evidence. Handoff to Software Release Gatekeeper after changes are frozen; the gatekeeper reruns checks on the exact candidate. Network-only zizmor audits remain not covered.
