---
name: software-production-hardener
description: Harden a software application before release by reviewing security boundaries, startup/runtime behavior, secrets, authentication, request handling, storage, concurrency, failure semantics, logging, dependency safety, and production defaults. Use when the user asks for a production pass, hardening pass, security sanity check, bug hunt beyond normal tests, failure-mode review, or wants an app made safer without redesigning accepted behavior. Appropriate for web apps, Windows services, Node/Python applications, internal tools, and infrastructure utilities.
---

# Software Production Hardener

Challenge the application as production software. Preserve accepted functionality while removing unsafe assumptions and fragile behavior.

## Scope rule

Hardening is not a redesign pass.

- Do not change accepted UI merely because a different design is possible.
- Do not alter verified calculations unless the security/failure issue requires it.
- Prefer surgical fixes.
- Add regression tests for every material hardening defect fixed.

## Review areas

### Startup and configuration

Verify:

- invalid ports/paths/config fail clearly before partial startup
- required secrets/config are validated
- weak/default/placeholder credentials are rejected in production
- demo/sample data is opt-in
- service process exits non-zero on fatal bind/startup failure
- bootstrap failures remain diagnosable
- version/runtime prerequisites are explicit

### Authentication and authorization

Verify:

- anonymous access matches the product contract
- privileged actions are enforced server-side
- role/permission checks cannot be bypassed by direct API calls
- service/machine identity is distinct from human identity where required
- session/bootstrap/break-glass behavior fails safe

### Secrets

Verify:

- secrets are not committed
- secrets are not returned through settings APIs
- logs do not expose credentials/tokens
- stored secrets use appropriate OS/application protection
- example config contains placeholders only
- secret replacement/rotation has a supported path

### Network exposure

Verify:

- production bind defaults are conservative
- HTTPS/reverse proxy expectations are clear
- direct listeners require intentional opt-in where appropriate
- firewall guidance is scoped to required networks/profiles
- outbound dependency destinations are explicit

### Request and input safety

Review:

- request/body size limits
- path traversal
- unsafe file serving
- header injection
- XSS/HTML escaping
- unsafe URL schemes
- command/shell injection
- dynamic eval/Invoke-Expression equivalents
- SQL construction
- object/prototype pollution
- malformed JSON/config

Prefer argument-array process execution over shell-string execution.

### Dependency/transport behavior

Verify:

- timeouts exist
- partial TCP/protocol responses are handled correctly
- oversized dependency replies are bounded
- TLS verification is not disabled
- connection errors become bounded failures rather than hung workers
- retry/backoff behavior does not silently lose events

### Persistence and state

Review:

- transactions cover logically atomic state changes
- failed writes roll back cleanly
- deletion during in-flight work cannot recreate deleted state
- corrupt historical/optional data does not destroy current service availability
- data integrity checks are appropriate to startup and readiness paths
- stale data is visibly distinguished from current successful state

### Concurrency

Challenge:

- duplicate requests
- polling overlap
- worker limits
- delete/update races
- repeated escalation/retry events
- restart during work
- idempotency where required

### Unknown/failure semantics

Unknown is not healthy.

- missing numeric telemetry must not become zero
- partial inventory must not produce optimistic totals
- failed collection must not overwrite last good state
- health/capacity outputs should fail closed when prerequisites are incomplete

### Logging and observability

Verify:

- fatal startup/runtime/dependency failures are logged
- logs rotate or have bounded retention
- sensitive data is sanitized
- readiness endpoint proves enough to detect application/storage failure without running expensive destructive checks

### Browser/static behavior

Review:

- unsupported methods return correct status
- HEAD/static behavior is sane
- cache policy will not strand stale JS after upgrades
- user-derived values rendered as HTML are escaped
- buttons/forms are actually wired
- dependency errors are visible enough for operators to act

## P1 workflow-security static analysis

When a project contains GitHub Actions workflows, invoke the installed `software-cli-preflight` tool skill's **offline zizmor** scan on the selected `.github/workflows` inventory and read the original audit IDs, confidence, severity, and source locations. Actionlint can corroborate syntax and injection patterns, but a static PASS is not an application security clearance. Require a final-source hash match for release-facing claims. Investigate dangerous triggers, token permissions, template injection, credential persistence, and unsigned/unpinned actions as applicable; never silently suppress a finding or assume online-only zizmor audits were performed. See `references/p1-cli-preflight-adoption.md`.

## Testing expectation

Hardening findings should become durable tests where practical.

Common valuable regressions include:

- weak credentials rejected
- invalid port rejected
- bind failure exits non-zero
- request too large rejected
- traversal blocked
- dependency timeout bounded
- partial dependency response handled
- deletion race preserved
- unknown telemetry preserved
- stale/legacy state fails closed

## Handoff

Return:

### Findings
Severity-ranked defects with file/path/function evidence.

### Required fixes
Smallest safe remediation for each defect.

### Regression additions
Permanent tests that should accompany the fix.

### Release impact
Whether the candidate must return to BUILDING/NEEDS_FIX.

Do not declare the final release clean; that belongs to `software-release-gatekeeper` after fixes.

Read `references/hardening-checklist.md` for a compact sweep.
