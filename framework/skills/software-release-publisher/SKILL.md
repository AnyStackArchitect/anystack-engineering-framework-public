---
name: software-release-publisher
description: >-
  Publish a software build that already has current independent CLEAN evidence on the exact
  candidate. Use for version/tag creation, release notes and changelog, packaging,
  checksums/manifests, registry or Pages publication, channel verification, and final release
  handoff. Own release hygiene only; do not refactor, debloat, or change production behavior.
  Route code cleanup to safe-code-debloater and any material behavior change back through the
  build and release gates.
---

# Software Release Publisher

Turn a proven candidate into a coherent, traceable release without changing what was proven.

## Entry gate

Require a current `CLEAN` result from `software-release-gatekeeper` or equivalent evidence on the exact candidate.

If production code, calculations, dependency versions, installer logic, deployment manifests, generated runtime assets, or tests materially change during publishing, stop. The candidate must return to the appropriate verification gate.

Documentation-only corrections may still require targeted revalidation when they change install or operational instructions.

## Release identity

Establish one canonical release identity:

- semantic/internal version
- release/RC label
- source SHA/tree
- tag
- artifact checksums/digests
- image tags/digests
- deployed site build identity where applicable

Ensure every surface agrees.

## Version and documentation pass

Update only what is stale or release-sensitive:

- version files
- changelog
- README current-version/status text
- installation prerequisites
- deployment commands
- upgrade notes
- backup/restore notes
- security/deployment guidance
- release notes

Do not rewrite solid documentation merely to create activity.

Remove or resolve visible:

- TODO/placeholder text
- obsolete screenshots
- stale prerelease wording
- wrong URLs
- old version references
- broken badges

## Package/release artifacts

Build release outputs from the proven candidate.

Examples:

- ZIP/tar package
- installer
- Python/Node package
- Docker image
- GitHub Pages/static build
- checksums/manifest
- release notes

Prefer immutable artifacts. Manifests should use portable relative names, not workstation-specific absolute paths.

## Container publishing

When applicable:

- publish immutable version tag
- update moving tag such as `latest` only when intended
- capture registry digest
- verify pushed digest matches the artifact expected
- retain the exact image identity in release notes or release evidence

## Release hygiene

Release hygiene is limited to files/state needed to ship the already-proven candidate. It is not a code-cleanup or refactoring phase. If maintainability cleanup, dependency pruning, architectural simplification, or behavior-affecting changes are needed, stop and route them through `safe-code-debloater` or the normal build cycle, then require fresh gate evidence.

Before final release:

- remove only release-temporary/test-debug artifacts that are proven not to be part of product behavior
- keep permanent regression tests
- close or supersede stale release PRs where appropriate
- ensure main/default branch reflects intended release state
- preserve clean Git history appropriate to the project
- ensure roadmap/status language is accurate

For public release, use the existing disclosure/screenshot sanitization workflow to inspect repository history, screenshots, examples, logs, fixtures, metadata, hostnames, IPs, usernames, tokens, and customer identifiers.

## Release channels

Publish only the channels the project actually uses. Examples:

- GitHub release/tag
- container registry
- package registry
- GitHub Pages/static website
- install bundle

Verify each published channel after publication. A successful push command is not proof that the consumer-facing artifact is correct.

## Post-publish verification

Perform a narrow release sanity check:

- tag points to intended content
- release page/version text is correct
- downloadable artifacts match recorded checksums
- image digest is correct
- live site shows intended build
- install docs reference the released version

If this check exposes a functional defect, release proof is invalid and the candidate returns to the build/gate cycle.

## Output

### Released identity
Version, tag, SHA/tree, artifacts/digests.

### Published channels
What was actually published.

### Documentation state
What changed and why.

### Post-publish proof
Evidence the consumer-facing artifacts match the intended candidate.

### Remaining deferred work
Only genuinely deferred items; do not call defects "future enhancements."

Read `references/release-checklist.md` before finalizing.
