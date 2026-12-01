#!/usr/bin/env python3
import argparse, csv, html, re
from pathlib import Path

FENCE = re.compile(r"```([^\n`]*)\n(.*?)```", re.S)
PRE = re.compile(r"<pre(?:\s[^>]*)?>(.*?)</pre>", re.I | re.S)
CODE = re.compile(r"<code(?:\s[^>]*)?>(.*?)</code>", re.I | re.S)
TAG = re.compile(r"<[^>]+>")

def clean_html(s):
    return html.unescape(TAG.sub("", s)).strip()

def extract(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    out = []
    if path.suffix.lower() in {".md", ".markdown", ".txt"}:
        for i, m in enumerate(FENCE.finditer(text), 1):
            lang = m.group(1).strip() or "unknown"
            body = m.group(2).strip()
            out.append((lang, body, f"fenced-block-{i}"))
    if path.suffix.lower() in {".html", ".htm"}:
        seen = set()
        for kind, rx in (("pre", PRE), ("code", CODE)):
            for i, m in enumerate(rx.finditer(text), 1):
                body = clean_html(m.group(1))
                if not body or body in seen:
                    continue
                seen.add(body)
                out.append((kind, body, f"{kind}-block-{i}"))
    return out

def main():
    ap = argparse.ArgumentParser(description="Inventory fenced/code examples from Markdown, HTML, or text files.")
    ap.add_argument("inputs", nargs="+", help="Input files")
    ap.add_argument("--out", required=True, help="CSV output")
    args = ap.parse_args()
    rows = []
    n = 1
    for raw in args.inputs:
        p = Path(raw)
        for lang, body, loc in extract(p):
            summary = body.splitlines()[0][:160] if body else ""
            rows.append({
                "example_id": f"EX-{n:03d}",
                "source_location": f"{p.name}:{loc}",
                "language_or_type": lang,
                "summary": summary,
                "risk_class": "UNCLASSIFIED",
                "target_product": "",
                "target_version": "",
                "material": "REVIEW",
                "inventory_notes": "Automated candidate; reconcile manually against rendered/public artifact.",
            })
            n += 1
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [
            "example_id","source_location","language_or_type","summary","risk_class","target_product","target_version","material","inventory_notes"
        ])
        w.writeheader(); w.writerows(rows)
    print(f"Inventoried {len(rows)} candidate examples -> {args.out}")

if __name__ == "__main__":
    main()
