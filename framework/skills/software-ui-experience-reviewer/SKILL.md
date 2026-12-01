---
name: software-ui-experience-reviewer
description: "Independently review web and desktop application user interfaces for functional UX quality, operator clarity, visual consistency, wording, forms, navigation, responsive behavior, error/loading/empty states, accessibility basics, and UI regressions. Use when asked to inspect a site or app before release, review screenshots or a live build, determine whether UI changes look professional, find broken or misleading controls, remove AI/project-sounding copy, verify that API changes are represented correctly in the UI, or perform a final operator-facing pass. Review-only by default; produce evidence-backed findings and a UI CLEAN / UI ISSUES FOUND result without silently fixing code or approving the overall software release."
---

# Software UI Experience Reviewer

Review the product as an operator actually experiences it. Treat visual polish, interaction truth, and wording as production quality—not decoration.

## Independence rules

- Review-only by default.
- Do not modify product code unless the user explicitly asks for fixes after the review.
- Do not declare the overall build/release complete. This skill supplies UI evidence to the release gatekeeper.
- Prefer rendered/live behavior over source inspection when the UI can be exercised.
- Do not excuse broken behavior because the backend is correct.

Read `references/review-checklist.md` for full review dimensions.

## Workflow

1. Establish the intended user, product purpose, accepted visual baseline, and changed scope.
2. Inspect the running UI, screenshots, or rendered artifacts. Use source only to explain or confirm behavior.
3. Exercise primary user journeys.
4. Exercise non-happy states:
   - loading
   - empty
   - partial/unknown
   - validation error
   - dependency/API failure
   - disabled/no-permission
   - stale/retry/recovery
5. Review copy, hierarchy, density, consistency, responsiveness, and accessibility basics.
6. Check that visible values and actions match current product truth.
7. Compare against prior approved UI when regression is part of the ask.
8. Produce severity-ranked findings with reproducible evidence.
9. Return **UI CLEAN** only when no fix-worthy issue remains in the reviewed scope.

## What to look for

### Functional UI truth

Flag:

- buttons that do nothing
- actions that appear successful but fail underneath
- stale UI after mutations
- hidden errors
- incorrect disabled/enabled states
- permission controls enforced only visually
- values shown as zero/healthy when underlying state is unknown
- stale or partial inventory displayed as complete
- forms that accept invalid combinations
- racey double-submit behavior
- broken back/refresh/deep-link behavior

### Wording

Prefer short operator language over project narration.

Flag copy that:

- explains the product to itself
- sounds generated or marketing-heavy
- repeats nearby labels
- says what the UI is obviously showing
- uses vague phrases such as "seamlessly", "robust", "leveraging", "empower", or "intelligent insights" without meaning
- exposes implementation terminology that an operator does not need
- buries the important state in a paragraph

Do not remove necessary uncertainty. "Unknown", "Not collected", "Unavailable", and explicit error states are often better than polished but misleading wording.

### Visual hierarchy and density

Review:

- primary vs secondary actions
- headings and grouping
- card/table density
- whitespace
- overly large hero areas for operational tools
- excessive badges or decorative chrome
- alignment
- consistent spacing
- readable data tables
- dark/light contrast where applicable

Operational software should optimize scanability and confidence over visual novelty.

### Forms and settings

Verify:

- current value is clear
- inherited/default value is clear when relevant
- secret fields do not reveal stored credentials
- validation is immediate and specific
- destructive actions require deliberate confirmation
- Save/Test/Cancel semantics are unambiguous
- dirty state is handled
- failures preserve entered values where safe
- successful saves visibly refresh effective state

### Responsive and browser behavior

Check the supported viewport/browser range when specified.

Flag:

- clipped controls
- horizontal overflow that hides actions
- unreadable tables
- modal content outside viewport
- touch targets too small for mobile/tablet use when those platforms are supported
- layout changes that alter meaning

### Accessibility basics

Review practical accessibility without claiming formal certification:

- keyboard reachability
- visible focus
- semantic labels
- form error association
- sufficient contrast
- no color-only status meaning
- usable text zoom
- meaningful link/button text
- dialog focus/escape behavior where applicable

Use a dedicated accessibility auditor when formal publication/accessibility evidence is required.

## Regression review

When an approved baseline exists:

- identify intentional changes first
- compare changed and unchanged surfaces
- flag unrequested copy/layout/style drift
- verify that fixes did not regress adjacent controls
- preserve the accepted color palette and visual system unless the change request explicitly alters them

Do not reject a UI solely because it differs from an old screenshot when the difference is intentional and improves the stated product requirement.

## Findings format

For each issue provide:

- Severity: Blocker / High / Medium / Low
- Surface: page/dialog/control
- Reproduction or observation
- Actual behavior
- Expected behavior
- Why it matters
- Evidence
- Recommended correction

## Verdict

Use one of:

- **UI CLEAN** - no fix-worthy issues found in reviewed scope.
- **UI ISSUES FOUND** - one or more issues require correction.
- **UI REVIEW BLOCKED** - required rendered/live evidence is unavailable and source inspection cannot prove the behavior.

If any correction is applied after the review, the prior UI CLEAN status is stale for the affected scope and must be rerun.

## Handoff

End with the smallest useful handoff to the builder:

- exact surfaces to change
- behaviors/copy to preserve
- regression checks required after fixes
- accepted baseline elements that must not drift
