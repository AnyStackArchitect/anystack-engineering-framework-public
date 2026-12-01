# Build-state reference

## BASELINE
Current main/default branch is known and target scope is locked.

## BUILDING
Implementation is changing. No prior release proof should be treated as current.

## CANDIDATE
Implementation is feature-complete enough to review. Candidate identity is recorded.

## REVIEW
Independent hardening, calculation verification, deployment verification, or release-gate work is active.

## NEEDS_FIX
At least one material issue exists. Prior clean claims are invalid.

## CLEAN
The exact post-fix candidate passed the full required regression, bug, smoke, syntax/static, platform, security/manual, and feature-specific gate with zero fixes required afterward.

## PUBLISHABLE
CLEAN plus release metadata/artifact prerequisites are ready.

## RELEASED
The exact proven candidate was merged/tagged/packaged/deployed and release outputs were verified against the intended version.

## Gate reset rule
Any material code, dependency, configuration, generated artifact, test expectation, installer, deployment manifest, or release packaging change after CLEAN resets the affected proof. Re-run the necessary gate before release.
