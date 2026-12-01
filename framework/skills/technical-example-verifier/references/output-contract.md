# Output contract

For a publication-grade review create all four files.

## example-inventory.csv

Columns:

```text
example_id,source_location,language_or_type,summary,risk_class,target_product,target_version,material,inventory_notes
```

Every material copyable/executable example must appear exactly once.

## example-verification.csv

Columns:

```text
example_id,status,evidence_modes,syntax,version,prerequisites,privilege,scope,side_effects,success_check,failure_check,rollback,safety,prose_alignment,evidence,required_fix,regression_scope
```

Use concise evidence references. Do not invent lab execution or source authority.

## example-verification.json

Required shape:

```json
{
  "schema_version": "1.0",
  "baseline": "<stable reviewed source identity>",
  "reviewed_at": "<ISO date/time or date>",
  "total_examples": 0,
  "material_examples": 0,
  "covered_examples": 0,
  "overall_status": "PASS",
  "blocking_example_ids": [],
  "notes": []
}
```

`overall_status` must be `PASS` or `FAIL`.

PASS requires:
- every material example inventoried;
- every material example terminally verified;
- no `FAIL_INCORRECT`, `FAIL_UNSAFE`, `FAIL_AMBIGUOUS`, or `BLOCKED_EVIDENCE` material example;
- baseline matches the artifact being released.

## example-verification-report.md

Include:

1. Baseline and scope.
2. Inventory coverage.
3. Overall PASS/FAIL.
4. Blocking findings first.
5. Table of examples and statuses.
6. Evidence modes and important limits.
7. Required fixes and regression scope.
8. Explicit statement of which examples, if any, were actually lab executed.

Never imply that PASS means every command was executed. State the verification method per example.
