# Agent 007 Screenshot Sleuth Output Templates

## Full Artifact Review

### Executive Finding

Status: Safe to publish | Safe after redaction | Internal/customer-only | Do not publish

Reason: One sentence explaining the decision.

### Redaction Table

| Artifact | Area | Sensitive item | Risk | Action | Replacement or note |
|---|---|---|---|---|---|
| screenshot 1 | browser URL | tenant URL | high | crop | remove entire browser chrome |

### Evidence Table

| Artifact | Claim supported | Evidence type | Confidence | Limitations | Recommended placement |
|---|---|---|---|---|---|
| screenshot 1 | backup job failed during repository connection | direct | high | does not prove why connection failed | RCA timeline |

### Captions

1. Concise publication caption.
2. Slightly more explanatory caption.
3. Internal-only caption if useful.

### Next Action

One direct recommendation: publish, crop, redact, retake, rewrite, or discard.

## RCA Evidence Note

- Artifact:
- Timestamp shown:
- System or component:
- Claim supported:
- Confidence:
- Related timeline entry:
- Supports root cause? yes/no/partial
- What else is needed:
- Sanitization required:

## Blog or Book Figure Note

- Figure title:
- Safe caption:
- Lesson supported:
- Reader takeaway:
- Redactions applied:
- Alt text:
- Safe filename:

## Redaction Manifest Summary

- Source artifact:
- Output artifact:
- Redaction count:
- Highest risk removed:
- Remaining risks:
- Publish status:

## Quick Response

Use this for small requests:

`Status: safe after redaction. Mask the tenant URL in the top bar, crop the Windows taskbar, and replace the hostnames with lab names. The screenshot supports the failure symptom but does not prove root cause.`
