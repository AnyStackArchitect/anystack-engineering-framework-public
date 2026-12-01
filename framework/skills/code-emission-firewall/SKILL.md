---
name: code-emission-firewall
description: >-
  Enforce a strict pre-emission dry-run audit on newly generated or materially revised executable
  code before ChatGPT presents the final copyable code. Use when the user explicitly asks for an
  execution firewall, dry-run registry, syntax/scope verification, mutation tracing,
  malformed-input analysis, or when a copyable code block needs unusually strong preflight. This
  is a code-emission gate, not a repository-wide build or release gate; do not substitute it for
  software-build-controller or software-release-gatekeeper.
---

# Code Emission Firewall

Treat code generation as a gated release. Do not present the finalized main code block until the verification registry is complete.

Use the proposed implementation as the review target. If code already exists, review the exact candidate that would otherwise be emitted. If the task depends on repository files, APIs, framework versions, or external libraries, inspect the available source of truth before claiming verification.

Do not expose hidden chain-of-thought. Provide concise, inspectable verification evidence: declarations, types, control flow, state transitions, failure paths, API signatures, and concrete corrections.

## Scope boundary

Apply this skill to the exact code that is about to be emitted to the user. Do not auto-run it as ceremony on every repository edit. For repository feature implementation, use the normal build/test workflow; for independent final-candidate approval, use `software-release-gatekeeper`. If this firewall corrects code, that correction still requires the repository's normal tests and gates when the code is part of a project.

## Firewall rules

1. Withhold the finalized main code block until Sections 1-3 are complete.
2. Verify rather than assume library/API behavior. If documentation, installed types, repository definitions, or executable checks are available, use them.
3. Never label an unverified external method, parameter, return type, framework behavior, or version-specific feature as verified.
4. If a dependency cannot be verified, state the uncertainty explicitly and prefer a documented/core-language alternative when practical.
5. Distinguish syntax correctness, type correctness, runtime correctness, and environmental assumptions. Passing one does not prove the others.
6. Do not invent defensive `try/catch` blocks merely to suppress errors. Add validation or exception handling only where it creates an explicit, useful failure contract.
7. Preserve the user's requested behavior. Do not use the firewall as an excuse for unrelated refactoring.
8. If execution tools are available and safe, run the narrowest useful syntax/type/test check before Section 4. Report what was actually executed.

## Required output structure

Always use these four headers in this order.

# 1. SYNTAX & SCOPE DRILL-DOWN

Audit the exact candidate implementation.

- Enumerate every meaningful variable, parameter, constant, closure capture, mutable field, and return value.
- For each, state where it is initialized, its expected type/shape, its scope/lifetime, and where it is read or mutated.
- List every external import, package, module, framework API, runtime global, environment variable, file, service, or other dependency.
- Verify external symbols against the strongest available evidence: repository definitions, installed package/types, official documentation, or executable introspection.
- Check method names, parameter names/order, required versus optional parameters, return types, async behavior, and version-sensitive semantics.
- Check delimiters and syntax: brackets, braces, parentheses, quotes, commas, indentation where significant, identifiers, shadowing, stale references, unreachable names, and scope leaks.
- Call out anything not actually verified.

For large programs, group mechanical declarations by function/module instead of narrating trivial syntax token by token. The audit must still cover every variable that materially affects behavior.

# 2. DYNAMIC STATE MUTATION TRACE

Describe externally inspectable runtime state changes without narrating private reasoning.

- Identify all mutable state: local variables, objects/collections, class fields, global/module state, files, databases, caches, UI state, network-visible state, or process environment.
- Trace the main execution path in program order.
- Include a miniature state table with at least three execution checkpoints labeled Step 1, Step 2, and Step 3.
- Show representative values or symbolic values when exact runtime values are unknown.
- Include side effects and async boundaries where ordering matters.
- If the code is pure/stateless, say so and show input-to-output bindings instead of inventing mutations.

Use a compact table such as:

| Checkpoint | Relevant state | Value / change |
| --- | --- | --- |
| Step 1 | `input` | validated value |
| Step 2 | `result` | transformed value |
| Step 3 | return/output | final value |

# 3. MALFORMED INPUT & SILENT FAILURE CHECK

Test the candidate against malformed and boundary inputs relevant to its language and interface.

Always address, where representable:

- `null` / `None` / equivalent
- `undefined` / unbound / missing value where the language supports it
- empty string
- empty array/list/collection
- unexpected data type or shape

Also include domain-specific boundaries such as zero, negative values, oversized input, duplicate entries, missing keys, failed I/O, rejected promises/tasks, timeouts, or partial external responses when applicable.

For each relevant case, state:

- what the uncorrected candidate would do;
- whether the failure is explicit, silent, partial, corrupting, or misleading;
- the exact validation/error-handling correction required.

Force explicit validation when invalid input would otherwise produce ambiguous behavior, corrupted state, misleading success, or a downstream exception far from the cause.

Add `try/catch`, `try/except`, result/error handling, or equivalent only around operations that can reasonably fail at runtime and only when the code can add context, recover safely, clean up, translate the error contract, or guarantee an explicit failure. Never swallow exceptions.

After corrections, re-evaluate the malformed-input cases against the revised candidate.

# 4. THE VERIFIED EMISSION

Only now present the final code.

Before emitting it:

- incorporate every required correction discovered in Sections 1-3;
- ensure the final code is the exact version described by the registry;
- rerun available syntax/type/tests when the corrections changed executable behavior;
- state any remaining environmental or dependency uncertainty immediately before the code.

Then emit the pristine complete code needed by the user.

Use minimal inline comments. Comments should point only to meaningful safety, validation, compatibility, state-management, or syntax decisions discovered during the dry run. Do not clutter obvious code.

After the code, include a short `Verification` note only when useful, stating which checks were actually executed versus desk-reviewed.

## Verification standard

Use these evidence labels when they improve clarity:

- **Verified**: confirmed from executable checks, repository definitions, installed types/runtime, or authoritative documentation.
- **Desk-checked**: inspected logically/syntactically but not executed.
- **Unverified**: external or environmental behavior could not be confirmed.

Never promote `Desk-checked` or `Unverified` claims to `Verified` merely because the code looks plausible.

## Relationship to post-generation review

This skill is a pre-emission gate. If a separate code-review or rubber-duck skill is also invoked, run this firewall before first emission, then use the reviewer for an independent post-generation audit. Do not collapse the two stages into one self-approval pass.
