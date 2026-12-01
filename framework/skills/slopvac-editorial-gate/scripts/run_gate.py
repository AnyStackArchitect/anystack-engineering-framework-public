#!/usr/bin/env python3
"""Non-mutating SlopVac launcher with explicit dependency and coverage verdicts.

Requires only Python's standard library. Uses the real installed ``slopvac`` or
``uvx slopvac``; does not duplicate the third-party rules. It never calls --fix.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import tempfile
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

# Keep CLI imports from writing files into the verified skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from offline_runtime import OfflineRuntimeError, setup_offline


PROSE_EXT = {".md", ".mdx", ".markdown", ".txt", ".rst", ".html", ".toml"}


def secure_write(path: Path, data: str) -> None:
    path.write_text(data, encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def input_record(path: Path) -> dict:
    result = {"path": str(path), "type": "directory" if path.is_dir() else "file"}
    if path.is_file():
        digest = hashlib.sha256()
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        result["sha256"] = digest.hexdigest()
    return result


def unchecked_count(report: object) -> int:
    if not isinstance(report, dict):
        return 0
    total = 0
    for doc in report.get("documents", []):
        if not isinstance(doc, dict):
            continue
        unchecked = doc.get("unchecked")
        if isinstance(unchecked, (list, dict)):
            total += len(unchecked)
        elif isinstance(unchecked, (int, float)):
            total += max(0, int(unchecked))
        elif unchecked:
            total += 1
    return total


def version_of(executable: str | list[str] | None, env: dict | None = None) -> str | None:
    if not executable:
        return None
    try:
        command = [executable] if isinstance(executable, str) else list(executable)
        p = subprocess.run(
            command + ["--version"], text=True, capture_output=True,
            timeout=8, check=False, env=env,
        )
        output = (p.stdout or p.stderr).strip()
        return output.splitlines()[0][:180] if output else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def compatible_vale(version: str | None) -> bool:
    if not version:
        return False
    # Installed Vale commonly prints "vale version 3.15.0" or "3.15.0".
    match = re.search(r"\b(\d+)\.(\d+)(?:\.\d+)?\b", version)
    return bool(match and (int(match.group(1)), int(match.group(2))) >= (3, 15))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run SlopVac and emit an evidence-backed coverage and verdict summary."
    )
    parser.add_argument("paths", nargs="+", help="Prose file(s) or directory; extract DOCX/PDF first")
    parser.add_argument("--profile", choices=("strict", "normal", "relaxed"), default="normal")
    parser.add_argument("--mode", choices=("prose", "code-comments"), default="prose")
    parser.add_argument("--report-dir", required=True, type=Path)
    parser.add_argument("--config", type=Path, help="Optional existing SlopVac project configuration")
    parser.add_argument("--no-uvx", action="store_true", help="Disable ephemeral package resolution")
    parser.add_argument("--no-bundle", action="store_true", help="Developer test: do not use bundled offline runtime")
    parser.add_argument("--cli", help="Explicit trusted SlopVac executable (useful for smoke tests)")
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()

    report_dir = args.report_dir.resolve()
    report_dir.mkdir(parents=True, exist_ok=True)
    raw_path = report_dir / "slopvac-report.json"
    meta_path = report_dir / "gate-summary.json"
    # Never trust a report/summary left by an older run.
    raw_path.unlink(missing_ok=True)
    meta_path.unlink(missing_ok=True)

    paths = [Path(p).resolve() for p in args.paths]
    runtime_env = dict(os.environ)
    vale = shutil.which("vale")
    vale_version = version_of(vale, env=runtime_env)
    summary: dict = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "status": "NOT_EXECUTED",
        "profile": args.profile,
        "mode": args.mode,
        "inputs": [input_record(p) for p in paths if p.exists()],
        "config": input_record(args.config.resolve()) if args.config and args.config.is_file() else None,
        "vale_executable": vale,
        "vale_version": vale_version,
        "vale_compatible": compatible_vale(vale_version),
        "slopvac_command_source": None,
        "slopvac_version": None,
        "return_code": None,
        "checked_documents": 0,
        "unchecked_entries": None,
        "raw_report": None,
        "message": None,
    }

    def finish(status: str, message: str, rc: int) -> int:
        summary["status"] = status
        summary["message"] = message
        secure_write(meta_path, json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps({
            "status": status, "message": message,
            "summary": str(meta_path), "report": summary["raw_report"],
        }))
        return rc

    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        return finish("NOT_EXECUTED", "Missing input: " + ", ".join(missing), 3)
    if args.mode == "prose":
        unsupported = [str(p) for p in paths if p.is_file() and p.suffix.lower() not in PROSE_EXT]
        if unsupported:
            return finish(
                "NOT_EXECUTED", "Extract unsupported file into .md/.txt first: "
                + ", ".join(unsupported), 3,
            )
    if args.config and not args.config.is_file():
        return finish("NOT_EXECUTED", "Configuration file not found: " + str(args.config), 3)
    if args.timeout <= 0:
        return finish("NOT_EXECUTED", "--timeout must be positive", 3)

    temporary_runtime = None
    assets_manifest = Path(__file__).resolve().parents[1] / 'assets' / 'offline-manifest.json'
    if args.cli:
        exe = shutil.which(args.cli)
        if not exe:
            return finish("NOT_EXECUTED", "Explicit SlopVac executable not found: " + args.cli, 3)
        command = [exe]
        summary["slopvac_command_source"] = "explicit"
    elif not args.no_bundle and assets_manifest.is_file():
        # Use the pinned, local upstream source and Vale engine. No PyPI, GitHub,
        # dependency resolver, or unpinned tool installation at lint time.
        temporary_runtime = tempfile.TemporaryDirectory(prefix="slopvac-offline-")
        try:
            command, runtime_env, runtime_details = setup_offline(
                Path(__file__).resolve().parents[1], Path(temporary_runtime.name), runtime_env
            )
        except (OfflineRuntimeError, OSError, ValueError, KeyError) as exc:
            temporary_runtime.cleanup()
            return finish("NOT_EXECUTED", "Offline bundle unavailable: " + str(exc), 3)
        summary.update(runtime_details)
        summary["slopvac_command_source"] = "bundled-offline"
    elif shutil.which("slopvac"):
        command = [shutil.which("slopvac")]
        summary["slopvac_command_source"] = "installed"
    elif not args.no_uvx and shutil.which("uvx"):
        command = [shutil.which("uvx"), "slopvac"]
        summary["slopvac_command_source"] = "uvx-on-demand"
    else:
        return finish(
            "NOT_EXECUTED", "SlopVac not installed and no permitted uvx resolution available", 3,
        )

    vale = shutil.which("vale", path=runtime_env.get("PATH"))
    vale_version = version_of(vale, env=runtime_env)
    summary["vale_executable"] = vale
    summary["vale_version"] = vale_version
    summary["vale_compatible"] = compatible_vale(vale_version)
    if summary["slopvac_command_source"] != "uvx-on-demand":
        summary["slopvac_version"] = version_of(command, env=runtime_env)
    if summary["slopvac_command_source"] == "bundled-offline":
        if summary["slopvac_version"] != "slopvac, version 2.11.0":
            temporary_runtime.cleanup()
            return finish("ERROR", "Bundled SlopVac version mismatch", 3)
        if summary["vale_version"] != "vale version 3.24.0":
            temporary_runtime.cleanup()
            return finish("ERROR", "Bundled Vale version mismatch", 3)

    command.extend(["lint", "--profile", args.profile, "--format", "json", "--out", str(raw_path)])
    if args.mode == "code-comments":
        command.extend(["--mode", "code-comments"])
    if args.config:
        command.extend(["--config", str(args.config.resolve())])
    command.extend(str(p) for p in paths)
    summary["command"] = command

    try:
        process = subprocess.run(
            command, text=True, capture_output=True, timeout=args.timeout,
            check=False, env=runtime_env,
        )
    except subprocess.TimeoutExpired:
        return finish("ERROR", "SlopVac timed out; no pass evidence", 3)
    except (OSError, ValueError) as exc:
        return finish("ERROR", "SlopVac could not execute: " + str(exc), 3)
    finally:
        if temporary_runtime is not None:
            temporary_runtime.cleanup()

    summary["return_code"] = process.returncode
    summary["stderr_tail"] = process.stderr[-1500:]
    if not raw_path.is_file():
        # A changed upstream version might emit JSON to stdout only.
        try:
            json.loads(process.stdout)
        except (json.JSONDecodeError, TypeError):
            return finish("ERROR", "No JSON report produced; inspect stderr_tail", 3)
        secure_write(raw_path, process.stdout)

    try:
        # Reports may include proprietary text excerpts: private permissions.
        os.chmod(raw_path, 0o600)
        data = json.loads(raw_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return finish("ERROR", "SlopVac report missing or invalid JSON", 3)
    if not isinstance(data, dict):
        return finish("ERROR", "Unexpected JSON report root type", 3)

    documents = data.get("documents")
    if not isinstance(documents, list) or not documents:
        return finish("INCOMPLETE", "No checked documents in the upstream report", 2)
    if any(not isinstance(item, dict) for item in documents):
        return finish("ERROR", "Malformed document entries in upstream report", 3)
    summary["checked_documents"] = len(documents)
    summary["unchecked_entries"] = unchecked_count(data)
    summary["raw_report"] = str(raw_path)
    summary["slopvac_summary"] = data.get("summary")

    # Exact named files must not disappear from a check. Directory filters may be
    # intentional, so do not infer a directory-level expected document count.
    named_files = [p for p in paths if p.is_file()]
    if len(documents) < len(named_files):
        return finish("INCOMPLETE", "Fewer reported documents than explicitly named input files", 2)
    reported_files = [str(Path(item.get("path", "")).resolve()) for item in documents]
    absent = [str(p) for p in named_files if str(p) not in reported_files]
    if absent:
        return finish("INCOMPLETE", "Named input not present in upstream report: " + ", ".join(absent), 2)
    if len(reported_files) != len(set(reported_files)):
        return finish("ERROR", "Duplicate document entries in the upstream report", 3)

    try:
        changed = [str(p) for p in named_files if input_record(p)["sha256"] != next(
            record["sha256"] for record in summary["inputs"] if record["path"] == str(p)
        )]
    except (OSError, StopIteration):
        return finish("ERROR", "Could not verify source integrity after lint", 3)
    if changed:
        return finish("ERROR", "Input changed unexpectedly during lint: " + ", ".join(changed), 3)

    if process.returncode == 2 or summary["unchecked_entries"] > 0:
        return finish("INCOMPLETE", "One or more selected checks were not run", 2)
    if not summary["vale_compatible"]:
        return finish(
            "INCOMPLETE", "Vale >=3.15 not verified on PATH; cannot certify full coverage", 2,
        )
    if process.returncode == 0:
        return finish("PASS", "Configured SlopVac checks passed; independent content review still required", 0)
    if process.returncode == 1:
        return finish("FINDINGS", "Configured SlopVac quality gate failed; triage and recheck", 1)
    return finish("ERROR", "Unexpected SlopVac exit code: " + str(process.returncode), 3)


if __name__ == "__main__":
    sys.exit(main())
