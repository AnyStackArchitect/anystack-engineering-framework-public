#!/usr/bin/env python3
"""Tool Gate Runtime v1.0: pinned, bounded local CLI proof for trusted skill assets.

This is not an operating-system sandbox. Never execute untrusted tool binaries or manifests.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import platform
import re
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

CONTRACT_VERSION = "1.0"
REPORT_PROTOCOL = "tool-gate-report-v1"
STATUSES = {"PASS", "FINDINGS", "INCOMPLETE", "BLOCKED", "ERROR"}
TERMINAL_CODES = {"PASS": 0, "FINDINGS": 1, "INCOMPLETE": 2, "BLOCKED": 2, "ERROR": 3}
PLACEHOLDERS = {"{binary}", "{input}", "{workdir}"}
SHA = re.compile(r"^[a-f0-9]{64}$")


class GateFailure(Exception):
    def __init__(self, state: str, code: str, message: str):
        super().__init__(message)
        self.state, self.code = state, code


def fail(state: str, code: str, message: str) -> None:
    raise GateFailure(state, code, message)


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def compact_json_write(path: Path, obj: dict) -> None:
    temp = path.with_name("." + path.name + ".tmp")
    temp.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _inside(candidate: Path, root: Path) -> bool:
    return candidate == root or root in candidate.parents


def _has_linked_component(path: Path) -> bool:
    # Checking only path.is_symlink() misses a linked parent directory.
    current = Path(path.anchor)
    for segment in path.parts[1:]:
        current = current / segment
        if current.is_symlink():
            return True
    return False


def _trusted_path(root: Path, relative: str, *, regular: bool = True) -> Path:
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        fail("BLOCKED", "MANIFEST_PATH_INVALID", "Missing or invalid trusted asset path")
    rel = Path(relative)
    if rel.is_absolute() or any(x in (".", "..") for x in rel.parts):
        fail("BLOCKED", "MANIFEST_PATH_TRAVERSAL", "Trusted path must remain relative to skill root")
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            fail("BLOCKED", "ASSET_SYMLINK", "Trusted asset path includes a symlink")
    resolved = current.resolve(strict=False)
    if not _inside(resolved, root):
        fail("BLOCKED", "ASSET_OUTSIDE_ROOT", "Trusted asset resolves outside skill root")
    if regular and (not resolved.is_file() or not stat.S_ISREG(resolved.stat().st_mode)):
        fail("BLOCKED", "ASSET_NOT_FILE", "Required trusted asset does not exist or is not a file")
    return resolved


def _integer_limit(data: dict, key: str, lo: int, hi: int) -> int:
    x = data.get(key)
    if type(x) is not int or not lo <= x <= hi:
        fail("BLOCKED", "LIMITS_INVALID", f"Invalid bounded limit: {key}")
    return x


def _argv_template(template: object) -> list[str]:
    if not isinstance(template, list) or not template or template[0] != "{binary}" or len(template) > 64:
        fail("BLOCKED", "ARGV_INVALID", "Trusted argv must start with {binary} and be bounded")
    for part in template:
        if not isinstance(part, str) or not part or "\x00" in part or len(part) > 2048:
            fail("BLOCKED", "ARGV_INVALID", "A trusted argv token is empty, oversized or contains NUL")
        mentions = re.findall(r"\{[^{}]*\}", part)
        if any(tok not in PLACEHOLDERS for tok in mentions) or "{" in re.sub(r"\{[^{}]*\}", "", part) or "}" in re.sub(r"\{[^{}]*\}", "", part):
            fail("BLOCKED", "ARGV_PLACEHOLDER", "Unexpected placeholder or brace in trusted argv")
    return template


def parse_manifest(root: Path, manifest_path: str) -> tuple[dict, Path, Path]:
    manifest = Path(manifest_path).absolute()
    if _has_linked_component(manifest):
        fail("BLOCKED", "MANIFEST_SYMLINK", "Trusted manifest path contains a symlink")
    canonical = manifest.resolve(strict=False)
    if not _inside(canonical, root):
        fail("BLOCKED", "UNTRUSTED_MANIFEST", "Manifest must be inside the installed skill package")
    if not canonical.is_file() or canonical.stat().st_size > 65536:
        fail("BLOCKED", "MANIFEST_UNAVAILABLE", "Trusted manifest missing or oversized")
    try:
        data = json.loads(canonical.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError) as exc:
        fail("BLOCKED", "MANIFEST_INVALID", f"Trusted manifest cannot be parsed: {exc}")
    if not isinstance(data, dict) or data.get("schema_version") != CONTRACT_VERSION:
        fail("BLOCKED", "MANIFEST_SCHEMA", "Unsupported trusted manifest schema")
    tool, run, runtime, limits = (data.get(k) for k in ("tool", "invocation", "runtime", "limits"))
    if any(not isinstance(x, dict) for x in (tool, run, runtime, limits)):
        fail("BLOCKED", "MANIFEST_SCHEMA", "Missing tool, invocation, runtime or limits")
    if not isinstance(tool.get("name"), str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,47}", tool["name"]):
        fail("BLOCKED", "TOOL_NAME", "Tool name must be a simple stable identifier")
    if not isinstance(tool.get("version"), str) or not 1 <= len(tool["version"]) <= 48:
        fail("BLOCKED", "TOOL_VERSION", "Tool version missing or invalid")
    if not isinstance(tool.get("sha256"), str) or SHA.fullmatch(tool["sha256"]) is None:
        fail("BLOCKED", "TOOL_DIGEST", "Trusted manifest needs exact lowercase SHA-256")
    binary = _trusted_path(root, tool.get("path"))
    if digest_file(binary) != tool["sha256"]:
        fail("BLOCKED", "TOOL_HASH_MISMATCH", "Trusted executable does not match pinned SHA-256")
    probe = tool.get("version_probe")
    if not isinstance(probe, dict) or not isinstance(probe.get("stdout"), str):
        fail("BLOCKED", "VERSION_PROBE", "Explicit version probe and expected stdout are required")
    _argv_template(probe.get("argv"))
    _argv_template(run.get("argv"))
    if run.get("report_format") != "json-v1":
        fail("BLOCKED", "REPORT_FORMAT", "P0 supports only explicit normalized json-v1 reports")
    code_map = run.get("exit_map")
    if not isinstance(code_map, dict) or code_map.get("0") != "PASS":
        fail("BLOCKED", "EXIT_MAP", "Trusted exit map must explicitly map 0 to PASS")
    for raw_code, state in code_map.items():
        if not re.fullmatch(r"\d{1,3}", str(raw_code)) or state not in ("PASS", "FINDINGS", "INCOMPLETE"):
            fail("BLOCKED", "EXIT_MAP", "Unexpected tool exit mapping")
        if raw_code != "0" and state == "PASS":
            fail("BLOCKED", "EXIT_MAP", "Nonzero tool exits may not map to PASS")
    if runtime.get("network") != "not-required-not-enforced":
        fail("BLOCKED", "NETWORK_MODE_UNAVAILABLE", "P0 cannot run network-dependent or network-isolation-required tools")
    if not isinstance(runtime.get("os"), list) or not isinstance(runtime.get("architecture"), list):
        fail("BLOCKED", "PLATFORM_SCHEMA", "Supported platform must be declared")
    if sys.platform not in runtime["os"] or platform.machine().lower() not in [a.lower() for a in runtime["architecture"]]:
        fail("BLOCKED", "PLATFORM_UNSUPPORTED", "This runtime is not in the manifest's tested platform list")
    _integer_limit(limits, "seconds", 1, 300)
    _integer_limit(limits, "max_output_bytes", 1024, 2 * 1024 * 1024)
    _integer_limit(limits, "max_input_bytes", 1, 1024 * 1024 * 1024)
    _integer_limit(limits, "max_files", 1, 50000)
    return data, canonical, binary


def _source_inventory(path: Path, max_bytes: int, max_files: int) -> dict:
    if _has_linked_component(path.absolute()):
        fail("BLOCKED", "INPUT_SYMLINK", "Input path contains a symlink")
    path = path.resolve(strict=False)
    if not path.exists():
        fail("BLOCKED", "INPUT_MISSING", "Input file/directory does not exist")
    if path.is_file():
        if not stat.S_ISREG(path.stat().st_mode):
            fail("BLOCKED", "INPUT_SPECIAL", "Input must be a regular file")
        size = path.stat().st_size
        if size > max_bytes:
            fail("BLOCKED", "INPUT_TOO_LARGE", "Input exceeds trusted manifest byte limit")
        return {"kind": "file", "source_sha256": digest_file(path), "files": 1, "bytes": size}
    if not path.is_dir():
        fail("BLOCKED", "INPUT_SPECIAL", "Input must be file or directory")
    digest = hashlib.sha256()
    total = 0
    count = 0
    for cur, dirs, files in os.walk(path, topdown=True, followlinks=False):
        dirs.sort()
        files.sort()
        for name in dirs:
            child = Path(cur) / name
            if child.is_symlink():
                fail("BLOCKED", "INPUT_SYMLINK", "Input directory contains a symlink")
            if not stat.S_ISDIR(child.stat().st_mode):
                fail("BLOCKED", "INPUT_SPECIAL", "Input directory contains special node")
        for name in files:
            child = Path(cur) / name
            if child.is_symlink():
                fail("BLOCKED", "INPUT_SYMLINK", "Input directory contains a symlink")
            st = child.stat()
            if not stat.S_ISREG(st.st_mode):
                fail("BLOCKED", "INPUT_SPECIAL", "Input directory contains a non-regular file")
            count += 1
            total += st.st_size
            if count > max_files or total > max_bytes:
                fail("BLOCKED", "INPUT_TOO_LARGE", "Input directory exceeds file or byte limit")
            rel = child.relative_to(path).as_posix()
            digest.update(rel.encode("utf-8", errors="surrogateescape"))
            digest.update(b"\x00")
            digest.update(str(st.st_size).encode("ascii"))
            digest.update(b"\x00")
            digest.update(digest_file(child).encode("ascii"))
            digest.update(b"\n")
    if not count:
        fail("INCOMPLETE", "EMPTY_SCAN_SCOPE", "Input directory has no files to scan")
    return {"kind": "directory", "source_sha256": digest.hexdigest(), "files": count, "bytes": total}


def _stage_input(source: Path, dest: Path, info: dict) -> Path:
    if info["kind"] == "file":
        target = dest / source.name
        shutil.copyfile(source, target)
        target.chmod(0o444)
        return target
    target = dest / "input"
    shutil.copytree(source, target, symlinks=False)
    for root, dirs, files in os.walk(target, followlinks=False):
        for name in files:
            (Path(root) / name).chmod(0o444)
        for name in dirs:
            (Path(root) / name).chmod(0o555)
    target.chmod(0o555)
    return target


def _expand(tokens: list[str], binary: Path, input_path: Path, workdir: Path) -> list[str]:
    mapping = {"{binary}": str(binary), "{input}": str(input_path), "{workdir}": str(workdir)}
    expanded = []
    for tok in tokens:
        for key, value in mapping.items():
            tok = tok.replace(key, value)
        expanded.append(tok)
    return expanded


def _kill_group(proc: subprocess.Popen) -> None:
    try:
        if os.name == "posix":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
    except (ProcessLookupError, OSError):
        pass
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        pass


def bounded_process(argv: list[str], *, cwd: Path, timeout: int, output_limit: int) -> tuple[int, bytes, bytes, float]:
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "HOME": str(cwd), "TMPDIR": str(cwd)}
    begin = time.monotonic()
    try:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                shell=False, start_new_session=(os.name == "posix"))
    except OSError as exc:
        fail("BLOCKED", "EXEC_NOT_AVAILABLE", f"Unable to execute trusted tool: {type(exc).__name__}: {exc}")
    chunks: dict[str, list[bytes]] = {"stdout": [], "stderr": []}
    totals = {"stdout": 0, "stderr": 0}
    selector = selectors.DefaultSelector()
    assert proc.stdout is not None and proc.stderr is not None
    selector.register(proc.stdout, selectors.EVENT_READ, "stdout")
    selector.register(proc.stderr, selectors.EVENT_READ, "stderr")
    try:
        while selector.get_map():
            remain = timeout - (time.monotonic() - begin)
            if remain <= 0:
                fail("ERROR", "TOOL_TIMEOUT", "Tool exceeded its wall-time limit")
            for key, _ in selector.select(timeout=min(remain, .2)):
                data = os.read(key.fileobj.fileno(), 8192)
                if not data:
                    selector.unregister(key.fileobj)
                    continue
                stream = key.data
                totals[stream] += len(data)
                if totals[stream] > output_limit:
                    fail("ERROR", "OUTPUT_OVERFLOW", f"Tool {stream} exceeded bounded output limit")
                chunks[stream].append(data)
        remain = timeout - (time.monotonic() - begin)
        if remain <= 0:
            fail("ERROR", "TOOL_TIMEOUT", "Tool exceeded its wall-time limit")
        try:
            rc = proc.wait(timeout=remain)
        except subprocess.TimeoutExpired:
            fail("ERROR", "TOOL_TIMEOUT", "Tool exceeded its wall-time limit")
        return rc, b"".join(chunks["stdout"]), b"".join(chunks["stderr"]), round(time.monotonic() - begin, 3)
    except BaseException:
        _kill_group(proc)
        raise
    finally:
        selector.close()
        proc.stdout.close()
        proc.stderr.close()


def validate_native_report(blob: bytes, expected_status: str, inventory: dict) -> tuple[str, dict | None, str | None, str]:
    try:
        report = json.loads(blob.decode("utf-8"))
    except (UnicodeError, ValueError):
        fail("ERROR", "TOOL_REPORT_INVALID", "Tool did not produce valid UTF-8 JSON")
    if not isinstance(report, dict) or report.get("protocol") != REPORT_PROTOCOL:
        fail("ERROR", "TOOL_REPORT_SCHEMA", "Tool JSON missing required protocol identifier")
    if report.get("input_sha256") != inventory["source_sha256"]:
        fail("ERROR", "REPORT_SOURCE_MISMATCH", "Tool report source hash disagrees with staged input")
    if report.get("status") != expected_status:
        fail("ERROR", "REPORT_EXIT_CONFLICT", "Tool's reported status conflicts with its exit-code mapping")
    findings = report.get("findings")
    if not isinstance(findings, list) or len(findings) > 10000:
        fail("ERROR", "TOOL_FINDINGS_INVALID", "Tool findings must be a bounded list")
    for f in findings:
        if not isinstance(f, dict) or not isinstance(f.get("rule_id"), str) or not isinstance(f.get("message"), str) or f.get("severity") not in ("error", "warning", "suggestion", "info"):
            fail("ERROR", "TOOL_FINDINGS_INVALID", "Tool returned an invalid finding")
        if len(f["rule_id"]) > 128 or len(f["message"]) > 4096:
            fail("ERROR", "TOOL_FINDINGS_INVALID", "Tool finding field too large")
        if f.get("line") is not None and (type(f["line"]) is not int or f["line"] < 1):
            fail("ERROR", "TOOL_FINDINGS_INVALID", "Finding line number must be positive")
    coverage = report.get("coverage")
    if not isinstance(coverage, dict):
        return "INCOMPLETE", None, "SCAN_COVERAGE_MISSING", "Tool did not report selected coverage"
    checked = coverage.get("checked_items")
    unchecked = coverage.get("unchecked_items")
    if type(checked) is not int or not isinstance(unchecked, list) or any(not isinstance(x, str) for x in unchecked):
        return "INCOMPLETE", None, "SCAN_COVERAGE_INVALID", "Tool coverage fields are missing or invalid"
    clean_coverage = checked == inventory["files"] and not unchecked
    if not clean_coverage:
        return "INCOMPLETE", {"checked_items": checked, "unchecked_items": unchecked}, "SCAN_COVERAGE_INCOMPLETE", "Tool did not verify all selected input files"
    if expected_status == "PASS" and any(f["severity"] == "error" for f in findings):
        fail("ERROR", "PASS_CONTAINS_ERROR", "Tool reported PASS while including error-severity findings")
    reason = "Tool declared the scan incomplete" if expected_status == "INCOMPLETE" else ""
    return expected_status, {"checked_items": checked, "unchecked_items": unchecked}, "TOOL_INCOMPLETE" if reason else None, reason


def gate_manifest_report(manifest_path: Path, source: Path, outdir: Path) -> dict:
    root = Path(__file__).resolve().parent.parent
    manifest, canonical, binary = parse_manifest(root, str(manifest_path))
    initial_manifest_sha = digest_file(canonical)
    limits = manifest["limits"]
    max_bytes, max_files = limits["max_input_bytes"], limits["max_files"]
    inventory = _source_inventory(source, max_bytes, max_files)
    outcanon = outdir.resolve(strict=False)
    srcanon = source.resolve(strict=False)
    if _has_linked_component(outdir.absolute()) or (inventory["kind"] == "directory" and _inside(outcanon, srcanon)) or _inside(outcanon, root):
        fail("BLOCKED", "OUTPUT_WITHIN_INPUT", "QA output cannot be a symlink, inside input, or inside trusted skill files")
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "tool-report.json").unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="tool-gate-") as scratch:
        private = Path(scratch)
        stage = private / "staging"
        stage.mkdir()
        scan_path = _stage_input(srcanon, stage, inventory)
        staged = _source_inventory(scan_path, max_bytes, max_files)
        if staged != inventory:
            fail("ERROR", "STAGING_MISMATCH", "Staged copy differs from source before executing tool")
        # Python's ZipFile extraction may discard executable mode bits. Copy
        # the hash-verified asset to private staging and chmod THAT copy only.
        # Never change permissions on the installed skill's original binary.
        executable = private / ("verified-" + binary.name)
        shutil.copyfile(binary, executable)
        if digest_file(executable) != manifest["tool"]["sha256"]:
            fail("ERROR", "STAGED_BINARY_MISMATCH", "Private executable copy differs from pinned asset")
        executable.chmod(0o700)
        probe = manifest["tool"]["version_probe"]
        probe_argv = _expand(probe["argv"], executable, scan_path, private)
        rc, version_out, version_err, probe_dur = bounded_process(probe_argv, cwd=private, timeout=min(10, limits["seconds"]), output_limit=min(8192, limits["max_output_bytes"]))
        if rc != 0 or version_out.decode("utf-8", errors="replace").strip() != probe["stdout"]:
            fail("ERROR", "VERSION_PROBE_FAILED", "Trusted tool version probe disagrees with manifest")
        argv = _expand(manifest["invocation"]["argv"], executable, scan_path, private)
        rc, stdout, stderr, duration = bounded_process(argv, cwd=private, timeout=limits["seconds"], output_limit=limits["max_output_bytes"])
        (outdir / "tool-stderr.txt").write_bytes(stderr)
        if rc < 0:
            fail("ERROR", "TOOL_TERMINATED", "Tool was terminated by a signal")
        expected = manifest["invocation"]["exit_map"].get(str(rc))
        if expected is None:
            fail("ERROR", "TOOL_EXIT_UNKNOWN", f"Tool exit code {rc} not mapped in trusted manifest")
        # Retain bounded native stdout even if the JSON decoder rejects it.
        (outdir / "tool-stdout.txt").write_bytes(stdout)
        state, coverage, error_code, reason = validate_native_report(stdout, expected, inventory)
        (outdir / "tool-report.json").write_bytes(stdout)
        if _source_inventory(srcanon, max_bytes, max_files) != inventory:
            fail("ERROR", "SOURCE_MUTATED", "Original input changed during the tool scan")
        if _source_inventory(scan_path, max_bytes, max_files) != inventory:
            fail("ERROR", "STAGED_MUTATED", "Staged input changed during the tool scan")
        if digest_file(binary) != manifest["tool"]["sha256"] or digest_file(executable) != manifest["tool"]["sha256"]:
            fail("ERROR", "EXECUTABLE_MUTATED", "Original or private executable changed during scan")
        if digest_file(canonical) != initial_manifest_sha:
            fail("ERROR", "MANIFEST_MUTATED", "Trusted tool manifest changed during scan")
        original = json.loads(stdout.decode("utf-8"))
        findings = original["findings"]
        counts = {"error": 0, "warning": 0, "suggestion": 0, "info": 0}
        for f in findings:
            counts[f["severity"]] += 1
        return {
            "status": state, "error_code": error_code, "reason": reason,
            "manifest_sha256": initial_manifest_sha,
            "tool": {"name": manifest["tool"]["name"], "version": manifest["tool"]["version"],
                     "binary_sha256": digest_file(binary), "version_probe": probe["stdout"]},
            "input": {"source": str(srcanon), **inventory},
            "coverage": coverage,
            "findings": {"count": len(findings), "severity": counts, "items": findings},
            "execution": {"backend": "offline-cli", "network_policy": "not-required-not-enforced",
                          "network_isolation_enforced": False, "tool_exit_code": rc,
                          "duration_seconds": duration, "version_probe_seconds": probe_dur,
                          "shell": False, "input_staged": True},
            "raw_report": str((outdir / "tool-report.json").resolve()),
            "raw_report_sha256": hashlib.sha256(stdout).hexdigest(),
            "raw_stderr": str((outdir / "tool-stderr.txt").resolve())
        }


def write_human_report(outdir: Path, summary: dict) -> None:
    status = summary["status"]
    tool = summary.get("tool") or {}
    inp = summary.get("input") or {}
    coverage = summary.get("coverage") or {}
    findings = summary.get("findings") or {}
    lines = ["# Tool Gate Report", "",
             f"Status: **{status}**", "",
             f"Tool: `{tool.get('name', 'NOT_EXECUTED')}` ({tool.get('version', 'unavailable')})", "",
             f"Input SHA-256: `{inp.get('source_sha256', 'NOT_SCANNED')}`", "",
             f"Selected files: {inp.get('files', 'NOT_SCANNED')}", "",
             f"Checked: {coverage.get('checked_items', 'UNKNOWN')} | Unchecked: {len(coverage['unchecked_items']) if isinstance(coverage.get('unchecked_items'), list) else 'UNKNOWN'}", "",
             f"Findings: {findings.get('count', 'NOT_SCANNED')}", ""]
    if summary.get("reason"):
        lines.extend([f"Reason: {summary['reason']}", ""])
    for finding in (findings.get("items") or [])[:10]:
        # Findings are untrusted text even when a reviewed tool produced them.
        message = html.escape(finding["message"].replace("\n", " ").replace("\r", " ").replace("`", "'"), quote=False)
        lines.append(f"- `{finding['rule_id']}` ({finding['severity']}): {message}")
    if (findings.get("count") or 0) > 10:
        lines.append(f"- {findings['count'] - 10} additional findings in raw JSON")
    lines.extend(["", "This gate checks a selected tool invocation, not domain correctness or independent release readiness.",
                  "Network isolation is NOT enforced by the P0 runner.", ""])
    (outdir / "gate-report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run pinned offline CLI and preserve verified evidence")
    parser.add_argument("--manifest", required=True, help="Trusted manifest relative to the current skill package")
    parser.add_argument("--input", required=True, help="Canonical file or directory to scan")
    parser.add_argument("--report-dir", required=True, help="QA artifacts outside input directory")
    args = parser.parse_args()
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    out = Path(args.report_dir).absolute()
    summary: dict = {"contract_version": CONTRACT_VERSION, "started_utc": started,
                     "status": "ERROR", "error_code": "UNKNOWN", "reason": "Unexpected runtime failure"}
    try:
        # A run must have its own output directory. Never mix a new failure with
        # a stale PASS report from a previous invocation.
        if _has_linked_component(out) or (out.exists() and not out.is_dir()):
            print("BLOCKED: OUTPUT_UNSAFE - QA output must be a normal directory", file=sys.stderr)
            return 2
        if out.exists() and any(out.iterdir()):
            print("BLOCKED: OUTPUT_NOT_EMPTY - Use a fresh report directory", file=sys.stderr)
            return 2
        src = Path(args.input).absolute()
        trusted_root = Path(__file__).resolve().parent.parent
        if (src.is_dir() and _inside(out.resolve(strict=False), src.resolve(strict=False))) or _inside(out.resolve(strict=False), trusted_root):
            print("BLOCKED: OUTPUT_WITHIN_INPUT - Report output must be outside source and trusted skill", file=sys.stderr)
            return 2
        summary.update(gate_manifest_report(Path(args.manifest), src, out))
    except GateFailure as exc:
        summary.update({"status": exc.state, "error_code": exc.code, "reason": str(exc)})
    except Exception as exc:
        summary.update({"status": "ERROR", "error_code": "UNEXPECTED_EXCEPTION",
                        "reason": f"{type(exc).__name__}: {exc}"})
    summary["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    try:
        out.mkdir(parents=True, exist_ok=True)
        compact_json_write(out / "gate-summary.json", summary)
        write_human_report(out, summary)
    except OSError as exc:
        print(f"Unable to write gate evidence: {exc}", file=sys.stderr)
        return 3
    print(f"{summary['status']}: {summary.get('error_code') or 'SELECTED_GATE'} - {summary.get('reason', '')}".strip())
    return TERMINAL_CODES[summary["status"]]


if __name__ == "__main__":
    sys.exit(main())
