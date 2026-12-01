---
name: calculation-engine-verifier
description: Independently verify calculation-heavy software such as sizing tools, cost estimators, capacity planners, retention calculators, forecasting engines, scoring systems, and architecture calculators. Use when the user asks whether calculations are correct, wants exact known-answer testing, wants math frozen before UI work, needs formulas checked across API/CLI/UI/reports, or asks to verify retention, growth, immutability, replication, WAN, headroom, pricing, capacity, unit conversion, rounding, or similar numeric logic before production release.
---

# Calculation Engine Verifier

Treat every calculated output as a claim. Verify the math independently of the implementation that produced it.

## Independence

Default to review-only.

Do not rewrite formulas while simultaneously certifying them. If fixes are requested, apply them in a remediation phase and then start a fresh independent verification pass.

## Inventory the calculation surface

Before testing, identify:

- user inputs
- defaults
- configuration inputs
- formulas
- branch/mode differences
- units
- rounding points
- hidden constants
- vendor-defined rules
- project-defined assumptions
- outputs
- downstream reports/exports

Separate documented formula from modeled assumption. Never present an assumption as vendor truth.

## Build a truth table before trusting code

For every material formula, create known-answer cases calculated independently.

Include:

- ordinary expected case
- zero
- minimum valid value
- maximum/practical high value
- threshold boundary
- just below/above threshold
- null/unknown where supported
- malformed input rejection
- alternate modes
- unit conversions
- rounding-sensitive values

Use exact arithmetic or a small independent script where floating-point or chained formulas make mental checking unsafe.

## Numeric invariants

Check properties that must remain true even when individual expected values vary.

Examples:

- adding retained data must not reduce required capacity
- increasing headroom must not reduce total requirement
- reducing backup window must not reduce required throughput when all else is equal
- N+1 capacity must not exceed N+0 capacity
- unknown required telemetry must not become zero
- costs must scale with configured rates and billable quantity
- changing display units must not change underlying quantity
- warning threshold must not exceed critical threshold when the product defines that relationship

Document only invariants that truly apply to the domain.

## High-risk calculation areas

Give extra scrutiny to patterns repeatedly responsible for defects:

- retention/N+1 interactions
- backup-chain differences
- growth compounding
- immutability windows
- change rate/churn
- backup window to throughput conversion
- proxy/worker compute derived from throughput
- replication/CDP retention versus RPO
- WAN accelerator or transport modes
- object-storage copy/move/direct modes
- capacity-tier semantics
- reserved/headroom calculations
- role/resource sizing
- pricing/cost headlines
- per-unit versus total cost
- decimal versus binary storage units
- percentage inputs represented as whole numbers versus fractions

## Cross-surface parity

A correct core function is not enough if another surface implements its own stale math.

Compare the same scenario through every shipped surface:

- API
- CLI
- web UI
- report
- export
- generated recommendation

All should derive from one authoritative calculation path or produce provably equivalent outputs.

## Cost and pricing rules

- Use configured or sourced rates only.
- Never invent vendor pricing, overhead, taxes, discounts, or licensing assumptions.
- Label estimates as estimates.
- Distinguish rate, billable quantity, and total.
- Preserve currency and time basis.
- Test rate zero and missing rate separately.

## Freeze rule

After the numeric engine passes independently:

- treat calculation logic as frozen for presentation-only work
- require explicit calculation review before any later change to formulas, units, defaults, assumptions, numeric branching, or shared state that can affect outputs
- protect frozen behavior with permanent known-answer tests

A UI facelift must not casually reopen verified math.

## Failure semantics

Reject or preserve Unknown for invalid/unavailable numeric inputs according to the product contract. Never coerce missing data into a reassuring zero unless zero is actually observed data.

## Verdict

### PASS
Known-answer tests, invariants, boundaries, and cross-surface parity support the calculation claims.

### FAIL
At least one material formula, unit, assumption, branch, rounding rule, or presentation surface is wrong or inconsistent.

### BLOCKED
Required authoritative formula, assumption, configuration, or executable path is unavailable.

Do not certify "perfect" mathematics beyond the tested scope. State exactly what was verified.

Read `references/numeric-test-patterns.md` when constructing cases.
