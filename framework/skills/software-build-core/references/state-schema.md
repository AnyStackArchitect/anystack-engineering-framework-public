# Software build state schema

Use this as a logical schema. The storage format may be Markdown, JSON, YAML, an issue, or another project-native record.

## Identity

- project_name
- repository
- default_branch
- working_branch
- product_sha
- product_tree_or_artifact_id
- version
- build_number
- updated_at

## Scope

- objective
- in_scope[]
- out_of_scope[]
- frozen_areas[]
- product_rules[]

## Changes

For each material change:
- id
- description
- type: feature | bugfix | test | dependency | security | deployment | documentation | release
- commit_sha
- affects_candidate: true/false
- invalidates[]

## Defects

For each defect:
- id
- summary
- severity
- status: open | fixed-unproven | proven-fixed | accepted
- discovered_in_candidate
- fixed_in_candidate
- regression_test
- evidence

## Validation

For each validation run:
- id
- candidate_sha_or_artifact
- type: targeted | regression | bug-edge | smoke | platform | security | UI | calculation | deployment | upgrade | recovery
- environment
- started_at
- completed_at
- result: pass | fail | blocked
- findings[]
- fixes_required: true/false
- evidence

## Final gate

- state: open | failed | clean
- candidate_sha_or_artifact
- attempt_id
- required_checks[]
- clean_no_change_pass: true/false
- gatekeeper_evidence

## Release and deployment

- merge_state
- merge_commit
- tag
- package_ids[]
- container_image_ids[]
- deployment_targets[]
- published_urls[]
- release_notes_state

## Decisions and open items

- decisions[]
- assumptions[]
- open_questions[]
- next_valid_action

## Invalidation examples

- Production code fix after gate -> final gate becomes stale.
- Test-only addition after gate -> determine whether candidate artifact changed; usually rerun affected/full gate before claiming completion.
- README wording change outside runtime package -> runtime proof may remain current, but release-package verification may need rerun.
- Squash merge -> verify tree identity before transferring PR proof to `main`.

## Optional v1 exchange sidecar (non-destructive)

A validation run may reference `{ exchange_schema_version, exchange_run_id, exchange_record_digest, imported_owner_ids[] }` without altering the existing validation/run or final-gate structure. The exchange v1 target identity is a corroborating exact SHA/tree/artifact match, **not** an alternative source of product truth. `current/stale/unknown` is computed against the owning build-state rules; a change invalidating any dependent result must reopen that proof and retain older attempt IDs. See `EVIDENCE-CONTRACT.md` and `engineering-evidence-v1.schema.json`.
