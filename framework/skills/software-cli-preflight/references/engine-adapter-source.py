#!/usr/bin/env python3
"""Pinned offline adapters for actionlint, zizmor, ShellCheck.

Designed to run from an immutable, SHA256-pinned zipapp copied by Tool Gate
Runtime. This script is an adapter, not a container/sandbox or release approval.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import selectors
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile

PROTOCOL = "tool-gate-report-v1"
ARCHIVES = {
    "actionlint": {
        "resource": "vendor/actionlint.tar.gz", "member": "actionlint",
        "archive_sha": "8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8",
        "binary_sha": "c872d6db8c6bf83a8eaa704fc93999f027d55dffbc63b8a6abdccb47df5f4cd4",
        "version": "1.7.12",
    },
    "zizmor": {
        "resource": "vendor/zizmor.tar.gz", "member": "zizmor",
        "archive_sha": "e65324f4430c2717591937edcec90ccbefaf14c174f8ec9415e03ca875b46e1a",
        "binary_sha": "d39db5594fd89d57fdadd744079e1b3a405f24ff312714904f8bd708c69f322f",
        "version": "1.30.1",
    },
    "shellcheck": {
        "resource": "vendor/shellcheck.tar.gz", "member": "shellcheck-v0.11.0/shellcheck",
        "archive_sha": "b7af85e41cc99489dcc21d66c6d5f3685138f06d34651e6d34b42ec6d54fe6f6",
        "binary_sha": "4da528ddb3a4d1b7b24a59d4e16eb2f5fd960f4bd9a3708a15baddbdf1d5a55b",
        "version": "0.11.0",
    },
}

class NativeProblem(Exception):
    pass


def sha(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fp:
        while chunk := fp.read(1048576):
            h.update(chunk)
    return h.hexdigest()


def input_hash(path: Path) -> str:
    if path.is_file():
        return file_sha(path)
    h = hashlib.sha256()
    for base, dirs, files in os.walk(path, followlinks=False):
        dirs.sort()
        for f in sorted(files):
            child = Path(base) / f
            st = child.stat()
            rel = child.relative_to(path).as_posix()
            h.update(rel.encode("utf-8", "surrogateescape"))
            h.update(b"\x00")
            h.update(str(st.st_size).encode("ascii"))
            h.update(b"\x00")
            h.update(file_sha(child).encode("ascii"))
            h.update(b"\n")
    return h.hexdigest()


def bundle_unpack(archive: zipfile.ZipFile, tool: str, directory: Path) -> Path:
    info = ARCHIVES[tool]
    archive_bytes = archive.read(info["resource"])
    if sha(archive_bytes) != info["archive_sha"]:
        raise NativeProblem(f"{tool}: upstream archive checksum mismatch")
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as package:
        member = package.getmember(info["member"])
        if not member.isfile() or member.size > 75 * 1024 * 1024:
            raise NativeProblem(f"{tool}: unsafe or oversized binary tar member")
        stream = package.extractfile(member)
        if stream is None:
            raise NativeProblem(f"{tool}: member not available")
        content = stream.read(member.size + 1)
        if len(content) != member.size or sha(content) != info["binary_sha"]:
            raise NativeProblem(f"{tool}: upstream binary checksum mismatch")
    dest = directory / tool
    with dest.open("xb") as fp:
        fp.write(content)
    dest.chmod(0o700)
    return dest


def bounded(argv: list[str], *, cwd: Path, seconds: float = 20, max_output: int = 500000) -> tuple[int, bytes, bytes]:
    # Never run an imported command through a shell. The P0 parent provides
    # bounded outer execution as well. Network isolation is not enforced here.
    env = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "HOME": str(cwd), "TMPDIR": str(cwd)}
    try:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                shell=False, start_new_session=True)
    except OSError as exc:
        raise NativeProblem(f"could not execute native tool: {exc}") from exc
    stdout, stderr = [], []
    sizes = {"out": 0, "err": 0}
    select = selectors.DefaultSelector()
    assert proc.stdout and proc.stderr
    select.register(proc.stdout, selectors.EVENT_READ, "out")
    select.register(proc.stderr, selectors.EVENT_READ, "err")
    started = time.monotonic()
    try:
        while select.get_map():
            remaining = seconds - (time.monotonic() - started)
            if remaining <= 0:
                raise NativeProblem("native process timed out")
            for key, _ in select.select(timeout=min(remaining, .2)):
                b = os.read(key.fileobj.fileno(), 8192)
                if not b:
                    select.unregister(key.fileobj)
                    continue
                sizes[key.data] += len(b)
                if sizes[key.data] > max_output:
                    raise NativeProblem(f"native process {key.data} exceeded output limit")
                (stdout if key.data == "out" else stderr).append(b)
        remaining = seconds - (time.monotonic() - started)
        if remaining <= 0:
            raise NativeProblem("native process timed out")
        try:
            rc = proc.wait(timeout=remaining)
        except subprocess.TimeoutExpired as exc:
            raise NativeProblem("native process timed out") from exc
        return rc, b"".join(stdout), b"".join(stderr)
    finally:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait(timeout=2)
        select.close()
        proc.stdout.close()
        proc.stderr.close()


def probe_version(tool: str, binary: Path, cwd: Path) -> None:
    args = {"actionlint": ["-version"], "zizmor": ["--version"], "shellcheck": ["--version"]}[tool]
    rc, out, err = bounded([str(binary), *args], cwd=cwd, seconds=5, max_output=4096)
    plain = out.decode("utf-8", "replace")
    ver = ARCHIVES[tool]["version"]
    match = {
        "actionlint": lambda s: s.splitlines() and s.splitlines()[0].strip() == ver,
        "zizmor": lambda s: s.strip() == "zizmor " + ver,
        "shellcheck": lambda s: re.search(r"(?m)^version:\s*" + re.escape(ver) + r"\s*$", s) is not None,
    }[tool]
    if rc or not match(plain):
        raise NativeProblem(f"{tool}: native version probe failed (exit {rc})")


def select_files(tool: str, path: Path) -> tuple[list[Path], list[str], Path]:
    if not path.exists() or not (path.is_file() or path.is_dir()):
        raise NativeProblem("input is not a normal file/directory")
    if path.is_file():
        files = [path]
        root = path.parent
    else:
        root = path
        files = sorted(p for p in path.rglob("*") if p.is_file())
    selected, unchecked = [], []
    for p in files:
        rel = p.relative_to(root).as_posix()
        if tool in ("actionlint", "zizmor"):
            allowed = p.suffix.lower() in (".yml", ".yaml")
        else:
            allowed = p.suffix.lower() in (".sh", ".bash", ".ksh", ".dash")
            if not allowed and not p.suffix:
                with p.open("rb") as f:
                    prefix = f.readline(192).strip()
                if prefix.startswith(b"#!"):
                    tokens = prefix[2:].split()
                    executable = tokens[0].rsplit(b"/", 1)[-1].lower() if tokens else b""
                    if executable == b"env":
                        tokens = [x for x in tokens[1:] if not x.startswith(b"-")]
                        executable = tokens[0].lower() if tokens else b""
                    allowed = executable in {b"sh", b"bash", b"dash", b"ksh", b"busybox"}
        if allowed:
            selected.append(p)
        else:
            unchecked.append(rel)
    if not selected:
        unchecked.append("NO_APPLICABLE_INPUT_FILES")
    return selected, unchecked, root


def native_scan(tool: str, paths: list[Path], binary: Path, binaries: dict[str, Path], cwd: Path) -> tuple[list[dict], list[dict]]:
    findings: list[dict] = []
    evidence: list[dict] = []
    for p in paths:
        count_before = len(findings)
        rel = p.relative_to(cwd).as_posix()
        if tool == "actionlint":
            argv = [str(binary), "-no-color", "-pyflakes", "", "-shellcheck", str(binaries["shellcheck"]), "-format", "{{json .}}", rel]
        elif tool == "zizmor":
            argv = [str(binary), "--offline", "--no-config", "--no-ignores", "--no-exit-codes", "--format=json", "--no-progress", "--collect=workflows", rel]
        else:
            argv = [str(binary), "--norc", "--format=json1"]
            with p.open("rb") as fp:
                first = fp.readline(256).lower()
            if not first.startswith(b"#!"):
                dialect = "bash" if p.suffix == ".bash" else "ksh" if p.suffix == ".ksh" else "dash" if p.suffix == ".dash" else "sh"
                argv.append("--shell=" + dialect)
            argv.append(rel)
        rc, raw, stderr = bounded(argv, cwd=cwd, seconds=20, max_output=400000)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeError) as exc:
            raise NativeProblem(f"{tool}: native JSON malformed for {rel}, rc={rc}, stderr={stderr[:300].decode('utf-8','replace')}") from exc
        if tool == "actionlint":
            if not isinstance(data, list) or rc not in (0, 1):
                raise NativeProblem(f"{tool}: unexpected native status {rc} for {rel}")
            for f in data:
                if not isinstance(f, dict) or not isinstance(f.get("line"), int) or not isinstance(f.get("message"), str):
                    raise NativeProblem("actionlint produced an unsupported diagnostic schema")
                findings.append({"rule_id": "actionlint." + str(f.get("kind", "unknown")), "severity": "error", "path": rel, "line": f["line"], "message": f["message"][:4096]})
        elif tool == "zizmor":
            if not isinstance(data, list) or rc != 0:
                raise NativeProblem(f"{tool}: unexpected native status {rc} for {rel}")
            severity = {"high": "error", "medium": "warning", "low": "suggestion", "informational": "info"}
            for f in data:
                if not isinstance(f, dict) or not isinstance(f.get("ident"), str) or not isinstance(f.get("desc"), str):
                    raise NativeProblem("zizmor produced an unsupported finding schema")
                primary = next((loc for loc in f.get("locations", []) if isinstance(loc, dict) and loc.get("symbolic", {}).get("kind") == "Primary"), None)
                point = (primary or {}).get("concrete", {}).get("location", {}).get("start_point", {})
                line = point.get("row") if isinstance(point, dict) else None
                level = str((f.get("determinations") or {}).get("severity", "")).lower()
                if level not in severity:
                    raise NativeProblem(f"zizmor: unknown finding severity {level}")
                # zizmor JSON source coordinates are zero-based.
                findings.append({"rule_id": "zizmor." + f["ident"], "severity": severity[level], "path": rel,
                                 "line": line + 1 if isinstance(line, int) and line >= 0 else None,
                                 "message": f["desc"][:4096]})
        else:
            if not isinstance(data, dict) or not isinstance(data.get("comments"), list) or rc not in (0, 1):
                raise NativeProblem(f"{tool}: native JSON/status unsupported for {rel} rc={rc}")
            sev = {"error": "error", "warning": "warning", "info": "suggestion", "style": "info"}
            for f in data["comments"]:
                if not isinstance(f, dict) or not isinstance(f.get("code"), int) or not isinstance(f.get("message"), str):
                    raise NativeProblem("shellcheck produced an unsupported diagnostic schema")
                level = str(f.get("level", "")).lower()
                if level not in sev:
                    raise NativeProblem(f"shellcheck: unknown finding severity {level}")
                findings.append({"rule_id": "SC" + str(f["code"]), "severity": sev[level], "path": rel,
                                 "line": f.get("line"), "message": f["message"][:4096]})
        if (rc == 0 and tool == "actionlint" and len(findings) != count_before) or (rc == 0 and tool == "shellcheck" and data.get("comments")):
            raise NativeProblem(f"{tool}: PASS exit contradicts native diagnostic count")
        if rc == 1 and tool != "zizmor" and len(findings) == count_before:
            raise NativeProblem(f"{tool}: failure exit without explainable diagnostics")
        evidence.append({"path": rel, "exit_code": rc, "native_report_sha256": sha(raw),
                         "native_stdout": raw.decode("utf-8", "replace"), "stderr": stderr.decode("utf-8", "replace")[:3000]})
    return findings, evidence


def execute(tool: str, input_path: Path | None, version_only: bool) -> int:
    with tempfile.TemporaryDirectory(prefix="p1-preflight-") as folder, zipfile.ZipFile(Path(sys.argv[0]), "r") as archive:
        stage = Path(folder)
        native = bundle_unpack(archive, tool, stage)
        binaries = {tool: native}
        if tool == "actionlint" and not version_only:
            binaries["shellcheck"] = bundle_unpack(archive, "shellcheck", stage)
        for name, executable in binaries.items():
            probe_version(name, executable, stage)
        if version_only:
            print(f"{tool} {ARCHIVES[tool]['version']}")
            return 0
        assert input_path is not None
        input_path = input_path.resolve(strict=True)
        before = input_hash(input_path)
        selected, unchecked, cwd = select_files(tool, input_path)
        findings, native_reports = native_scan(tool, selected, native, binaries, cwd) if selected else ([], [])
        after = input_hash(input_path)
        if before != after:
            raise NativeProblem("staged source changed during native tool execution")
        status = "INCOMPLETE" if unchecked else "FINDINGS" if findings else "PASS"
        report = {"protocol": PROTOCOL, "status": status, "input_sha256": before,
                  "coverage": {"checked_items": len(selected), "unchecked_items": unchecked},
                  "findings": findings,
                  "native": {"engine": tool, "version": ARCHIVES[tool]["version"],
                             "mode": "offline", "all_config_ignored": True,
                             "native_reports": native_reports,
                             "network_isolation_enforced": False,
                             "note": "Serialized original tool stdout preserved per file; not a claim of full external coverage"}}
        print(json.dumps(report, separators=(",", ":"), ensure_ascii=False))
        return {"PASS": 0, "FINDINGS": 1, "INCOMPLETE": 2}[status]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tool", choices=sorted(ARCHIVES), required=True)
    parser.add_argument("--version", action="store_true")
    parser.add_argument("--input")
    args = parser.parse_args()
    if not args.version and not args.input:
        parser.error("--input is required for scanning")
    try:
        return execute(args.tool, Path(args.input) if args.input else None, args.version)
    except (NativeProblem, OSError, KeyError, tarfile.TarError, zipfile.BadZipFile, ValueError) as exc:
        print(f"P1_NATIVE_ERROR: {exc}", file=sys.stderr)
        return 3

if __name__ == "__main__":
    raise SystemExit(main())
