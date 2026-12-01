# Engineering workflow

## Ownership

The user owns product intent, decisions, scope lock and authorization. The Build Core owns state; the Compiler owns the pre-implementation plan; the Build Controller owns implementation orchestration; the Test Architect owns test design; the Gatekeeper owns independent final validation; the Release Publisher owns publication after CLEAN. Specialists have bounded responsibilities and cannot grant release approval.

| Stage | Input | Owner / activity | Exit evidence |
| --- | --- | --- | --- |
| Discover | Problem, repo or product concept | User + planning session; research decisions and alternatives | Draft feature outline, explicit open decisions |
| Lock | Reviewed outline | User approval | Versioned locked requirements, frozen behavior and non-goals |
| Ground | Locked scope | Build Core + Compiler inspect Git, code, architecture, tests, dependencies and runtime | Exact baseline and relevant working set |
| Context ready | Working set | Compiler applies context readiness gate | CONTEXT READY or CONTEXT INCOMPLETE with evidence to collect |
| Contract | Ready context | Compiler with applicable specialists | Complete implementation contract, tests and acceptance map |
| Build | Contract + authorization | Controller + builder on dedicated branch | Implementation, durable regressions, development check results |
| Candidate | Feature ready for review | Controller records exact candidate and packages as applicable | SHA/tree/artifact IDs and required gate matrix |
| Review / remediate | Frozen candidate | Applicable specialists and independent reviewer | Findings returned to builder, or scoped passing evidence |
| Independent gate | Exact final candidate | Gatekeeper runs full applicable independent suite | CLEAN only after zero additional fixes required |
| Merge | CLEAN + authorization | Controller verifies merge and necessary post-merge checks | Tested content matches merged content |
| Publish | Proven artifacts + authorization | Release Publisher | Version/tag, packages, hashes, release notes and channel proof |
| Resume | Prior build state | Core + Controller reconcile against live repo | Current proof, stale proof, next valid action |

## Planning contract

Use the original `skills/implementation-contract-compiler/references/context-readiness.md` and `templates/IMPLEMENTATION-CONTRACT.md`. The working set identifies exact entrypoints, implementations, callers, consumers, types, registrations, tests, schema, manifests and frozen contracts. Every included file must answer a concrete question. If large, compress it into an Implementation Capsule retaining exact identity, file/symbol map, invariants, decisions, tests and implementation order. Do not invent file names or force architecture layers absent from the repo. Minor implementation details may remain for the builder only where safely constrained by established patterns.

Planning state: `OUTLINE -> LOCKED -> REPO GROUNDED -> CONTEXT READY -> CONTRACT READY -> BUILD HANDOFF`. Material uncertainty stops contract readiness, not unrelated permitted evidence collection. Do not code under the compiler.

## Build cycle

`BASELINE -> BUILDING -> CANDIDATE -> REVIEW -> NEEDS_FIX -> CANDIDATE -> ... -> CLEAN -> PUBLISHABLE -> RELEASED`.

An accepted candidate may proceed directly from REVIEW to CLEAN if every applicable independent check passes without fixes. A failed gate returns findings without editing. The builder corrects the issue, adds permanent regression coverage where practical, records new candidate identity and invalidates affected old evidence. Run the full required independent final suite again on that candidate. Do not make post-pass code/package changes and keep claiming CLEAN. Verify merged tree/artifact identity rather than assuming a squash merge retains the same commit. Explicitly separate non-runtime docs changes from package-affecting changes. Preserve historic failed/stale attempts.

## Required evidence families

Apply the original Release Gatekeeper matrix. Always document applicability rather than skipping inconvenient checks. Typical evidence includes regression, bug/edge, smoke, syntax/static, platform matrix, feature-specific behavior, security, actual UI/API/CLI paths, calculations, installation and upgrade, backup/restore when promised, and docs/version/release alignment. CI result alone does not prove a feature-specific requirement unless it actually exercised it. Compare exact candidate identity at test and handoff.

## Independence

In a single-agent environment, separate builder and review sessions, freeze artifacts, and use the reviewer in read-only mode. A different session does not by itself prove independence; require actual independently derived expected results and recorded evidence. Where feasible use a separate reviewer or human operator. Never claim independence when the same author performed only a self-check. A final gate that discovers defects and fixes them is not the clean pass.

## State and retention

Use the existing build-state schema in `skills/software-build-core/references/state-schema.md`. Keep one authoritative record; the templates are starting points, not parallel ledgers. Use shared evidence envelopes where needed, mapping exact run/candidate and artifact hashes. They link evidence without approving a release. Retain source hashes, expected/observed behavior, runtime/versions, scope, exclusions, and open findings. Never store raw secrets in portable artifacts.
