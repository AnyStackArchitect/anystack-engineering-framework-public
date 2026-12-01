---
name: software-deployment-verifier
description: Independently verify that a software release artifact can actually be installed, deployed, upgraded, started, backed up, restored, and operated from a clean environment. Use when the user asks for a clean-install test, deployment smoke test, Docker/package validation, installer verification, backup/restore test, upgrade test, public GA preflight, or wants proof that the packaged artifact—not just the source tree—works. Especially useful for internal web apps, services, Docker releases, GitHub Pages deployments, and self-hosted tools.
---

# Software Deployment Verifier

Verify the artifact users will receive, not merely the repository that produced it.

## Independence

Default to verification-only. If deployment changes are required, mark FAIL, hand the defect to the builder/publisher, then verify the new artifact from the beginning.

## Establish artifact identity

Record:

- source commit/tree
- version
- tag
- package/archive checksum
- container image digest/tag
- installer checksum
- deployed site commit/build identifier where available

Reject ambiguous "latest" proof when the release requires a specific immutable artifact.

## Clean-environment install

Prefer a genuinely clean host/container/VM or a reproducibly cleaned environment.

Validate:

- prerequisite documentation is complete
- every prerequisite is actually installed or detected
- lockfiles/manifests are honored
- build tools required by install instructions are included in prerequisites
- install commands work exactly as documented
- relative paths remain portable
- manifests/checksums do not embed machine-specific absolute paths
- services start after install
- initial configuration/bootstrap is possible

Missing packages such as `rsync`, package-manager setup, or build-tool installation are deployment failures even if the developer host already had them.

## Runtime/deployment smoke

Prove the deployed artifact:

- starts and stays running
- exposes only intended listeners
- returns readiness/health
- serves the browser UI
- performs primary user flows
- writes to expected data/log locations
- survives restart
- displays the expected version

For hardened internal services, verify localhost-only internal ports and intended HTTPS front-door behavior where those are product requirements.

## Container/image validation

When applicable:

- build from clean context
- verify immutable version tag plus intended moving tag
- inspect exposed ports and runtime user
- run smoke tests against the built image
- verify registry digest after push
- pull the published image and rerun a representative smoke test

Do not assume the local image and pushed registry image are identical without digest proof.

## Upgrade validation

For every supported upgrade path:

1. Install the supported prior version.
2. Create representative persistent state.
3. Upgrade using documented procedure.
4. Validate schema/config migration.
5. Confirm existing data remains usable.
6. Confirm new version and core workflows.
7. Test rollback only when the product promises rollback.

## Backup and restore

A backup is not proven because a file exists.

Verify:

- backup command/workflow succeeds
- correct database/application context is captured
- required config/secrets are handled appropriately
- artifact is portable
- restore into a clean/recovery environment succeeds
- application starts from restored state
- representative data/config is present and correct

## Deployment-environment controls

Where applicable verify:

- SELinux/AppArmor state expected by the product
- firewall rules
- service manager configuration
- permissions/ACLs
- reverse proxy/TLS
- DNS/base URL behavior
- scheduled tasks/timers
- environment variables/secrets

Do not silently require disabling security controls to make the product work.

## Public/static deployment

For GitHub Pages or static frontends:

- verify built files correspond to intended commit/version
- inspect live site after deploy
- verify primary links/actions
- confirm stale assets are not being served
- confirm docs/README point to the correct live URL

## Verdict

### PASS
The exact artifact was successfully installed/deployed and required lifecycle tests passed without artifact changes.

### FAIL
The artifact, docs, prerequisites, runtime, upgrade, backup/restore, or deployed output is incorrect.

### BLOCKED
A required clean environment, platform, credential, or published artifact is unavailable.

Return artifact identity and exact evidence.

Read `references/deployment-matrix.md` for the default matrix.
