# Technical example verification matrix

Use only the rows applicable to the example, but do not skip a row merely because the command looks familiar.

| Area | Verify | Typical evidence |
|---|---|---|
| Identity | Exact command, cmdlet, binary, module, API endpoint, schema, file type | official docs, help output, schema |
| Version | Introduced/deprecated behavior, edition, platform, shell | release docs, compatibility matrix |
| Syntax | Parameters, quoting, escaping, indentation, object shape | parser/linter, help, official example |
| Prerequisites | packages, modules, features, paths, services, connectivity | install/prereq docs |
| Privilege | required role, sudo/admin, RBAC, API scope | security/RBAC docs |
| Context | current directory, target cluster/server/tenant, shell, namespace | procedure context |
| Inputs | placeholders, object names, paths, IPs, credentials, IDs | publication text + safe sample rules |
| Scope | one object vs all objects, local vs cluster-wide, tenant/account scope | official behavior docs |
| Mutability | read-only/state-changing/destructive | command semantics |
| Side effects | restart, lock, deletion, outage, retention/security impact | admin docs, lab evidence |
| Ordering | required sequence and dependencies | procedure docs/lab |
| Success | expected output/state and verification command | lab or official docs |
| Failure | common failure mode and how reader detects it | docs/lab |
| Rollback | feasible rollback/recovery path or explicit irreversibility | admin/recovery docs |
| Security | secrets, TLS, auth, permissions, firewall, trust | security docs |
| Recovery | backup/restore/replication/failover implications | recovery docs/lab |
| Prose alignment | example actually supports the surrounding claim | article/book comparison |
| Execution proof | whether actually executed, where, version, result | captured lab evidence |

## Verification strength

Record one or more evidence modes:

- `LAB_EXECUTED`: run in a safe representative environment with observed result.
- `PARSER_VALIDATED`: parsed/linted/schema-validated without executing behavior.
- `PRIMARY_DOC_VERIFIED`: exact behavior/syntax supported by authoritative primary documentation.
- `STANDARD_VERIFIED`: supported by an applicable standard/specification.
- `DESK_REVIEWED`: reasoned review only; never treat this as equivalent to execution.

A syntax parser can prove structure, not operational behavior. Vendor documentation can prove documented behavior, not that a particular environment satisfies prerequisites. Lab execution can prove observed behavior for that lab baseline, not universal support outside it.
