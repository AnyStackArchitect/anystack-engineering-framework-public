# Release gate matrix

Use only applicable rows; do not omit a row merely because it is inconvenient.

| Family | Typical proof |
| --- | --- |
| Candidate identity | SHA/tree/tag/artifact digest |
| Syntax/static | parser, lint, format, types, module load |
| Regression | full permanent automated suite |
| Bug/edge | targeted adversarial checks |
| Smoke | startup plus real primary workflows |
| Browser/UI | clickable actions, state updates, error display |
| API/CLI | shipped endpoints/commands and failures |
| Reports/exports | actual generated outputs and download paths |
| Calculations | known-answer, invariants, parity |
| Runtime/platform | every supported material matrix leg |
| Deploy/install | clean-host or clean-environment artifact test |
| Upgrade | supported prior version to candidate |
| Backup/restore | create, restore, prove service/data |
| Security | auth, secrets, input, network, dependencies |
| Docs/version | README/install/changelog/tag alignment |
| Post-merge | tested content equals merged/released content |

Clean means every applicable row is green and no fix follows the pass.
