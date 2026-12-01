# Software test taxonomy

Use the smallest layer that proves the intended behavior, then add broader layers where integration risk exists.

## Unit

Best for deterministic pure logic, parsers, policy evaluation, formatting rules, calculations, and validation.

## Contract/API

Best for request validation, authorization, response schemas, error semantics, idempotency, and backward compatibility.

## Integration

Best for database transactions, queues, background jobs, filesystem behavior, SMTP/webhooks, authentication middleware, and cross-module state.

## UI behavior

Best for rendered state, forms, validation, navigation, disabled/loading/error states, and action outcomes.

## Smoke

Proves that a production-like process starts and critical user paths work end-to-end. Smoke should be small but meaningful.

## Platform-specific

Windows/PowerShell, Linux, browser, Node/Python/runtime versions, containers, service managers, filesystem permissions, or other environment-sensitive behavior.

## Deployment / clean install

Proves prerequisites, install instructions, service start, first-run configuration, upgrade, backup/restore, and removal/rollback as applicable.

## Security negative tests

Authentication bypass, authorization bypass, path traversal, injection, CSRF/session handling, secret leakage, unsafe defaults, request limits, and dependency failure leakage.

## Concurrency / race

Background poll vs deletion, duplicate submissions, concurrent writes, retry queues, locks, transactions, and shutdown/restart boundaries.

## Recovery / migration

Database schema migration, upgrade/downgrade policy, backup restore, corrupt history tolerance, config migration, and rollback.

## Test selection heuristic

A feature normally needs:

- unit tests for deterministic logic
- contract tests for externally callable behavior
- integration tests for persistence/dependencies
- UI tests when behavior is user-facing
- smoke coverage for the primary happy path plus at least one critical failure path

A discovered bug needs the narrow regression that reproduces it plus any broader test implied by the root cause.
