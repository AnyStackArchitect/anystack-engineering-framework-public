"""Unit contract tests for the launcher. Stub SlopVac != live end-to-end lint."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_gate.py"


class GateContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.input = self.root / "draft.md"
        self.input.write_text("A paragraph of text for testing.\n", encoding="utf-8")
        self.report = self.root / "reports"
        self.stub = self.bin / "slopvac-stub"
        self.stub.write_text(
            f"#!{sys.executable}\n"
            "import json, os, pathlib, sys\n"
            "if '--version' in sys.argv:\n"
            "    print('slopvac 2.10.0 (test stub)')\n"
            "    sys.exit(0)\n"
            "mode = os.environ.get('STUB_MODE', 'pass')\n"
            "if '--out' not in sys.argv or '--format' not in sys.argv or 'lint' not in sys.argv:\n"
            "    sys.exit(4)\n"
            "target = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])\n"
            "paths = [str(p) for p in sys.argv if p.endswith('.md')]\n"
            "doc = {'path': paths[0] if paths else 'unknown',\n"
            "       'unchecked': ['vale.sentence-test'] if mode == 'unchecked' else []}\n"
            "docs = [] if mode == 'empty' else [doc]\n"
            "if mode == 'short_report': docs = [doc]\n"
            "if mode == 'malformed': docs = [42]\n"
            "if mode == 'change_input': pathlib.Path(paths[0]).write_text('mutated', encoding='utf-8')\n"
            "if mode != 'no_json': target.write_text(json.dumps({'documents': docs, 'summary': {'total': 0}}))\n"
            "if mode == 'no_json': print('cli failed', file=sys.stderr); sys.exit(4)\n"
            "if mode == 'finding': sys.exit(1)\n"
            "if mode == 'unchecked': sys.exit(2)\n"
            "sys.exit(0)\n",
            encoding="utf-8",
        )
        self.stub.chmod(0o755)
        self.vale = self.bin / "vale"
        self.vale.write_text(
            f"#!{sys.executable}\nprint('vale version 3.15.1')\n", encoding="utf-8"
        )
        self.vale.chmod(0o755)

    def run_gate(
        self, *, stub_mode: str = "pass", vale: bool = True, extra: list[str] | None = None,
        targets: list[str] | None = None, no_cli: bool = False,
    ) -> tuple[subprocess.CompletedProcess[str], dict]:
        environ = dict(os.environ)
        environ["STUB_MODE"] = stub_mode
        if not vale:
            self.vale.rename(self.bin / "no_vale")
        environ["PATH"] = str(self.bin)
        args = [sys.executable, str(SCRIPT), "--profile", "normal", "--no-uvx",
                "--no-bundle", "--report-dir", str(self.report)]
        if not no_cli:
            args.extend(["--cli", str(self.stub)])
        args.extend(extra or [])
        args.extend(targets or [str(self.input)])
        result = subprocess.run(args, capture_output=True, text=True, env=environ, check=False, timeout=40)
        metadata = json.loads((self.report / "gate-summary.json").read_text(encoding="utf-8"))
        return result, metadata

    def test_pass_with_full_stubbed_coverage(self) -> None:
        process, meta = self.run_gate()
        self.assertEqual((process.returncode, meta["status"]), (0, "PASS"))
        self.assertEqual(meta["checked_documents"], 1)
        self.assertEqual(meta["unchecked_entries"], 0)
        self.assertTrue(meta["vale_compatible"])
        self.assertEqual(meta["slopvac_command_source"], "explicit")
        self.assertTrue((self.report / "slopvac-report.json").is_file())
        self.assertNotIn("--fix", meta["command"])

    def test_findings_not_called_pass(self) -> None:
        process, meta = self.run_gate(stub_mode="finding")
        self.assertEqual((process.returncode, meta["status"]), (1, "FINDINGS"))

    def test_unchecked_makes_incomplete(self) -> None:
        process, meta = self.run_gate(stub_mode="unchecked")
        self.assertEqual((process.returncode, meta["status"]), (2, "INCOMPLETE"))
        self.assertEqual(meta["unchecked_entries"], 1)

    def test_missing_vale_cannot_pass_even_when_cli_misreports(self) -> None:
        process, meta = self.run_gate(vale=False)
        self.assertEqual((process.returncode, meta["status"]), (2, "INCOMPLETE"))
        self.assertFalse(meta["vale_compatible"])

    def test_missing_or_invalid_json_is_error(self) -> None:
        process, meta = self.run_gate(stub_mode="no_json")
        self.assertEqual((process.returncode, meta["status"]), (3, "ERROR"))
        self.assertFalse((self.report / "slopvac-report.json").exists())

    def test_empty_documents_is_incomplete(self) -> None:
        process, meta = self.run_gate(stub_mode="empty")
        self.assertEqual((process.returncode, meta["status"]), (2, "INCOMPLETE"))

    def test_malformed_documents_is_error(self) -> None:
        process, meta = self.run_gate(stub_mode="malformed")
        self.assertEqual((process.returncode, meta["status"]), (3, "ERROR"))

    def test_source_modification_is_error(self) -> None:
        process, meta = self.run_gate(stub_mode="change_input")
        self.assertEqual((process.returncode, meta["status"]), (3, "ERROR"))

    def test_missing_explicit_file_is_not_executed(self) -> None:
        process, meta = self.run_gate(targets=[str(self.root / "does_not_exist.md")])
        self.assertEqual((process.returncode, meta["status"]), (3, "NOT_EXECUTED"))

    def test_does_not_invoke_uvx_without_permission(self) -> None:
        process, meta = self.run_gate(no_cli=True)
        self.assertEqual((process.returncode, meta["status"]), (3, "NOT_EXECUTED"))

    def test_rejects_pdf_without_faking_prose(self) -> None:
        pdf = self.root / "draft.pdf"
        pdf.write_bytes(b"%PDF-1.4\n")
        process, meta = self.run_gate(targets=[str(pdf)])
        self.assertEqual((process.returncode, meta["status"]), (3, "NOT_EXECUTED"))

    def test_disallows_stale_result_reuse(self) -> None:
        first, _ = self.run_gate()
        self.assertEqual(first.returncode, 0)
        second, meta = self.run_gate(stub_mode="no_json")
        self.assertEqual((second.returncode, meta["status"]), (3, "ERROR"))
        self.assertFalse((self.report / "slopvac-report.json").exists())

    def test_short_document_count_prevents_partial_pass(self) -> None:
        second_file = self.root / "other.md"
        second_file.write_text("More text", encoding="utf-8")
        process, meta = self.run_gate(targets=[str(self.input), str(second_file)])
        self.assertEqual((process.returncode, meta["status"]), (2, "INCOMPLETE"))


if __name__ == "__main__":
    unittest.main()
