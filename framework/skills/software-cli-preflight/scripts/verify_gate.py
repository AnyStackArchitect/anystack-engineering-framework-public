#!/usr/bin/env python3
"""Independent cross-artifact source/evidence revalidation for tool-gate-runtime v1.0.

A PASS means only that the configured scanner's verified report matches these bytes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys

from run_gate import (_inside, _has_linked_component, _source_inventory, CONTRACT_VERSION, digest_file,
                      GateFailure, parse_manifest, REPORT_PROTOCOL)


def mismatch(code: str, text: str):
    raise GateFailure("ERROR", code, text)


def load_dict(path: Path, kind: str) -> dict:
    if not path.is_file() or path.stat().st_size > 2 * 1024 * 1024:
        mismatch("EVIDENCE_MISSING", f"Missing or oversized {kind}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        mismatch("EVIDENCE_MALFORMED", f"Invalid {kind} JSON")
    if not isinstance(data, dict):
        mismatch("EVIDENCE_MALFORMED", f"Expected object for {kind}")
    return data


def verify(summary: dict, report: dict, report_bytes: bytes, manifest_path: Path, source_path: Path) -> dict:
    root = Path(__file__).resolve().parent.parent
    manifest, manifest_canonical, binary = parse_manifest(root, str(manifest_path))
    if summary.get("contract_version") != CONTRACT_VERSION:
        mismatch("EVIDENCE_VERSION", "Unexpected tool gate summary contract")
    if summary.get("manifest_sha256") != digest_file(manifest_canonical):
        mismatch("MANIFEST_STALE", "Trusted manifest has changed since the reported run")
    tool = summary.get("tool")
    if not isinstance(tool, dict) or any(tool.get(k) != v for k, v in {
        "name": manifest["tool"]["name"], "version": manifest["tool"]["version"],
        "binary_sha256": digest_file(binary),
        "version_probe": manifest["tool"]["version_probe"]["stdout"],
    }.items()):
        mismatch("EXECUTABLE_STALE", "Tool identity, pinned binary, or version record differs")
    if summary.get("raw_report_sha256") != hashlib.sha256(report_bytes).hexdigest():
        mismatch("REPORT_TAMPERED", "Raw tool report differs from the original scan evidence")
    observed = summary.get("execution")
    if not isinstance(observed, dict) or observed.get("backend") != "offline-cli" or observed.get("network_isolation_enforced") is not False:
        mismatch("EXECUTION_NOT_VERIFIED", "Expected bounded local CLI execution metadata is missing")
    code = observed.get("tool_exit_code")
    if type(code) is not int:
        mismatch("EXECUTION_NOT_VERIFIED", "Missing numeric native tool exit")
    original_status = manifest["invocation"]["exit_map"].get(str(code))
    if original_status not in ("PASS", "FINDINGS", "INCOMPLETE"):
        mismatch("EXECUTION_NOT_VERIFIED", "Native tool exit is not part of reviewed manifest")
    inp = summary.get("input")
    if not isinstance(inp, dict):
        mismatch("EVIDENCE_INPUT_MISSING", "Original scanned input identity is missing")
    limits = manifest["limits"]
    inventory = _source_inventory(source_path, limits["max_input_bytes"], limits["max_files"])
    for k in ("kind", "source_sha256", "files", "bytes"):
        if inp.get(k) != inventory[k]:
            mismatch("STALE_SOURCE", f"Current final input differs from scanned input: {k}")
    # A final package is often extracted to a different path for release QA.
    # Content identity, not the temporary extraction path, is authoritative.
    relocated = str(source_path.resolve(strict=True)) != inp.get("source")
    if report.get("protocol") != REPORT_PROTOCOL or report.get("status") != original_status:
        mismatch("REPORT_STATUS_CONFLICT", "Native report status disagrees with the approved executable exit")
    if report.get("input_sha256") != inventory["source_sha256"]:
        mismatch("STALE_SOURCE", "Native report source hash differs from current final input")
    if summary.get("status") != original_status:
        # INCOMPLETE is never a clean release even when it was the native status.
        if summary.get("status") != "INCOMPLETE":
            mismatch("SUMMARY_STATUS_CONFLICT", "Wrapper and native statuses disagree")
    if original_status == "INCOMPLETE" or summary.get("status") == "INCOMPLETE":
        raise GateFailure("INCOMPLETE", "SELECTED_SCAN_INCOMPLETE", "Native tool declared incomplete scan")
    coverage = report.get("coverage")
    if not isinstance(coverage, dict) or type(coverage.get("checked_items")) is not int or not isinstance(coverage.get("unchecked_items"), list):
        raise GateFailure("INCOMPLETE", "COVERAGE_UNKNOWN", "Raw scan does not prove coverage")
    if coverage["checked_items"] != inventory["files"] or coverage["unchecked_items"]:
        raise GateFailure("INCOMPLETE", "COVERAGE_UNCHECKED", "Raw scan has unchecked selected files")
    if summary.get("coverage") != coverage:
        mismatch("SUMMARY_COVERAGE_CONFLICT", "Wrapper coverage does not match raw tool output")
    findings = report.get("findings")
    saved = summary.get("findings")
    if not isinstance(findings, list) or not isinstance(saved, dict):
        mismatch("FINDINGS_TAMPERED", "Native or wrapper findings are unavailable")
    sev = {"error": 0, "warning": 0, "suggestion": 0, "info": 0}
    for entry in findings:
        if not isinstance(entry, dict) or entry.get("severity") not in sev:
            mismatch("FINDINGS_TAMPERED", "Unexpected finding severity")
        sev[entry["severity"]] += 1
    if saved.get("count") != len(findings) or saved.get("severity") != sev or saved.get("items") != findings:
        mismatch("FINDINGS_TAMPERED", "Wrapper findings differ from actual native report")
    if original_status == "PASS" and sev["error"]:
        mismatch("PASS_WITH_ERRORS", "Native tool PASS contains enforced errors")
    return {"status": original_status,
            "source_sha256": inventory["source_sha256"],
            "tool_sha256": tool["binary_sha256"],
            "raw_report_sha256": hashlib.sha256(report_bytes).hexdigest(),
            "files_verified": inventory["files"],
            "relocated_identical_source": relocated,
            "unchecked": 0,
            "findings": len(findings),
            "meaning": "Exact tool evidence binding only; not an independent domain or release approval"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Re-check tool evidence against an exact final source")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--gate-summary", required=True)
    parser.add_argument("--tool-report", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    evidence = {"contract_version": CONTRACT_VERSION, "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "status": "ERROR", "code": "UNKNOWN", "reason": "Validation not completed"}
    try:
        summary = load_dict(Path(args.gate_summary), "wrapper summary")
        report_path = Path(args.tool_report)
        if not report_path.is_file() or report_path.stat().st_size > 2 * 1024 * 1024:
            mismatch("EVIDENCE_MISSING", "Missing or oversized native tool report")
        blob = report_path.read_bytes()
        report = load_dict(report_path, "native report")
        verified = verify(summary, report, blob, Path(args.manifest).absolute(), Path(args.input).absolute())
        evidence.update(verified)
        evidence["code"] = None
        evidence["reason"] = "Evidence matches the exact current input"
    except GateFailure as exc:
        evidence.update({"status": exc.state, "code": exc.code, "reason": str(exc)})
    except Exception as exc:
        evidence.update({"status": "ERROR", "code": "UNEXPECTED_ERROR", "reason": f"{type(exc).__name__}: {exc}"})
    out = Path(args.out).absolute()
    source = Path(args.input).absolute()
    # Never write verification into a directory being scanned or overwrite its
    # exact source file. Such a write could invalidate evidence we just checked.
    if (_has_linked_component(out) or out == source or
        (source.is_dir() and _inside(out.resolve(strict=False), source.resolve(strict=False))) or
        _inside(out.resolve(strict=False), Path(__file__).resolve().parent.parent)):
        print("BLOCKED: Verification output would modify scanned input", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{evidence['status']}: {evidence.get('code') or 'SOURCE_BOUND'}")
    return {"PASS": 0, "FINDINGS": 1, "INCOMPLETE": 2, "BLOCKED": 2, "ERROR": 3}[evidence["status"]]


if __name__ == "__main__":
    sys.exit(main())
