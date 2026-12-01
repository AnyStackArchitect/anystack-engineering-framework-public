#!/usr/bin/env python3
"""Sanitize common sensitive patterns in logs and CLI output."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

PATTERNS_PUBLIC = [
    (re.compile(r"(?i)(bearer\s+)[a-z0-9._~+/=-]{20,}"), r"\1[redacted-token]"),
    (re.compile(r"(?i)(api[_-]?key\s*[:=]\s*)\S+"), r"\1[redacted-api-key]"),
    (re.compile(r"(?i)(password\s*[:=]\s*)\S+"), r"\1[redacted-password]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "[redacted-private-key]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "user@example.com"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "192.0.2.10"),
    (re.compile(r"\b[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}\b"), "00:00:5e:00:53:01"),
    (re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"), "[uuid]"),
    (re.compile(r"(?i)\b(tenant|subscription|account|organization|org|case|ticket)[-_ ]?id\s*[:=]\s*[A-Za-z0-9_.:-]+"), r"\1 id=[redacted-id]"),
    (re.compile(r"https?://[^\s)\]>'\"]+"), "https://example.com/[redacted-url]"),
]

PATTERNS_INTERNAL = [
    PATTERNS_PUBLIC[0],
    PATTERNS_PUBLIC[1],
    PATTERNS_PUBLIC[2],
    PATTERNS_PUBLIC[3],
]


def sanitize(text: str, profile: str) -> str:
    patterns = PATTERNS_PUBLIC if profile == "public" else PATTERNS_INTERNAL
    for pattern, repl in patterns:
        text = pattern.sub(repl, text)
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description="Sanitize common sensitive patterns in text.")
    parser.add_argument("input_file", help="source text file")
    parser.add_argument("output_file", help="sanitized output text file")
    parser.add_argument("--profile", choices=["public", "internal"], default="public")
    args = parser.parse_args()

    input_path = Path(args.input_file)
    output_path = Path(args.output_file)
    text = input_path.read_text(encoding="utf-8", errors="replace")
    sanitized = sanitize(text, args.profile)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(sanitized, encoding="utf-8")
    print(f"wrote {output_path}")


if __name__ == "__main__":
    main()
