# the analysis worker runtime qualification: NOT EXECUTED

Ubuntu CI is not Rocky Linux readiness proof. No Rocky services, user/group permissions, Podman configuration or credentials were touched by this portable distribution. This is a **future independent validation matrix**, subject to exact-worker identity and separate execution permission.

| Test | Required observed proof | Consequence if absent |
| --- | --- | --- |
| Worker identity and versions | Rocky release/kernel, service executable digest, Podman version, tool inventory, SELinux mode/context | Do not assert reproducibility |
| Permission boundaries | Effective UID/GID, writable mounts, rootless Podman, denied read/write and escalation attempts | Active execution BLOCKED |
| SELinux isolation | Actual denials/log labels under enforcing configuration, documented bind-mount labels and restore behavior | No isolation assurance |
| Resource isolation | Measured CPU/memory/PIDs/file-size/storage caps applied by worker/container to oversized synthetic files | Unbounded workload risk |
| Cancellation | Cancel long-running synthetic job, verify group termination, bounded grace, no orphan descendants, retained partial evidence | Do not assert safe cancellation |
| Crash/reboot recovery | Interrupt worker and restart; prove idempotent resume/cleanup, output manifest integrity, retained source hash | No recoverability assurance |
| No-network/offline property | Observed container networking rules and denied attempts if offline claim made | Do not claim enforced offline operation |
| Evidence retention/security | Verify immutable originals, separate derived directory, atomic manifests, restrictive access, no secret leakage | Do not move customer evidence |
| Cross-platform claim | Repeat on target Rocky after any Ubuntu tests; record exact versions, exit codes and hashes | CI PASS is not Rocky PASS |

Tests affecting actual Rocky/Podman/SELinux or installing missing tools require separately bounded authorization. Record observed failure, time and rollback; never silently repair configuration during the independent gate.
