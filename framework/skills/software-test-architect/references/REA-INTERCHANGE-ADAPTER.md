# REA evidence adapter (no Run Through REA skill modification)

Use the recipient-configured REA endpoint only within the permitted project environment. Follow the [role/routing note](AGENT-ROLES-AND-ROUTING.md); require verified authorized access, otherwise report **REA NOT RUN**. This mapping works with real REA reports.

When **real REA tool output** exists, map the exact binary SHA-256 to `target.artifact_sha256` and a `source_artifacts` item; tool name and provider versions to `tool`; sanitized tool invocation or query pointer to `invocation.command_query_ref`; original REA Evidence ID to a source locator `evidence-id` and namespaced `imported_ids` using the **actual session/target** context; offset/symbol to `source_locations`; direct/static-derived claims to `claims`; unsupported decompiler paths/runtime behavior and incomplete package coverage to `coverage_gaps`. Keep the authoritative original REA report, Evidence IDs and static/dynamic classification.

If no actual MCP tool returned target-related Evidence, do not create a completed REA exchange record or fabricate provider/version. A synthetic sample (`synthetic-rea-adapter.evidence.json`) is always `not-run`. Schema validation cannot transform a nonexistent REA run into an observed result.

No remote artifact staging, REA session creation, Rocky process or Codex task was performed for this packaging work.
