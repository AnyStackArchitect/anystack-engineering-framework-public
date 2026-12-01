# UI experience review checklist

## Primary journeys

- Landing/dashboard loads with correct context.
- Navigation reaches every intended area.
- Primary actions complete and visibly update state.
- Deep links/back/refresh behave predictably.

## State coverage

For each important component verify:

- loading
- normal populated
- empty
- partial/unknown
- warning
- critical/error
- no permission
- dependency unavailable
- save/action success
- save/action failure

## Tables and data

- Correct units and formatting.
- Unknown not rendered as zero.
- Sorting/filtering do not misrepresent totals.
- Row actions apply to the selected object.
- Long names/values do not break layout.
- Current/stale timestamps are distinguishable.

## Forms

- Labels are explicit.
- Defaults/inheritance are visible.
- Numeric bounds are enforced.
- Blank vs zero semantics are correct.
- Secrets remain masked after save.
- Validation errors identify the actual field/problem.
- Test buttons test the current form values, not stale saved values, when that is the intended contract.

## Copy quality

- No duplicate explanation.
- No placeholder/demo wording in production surfaces.
- No internal project language.
- No AI-style filler.
- Status wording is factual and short.
- Destructive/irreversible actions are unmistakable.

## Visual system

- Typography hierarchy is consistent.
- Spacing is consistent.
- Primary actions are visually dominant.
- Status colors are not the only carrier of meaning.
- Icons are recognizable and not misleading.
- Background/contrast supports extended operational use.

## Accessibility basics

- Keyboard-only path works for core tasks.
- Focus is visible.
- Buttons/links have meaningful accessible names.
- Inputs have labels.
- Dialog focus stays contained and returns sensibly.
- Zoom/resizing does not lose required content.

## Failure discipline

- API failures are visible.
- Retry/recovery does not require a page reload unless necessary.
- Failed actions do not show success state.
- Partial data is labeled.
- Authentication/authorization failures do not leak privileged content.

## Review completion

A UI is not CLEAN if a reviewer found an issue and then fixed it during the same pass. After fixes, rerun the affected UI review on the new candidate and confirm no additional fix is required.
