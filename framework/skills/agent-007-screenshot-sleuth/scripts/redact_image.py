#!/usr/bin/env python3
"""Apply permanent rectangle redactions to an image and write a manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_rects(args: argparse.Namespace) -> list[dict[str, Any]]:
    if args.rects_file:
        data = Path(args.rects_file).read_text(encoding="utf-8")
    elif args.rects:
        data = args.rects
    else:
        raise SystemExit("Provide --rects or --rects-file")
    rects = json.loads(data)
    if not isinstance(rects, list):
        raise SystemExit("redactions must be a JSON list")
    for i, rect in enumerate(rects, start=1):
        for key in ("x", "y", "w", "h"):
            if key not in rect:
                raise SystemExit(f"redaction {i} missing {key}")
            if not isinstance(rect[key], (int, float)):
                raise SystemExit(f"redaction {i} {key} must be numeric")
    return rects


def clamp_box(rect: dict[str, Any], width: int, height: int) -> tuple[int, int, int, int]:
    x1 = max(0, int(round(rect["x"])))
    y1 = max(0, int(round(rect["y"])))
    x2 = min(width, int(round(rect["x"] + rect["w"])))
    y2 = min(height, int(round(rect["y"] + rect["h"])))
    if x2 <= x1 or y2 <= y1:
        raise ValueError(f"invalid rectangle after clamping: {rect}")
    return x1, y1, x2, y2


def parse_color(value: str) -> tuple[int, int, int, int]:
    value = value.strip()
    named = {
        "black": (0, 0, 0, 255),
        "white": (255, 255, 255, 255),
        "gray": (128, 128, 128, 255),
        "red": (255, 0, 0, 255),
    }
    if value.lower() in named:
        return named[value.lower()]
    if value.startswith("#") and len(value) in (7, 9):
        r = int(value[1:3], 16)
        g = int(value[3:5], 16)
        b = int(value[5:7], 16)
        a = int(value[7:9], 16) if len(value) == 9 else 255
        return (r, g, b, a)
    raise SystemExit("color must be black, white, gray, red, #rrggbb, or #rrggbbaa")


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply permanent rectangular redactions to an image.")
    parser.add_argument("input_image", help="source image path")
    parser.add_argument("output_image", help="redacted output image path")
    parser.add_argument("--rects", help="JSON list of redaction rectangles")
    parser.add_argument("--rects-file", help="path to JSON redaction list")
    parser.add_argument("--color", default="black", help="mask color: black, white, gray, red, #rrggbb")
    parser.add_argument("--no-manifest", action="store_true", help="do not write manifest JSON")
    args = parser.parse_args()

    input_path = Path(args.input_image)
    output_path = Path(args.output_image)
    rects = load_rects(args)
    color = parse_color(args.color)

    with Image.open(input_path) as im:
        original_mode = im.mode
        image = im.convert("RGBA")
        draw = ImageDraw.Draw(image)
        clamped = []
        width, height = image.size
        for index, rect in enumerate(rects, start=1):
            box = clamp_box(rect, width, height)
            draw.rectangle(box, fill=color)
            clamped.append(
                {
                    "index": index,
                    "box": {"x1": box[0], "y1": box[1], "x2": box[2], "y2": box[3]},
                    "reason": rect.get("reason", "redaction"),
                }
            )
        if output_path.suffix.lower() in (".jpg", ".jpeg"):
            image = image.convert("RGB")
        elif original_mode != "RGBA" and output_path.suffix.lower() not in (".png", ".webp"):
            image = image.convert(original_mode)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)

    if not args.no_manifest:
        manifest = {
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "input_file": str(input_path),
            "output_file": str(output_path),
            "input_sha256": sha256_file(input_path),
            "output_sha256": sha256_file(output_path),
            "redaction_count": len(clamped),
            "redactions": clamped,
        }
        manifest_path = output_path.with_suffix(output_path.suffix + ".manifest.json")
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"wrote {output_path}")
        print(f"wrote {manifest_path}")
    else:
        print(f"wrote {output_path}")


if __name__ == "__main__":
    main()
