#!/usr/bin/env python3
"""P2.1 installed-skill inventory and reproducible content baseline.

This is an observation of the *local installed directories*, not an authenticated
registry of user account entitlements or proof that arbitrary tool tests passed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "skill-deck-registry-v1"
EXCLUDED = {"__pycache__", ".pytest_cache", ".DS_Store"}


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def local_skill(skill: Path) -> dict:
    if skill.is_symlink() or not skill.is_dir() or not (skill / "SKILL.md").is_file():
        raise ValueError("not a regular installed skill directory")
    sha = hashlib.sha256()
    count = 0
    size = 0
    symlinks = []
    for f in sorted(skill.rglob("*"), key=lambda p: p.relative_to(skill).as_posix()):
        rel = f.relative_to(skill)
        if any(p in EXCLUDED for p in rel.parts) or f.suffix in {".pyc", ".pyo"}:
            continue
        if f.is_symlink():
            symlinks.append(rel.as_posix())
            continue
        if not f.is_file():
            continue
        fdigest = digest_file(f)
        sha.update(rel.as_posix().encode("utf-8") + b"\0" + bytes.fromhex(fdigest))
        count += 1
        size += f.stat().st_size
    release = None
    dependencies = None
    p = skill / "references" / "skill-release.json"
    if p.is_file() and not p.is_symlink():
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("skill") != skill.name:
            raise ValueError("bad release manifest skill identity")
        release = data.get("release_label")
        dependencies = data.get("required_skills")
        if not isinstance(release, str) or not isinstance(dependencies, list) or any(not isinstance(q, str) or not q for q in dependencies):
            raise ValueError("release metadata must include a label and list of skill dependencies")
    return {
        "name": skill.name,
        "content_sha256": sha.hexdigest(),
        "skill_md_sha256": digest_file(skill / "SKILL.md"),
        "file_count": count,
        "bytes": size,
        "release_label": release,
        "required_skills": dependencies,
        "symlinks_unreviewed": symlinks,
        "last_verified_test": None,
    }


def inventory(skills_root: Path) -> dict:
    if not skills_root.is_dir():
        raise ValueError("installed skills directory unavailable")
    items = []
    for p in sorted(skills_root.iterdir()):
        if p.is_dir() and (p / "SKILL.md").is_file():
            items.append(local_skill(p))
    installed = {x["name"] for x in items}
    for item in items:
        deps = item["required_skills"]
        item["missing_declared_skills"] = sorted(set(deps) - installed) if deps is not None else None
    return {"schema_version": SCHEMA, "skill_count": len(items), "skills": items}


def compare(snapshot: dict, current: dict) -> list[str]:
    if snapshot.get("schema_version") != SCHEMA or not isinstance(snapshot.get("skills"), list):
        raise ValueError("unsupported or malformed registry snapshot")
    old = {r.get("name"): r for r in snapshot["skills"] if isinstance(r, dict)}
    new = {r["name"]: r for r in current["skills"]}
    errors = []
    for name in sorted(set(old) - set(new)):
        errors.append(f"missing: {name}")
    for name in sorted(set(new) - set(old)):
        errors.append(f"added: {name}")
    for name in sorted(set(old) & set(new)):
        for key in ("content_sha256", "skill_md_sha256", "release_label", "required_skills", "symlinks_unreviewed"):
            if old[name].get(key) != new[name][key]:
                errors.append(f"changed: {name} ({key})")
    return errors


def main() -> int:
    p = argparse.ArgumentParser(description="Snapshot or verify local installed skill content; no tests are executed")
    p.add_argument("mode", choices=["snapshot", "verify"])
    p.add_argument("--skills-root", type=Path, required=True)
    p.add_argument("--out", type=Path, help="Output JSON registry for snapshot mode")
    p.add_argument("--registry", type=Path, help="Existing registry for verify mode")
    args = p.parse_args()
    try:
        current = inventory(args.skills_root)
        if args.mode == "snapshot":
            if args.out is None:
                p.error("--out is required for snapshot")
            current["recorded_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            current["scope"] = "local installed skill directories only; tests not executed"
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            missing = [(x["name"], x["missing_declared_skills"]) for x in current["skills"] if x["missing_declared_skills"]]
            print(f"SNAPSHOT: {current['skill_count']} local skills; missing declared dependencies: {len(missing)}")
            return 0 if not missing else 2
        if args.registry is None:
            p.error("--registry is required for verify")
        old = json.loads(args.registry.read_text(encoding="utf-8"))
        errors = compare(old, current)
        if errors:
            print("CHANGED: " + "; ".join(errors[:20]) + ("; ..." if len(errors) > 20 else ""))
            return 1
        print(f"PASS: {current['skill_count']} installed skills match saved content hashes")
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print("BLOCKED: " + str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
