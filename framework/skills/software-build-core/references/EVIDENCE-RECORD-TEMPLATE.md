# Evidence v1 authoring template (fill real values; NOT a valid executed record)

Create one small JSON envelope validated against `engineering-evidence-v1.schema.json`. Fill these groups with actual data; do not treat placeholders as proof:

| Group | Required real input |
| --- | --- |
| `schema_version`, `run_id`, `case_id`, `status` | v1.0.0, new attempt, original case lineage, actual attempted execution state |
| `target` | kind and exact known SHA/tree/artifact/environment fingerprint; use null only if truly unknown |
| `collection` | observed collection time, timezone and/or UTC basis, calculated skew (add-to-source sign), uncertainty |
| `tool` and `invocation` | observed tool version/availability, sanitized query/argv reference and authorization when active |
| `source_artifacts` | original SHA-256, size, provenance, logger/capture point, unmodified source |
| `derived_artifacts` | hash, separate safe location, original source IDs |
| `observations` | immutable ID, bounded paraphrase, raw/normalized timestamp and original line/packet/symbol/Evidence ID pointer |
| `claims` | independently supported classification/confidence, supporting and contradictory IDs, next test |
| `coverage_gaps` | collector loss, encryption, missing time range/permission/target, consequences and next tests |
| `redaction` | observed redaction status and whether outbound sensitive content is removed |
| `staleness` | `current | stale | unknown`, exact identity it was checked against, reasons, checked-at |
| `imported_ids` | namespaced original REA/build/lab/incident IDs left intact |

Inspect the full runnable shape in `synthetic-joint-log-pcap.evidence.json`, which is marked `not-run` and is entirely synthetic. Before claiming `completed`, validate source hashes and links and attach actual tool execution references; schema validity alone is not behavioral proof.
