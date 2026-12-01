"""Real P1 tool + P0 protocol integration and fail-closed regression tests."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def cmd(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=95)

class RealToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="p1-suite-")
        self.addCleanup(self.tmp.cleanup)
        self.t = Path(self.tmp.name)

    def scan(self, tool, fixture, output="qa"):
        qa = self.t / output
        run = cmd(ROOT / "scripts/run_gate.py", "--manifest", ROOT / f"assets/{tool}-manifest.json",
                  "--input", fixture, "--report-dir", qa)
        summary = json.loads((qa / "gate-summary.json").read_text()) if (qa / "gate-summary.json").exists() else None
        report = json.loads((qa / "tool-report.json").read_text()) if (qa / "tool-report.json").exists() else None
        return run, summary, report

    def verify(self, tool, fixture, qa="qa", out="verification.json"):
        result = cmd(ROOT / "scripts/verify_gate.py", "--manifest", ROOT / f"assets/{tool}-manifest.json",
                     "--input", fixture, "--gate-summary", self.t / qa / "gate-summary.json",
                     "--tool-report", self.t / qa / "tool-report.json", "--out", self.t / out)
        return result, json.loads((self.t / out).read_text())

    def test_actionlint_clean(self):
        rc, s, rep = self.scan("actionlint", ROOT / "fixtures/clean-workflow.yml")
        self.assertEqual((rc.returncode, s["status"], rep["coverage"]["checked_items"]), (0,"PASS",1))
        self.assertFalse(rep["findings"])

    def test_actionlint_bad_expression_and_ref(self):
        rc,s,rep = self.scan("actionlint", ROOT / "fixtures/invalid-workflow.yml")
        self.assertEqual((rc.returncode,s["status"]),(1,"FINDINGS"))
        self.assertTrue({"actionlint.expression","actionlint.action"} <= {f["rule_id"] for f in rep["findings"]})

    def test_actionlint_uses_bundled_shellcheck_for_inline_shell(self):
        rc,s,rep = self.scan("actionlint", ROOT / "fixtures/embedded-shell-workflow.yml")
        self.assertEqual((rc.returncode,s["status"]),(1,"FINDINGS"))
        self.assertIn("actionlint.shellcheck", {f["rule_id"] for f in rep["findings"]})

    def test_zizmor_clean_offline(self):
        rc,s,rep = self.scan("zizmor", ROOT / "fixtures/clean-workflow.yml")
        self.assertEqual((rc.returncode,s["status"]),(0,"PASS"))
        self.assertEqual(rep["native"]["mode"],"offline")
        self.assertIs(rep["native"]["network_isolation_enforced"],False)

    def test_zizmor_risky_findings(self):
        rc,s,rep = self.scan("zizmor", ROOT / "fixtures/risky-workflow.yml")
        self.assertEqual((rc.returncode,s["status"]),(1,"FINDINGS"))
        ids = {f["rule_id"] for f in rep["findings"]}
        self.assertIn("zizmor.dangerous-triggers", ids)
        self.assertIn("zizmor.template-injection", ids)
        self.assertTrue(all(f["line"] is None or f["line"] >= 1 for f in rep["findings"]))
        self.assertEqual(rep["native"]["native_reports"][0]["exit_code"],0)

    def test_zizmor_malformed_workflow_returns_error(self):
        rc,s,_ = self.scan("zizmor", ROOT / "fixtures/invalid-workflow.yml")
        self.assertEqual((rc.returncode,s["status"]),(3,"ERROR"))
        self.assertFalse((self.t / "qa/tool-report.json").exists())

    def test_shellcheck_clean(self):
        rc,s,rep = self.scan("shellcheck", ROOT / "fixtures/clean.sh")
        self.assertEqual((rc.returncode,s["status"]),(0,"PASS"))
        self.assertEqual(len(rep["findings"]),0)

    def test_shellcheck_bad(self):
        rc,s,rep = self.scan("shellcheck", ROOT / "fixtures/bad.sh")
        self.assertEqual((rc.returncode,s["status"]),(1,"FINDINGS"))
        self.assertEqual(rep["findings"][0]["rule_id"],"SC2086")
        self.assertEqual(rep["findings"][0]["line"],3)

    def test_shellcheck_powershell_not_misrepresented_as_scanned(self):
        p = self.t / "sample.ps1"
        p.write_text("Write-Host 'hello'\n")
        rc,s,rep = self.scan("shellcheck", p)
        self.assertEqual((rc.returncode,s["status"]),(2,"INCOMPLETE"))
        self.assertEqual(s["coverage"]["checked_items"],0)

    def test_selected_workflow_directory_exact_coverage(self):
        folder = self.t / "workflows"
        folder.mkdir()
        shutil.copyfile(ROOT / "fixtures/clean-workflow.yml", folder / "one.yml")
        shutil.copyfile(ROOT / "fixtures/clean-workflow.yml", folder / "two.yaml")
        rc,s,rep = self.scan("actionlint",folder)
        self.assertEqual((rc.returncode,s["status"]),(0,"PASS"))
        self.assertEqual(rep["coverage"]["checked_items"],2)

    def test_mixed_workflow_directory_fails_closed(self):
        folder = self.t / "mixed"
        folder.mkdir()
        shutil.copyfile(ROOT / "fixtures/clean-workflow.yml", folder / "one.yml")
        (folder / "README.txt").write_text("not workflow")
        rc,s,rep = self.scan("actionlint",folder)
        self.assertEqual((rc.returncode,s["status"]),(2,"INCOMPLETE"))
        self.assertEqual(rep["coverage"]["unchecked_items"],["README.txt"])

    def test_mixed_shell_directory_fails_closed(self):
        folder = self.t / "mixed"
        folder.mkdir()
        shutil.copyfile(ROOT / "fixtures/clean.sh", folder / "clean.sh")
        (folder / "deploy.ps1").write_text('echo hi')
        rc,s,rep = self.scan("shellcheck",folder)
        self.assertEqual((rc.returncode,s["status"]),(2,"INCOMPLETE"))
        self.assertIn("deploy.ps1", rep["coverage"]["unchecked_items"])

    def test_zero_eligible_workflow_does_not_pass(self):
        folder = self.t / "none"
        folder.mkdir()
        (folder / "file.txt").write_text('none')
        rc,s,rep = self.scan("zizmor",folder)
        self.assertEqual((rc.returncode,s["status"]),(2,"INCOMPLETE"))
        self.assertEqual(rep["coverage"]["checked_items"],0)

    def test_original_native_stdout_is_preserved_with_hash(self):
        rc,s,rep = self.scan("actionlint",ROOT / "fixtures/invalid-workflow.yml")
        native=rep["native"]["native_reports"][0]
        self.assertEqual(hashlib.sha256(native["native_stdout"].encode()).hexdigest(), native["native_report_sha256"])
        self.assertTrue(native["native_stdout"].startswith("["))

    def test_final_verifier_accepts_clean_identical(self):
        input_path=ROOT / "fixtures/clean.sh"
        rc,s,rep=self.scan("shellcheck",input_path)
        result,proof=self.verify("shellcheck",input_path)
        self.assertEqual((result.returncode,proof["status"]),(0,"PASS"))
        self.assertEqual(proof["unchecked"],0)

    def test_final_verifier_preserves_findings(self):
        input_path=ROOT / "fixtures/risky-workflow.yml"
        self.scan("zizmor",input_path)
        result,proof=self.verify("zizmor",input_path)
        self.assertEqual((result.returncode,proof["status"]),(1,"FINDINGS"))

    def test_final_verifier_rejects_mutated_final_source(self):
        p=self.t / "final.sh"
        shutil.copyfile(ROOT / "fixtures/clean.sh",p)
        self.scan("shellcheck",p)
        p.write_text(p.read_text()+"echo changed\n")
        result,proof=self.verify("shellcheck",p)
        self.assertEqual((result.returncode,proof["code"]),(3,"STALE_SOURCE"))

    def test_final_verifier_rejects_tampered_report(self):
        input_path=ROOT / "fixtures/clean.sh"
        self.scan("shellcheck",input_path)
        p=self.t / "qa/tool-report.json"
        p.write_text(p.read_text().replace('"PASS"','"FINDINGS"'))
        result,proof=self.verify("shellcheck",input_path)
        self.assertEqual((result.returncode,proof["code"]),(3,"REPORT_TAMPERED"))

    def test_final_verifier_relocated_identical_directory(self):
        folder=self.t / "original"
        folder.mkdir()
        shutil.copyfile(ROOT / "fixtures/clean-workflow.yml",folder / "ci.yml")
        self.scan("actionlint",folder)
        other=self.t / "relocated"
        shutil.copytree(folder,other)
        result,proof=self.verify("actionlint",other)
        self.assertEqual((result.returncode,proof["status"]),(0,"PASS"))
        self.assertTrue(proof["relocated_identical_source"])

    def test_report_dir_reuse_is_blocked(self):
        self.scan("shellcheck",ROOT / "fixtures/clean.sh")
        rc,s,rep=self.scan("shellcheck",ROOT / "fixtures/clean.sh")
        self.assertEqual(rc.returncode,2)
        self.assertIn("OUTPUT_NOT_EMPTY",rc.stderr)

    def test_input_symlink_blocks(self):
        p=self.t / "linked.sh"
        p.symlink_to(ROOT / "fixtures/clean.sh")
        rc,s,rep=self.scan("shellcheck",p)
        self.assertEqual((rc.returncode,s["status"]),(2,"BLOCKED"))

    def test_versions_pinned_to_real_native_tools(self):
        pyz=ROOT / "assets/preflight-engine.pyz"
        for tool,version in (("actionlint","1.7.12"),("zizmor","1.30.1"),("shellcheck","0.11.0")):
            rc=cmd(pyz,"--tool",tool,"--version")
            self.assertEqual((rc.returncode,rc.stdout.strip()),(0,f"{tool} {version}"))

    def test_actionlint_mixed_clean_bad_directory_not_false_error(self):
        folder = self.t / "workflows"
        folder.mkdir()
        shutil.copyfile(ROOT / "fixtures/clean-workflow.yml",folder / "clean.yml")
        shutil.copyfile(ROOT / "fixtures/invalid-workflow.yml",folder / "bad.yml")
        rc,s,rep = self.scan("actionlint",folder)
        self.assertEqual((rc.returncode,s["status"]),(1,"FINDINGS"))
        self.assertGreaterEqual(len(rep["findings"]),2)

    def test_extensionless_bash_shebang_is_eligible(self):
        p = self.t / "run"
        p.write_text("#!/usr/bin/env bash\nset -e\nprintf '%s\\n' \"$HOME\"\n")
        rc,s,rep = self.scan("shellcheck",p)
        self.assertEqual((rc.returncode,s["status"]),(0,"PASS"))

    def test_extensionless_python_with_shell_comment_is_not_shell(self):
        p = self.t / "run"
        p.write_text("#!/usr/bin/env python3 # shell script?\nprint(42)\n")
        rc,s,rep = self.scan("shellcheck",p)
        self.assertEqual((rc.returncode,s["status"]),(2,"INCOMPLETE"))
        self.assertEqual(rep["coverage"]["checked_items"],0)

    def test_actionlint_does_not_execute_workflow_run_step(self):
        marker = self.t / "unexpected-marker"
        p = self.t / "ci.yml"
        p.write_text("name: Safe\non: [push]\npermissions: {contents: read}\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: touch " + str(marker) + "\n")
        rc,s,rep = self.scan("actionlint",p)
        self.assertEqual((rc.returncode,s["status"]),(0,"PASS"))
        self.assertFalse(marker.exists())

    def test_official_uploaded_archive_digests_are_embedded(self):
        manifest=json.loads((ROOT / "assets/upstream-manifest.json").read_text())["tools"]
        with zipfile.ZipFile(ROOT / "assets/preflight-engine.pyz") as z:
            for tool in ("actionlint","zizmor","shellcheck"):
                digest=hashlib.sha256(z.read(f"vendor/{tool}.tar.gz")).hexdigest()
                self.assertEqual(digest,manifest[tool]["sha256"])

    def test_licenses_and_source_disclosure_present(self):
        for name in ("ACTIONLINT-MIT.txt","ZIZMOR-MIT.txt","SHELLCHECK-GPL3.txt"):
            self.assertTrue((ROOT / "licenses" / name).is_file())
        self.assertIn("corresponding-source", (ROOT / "references/provenance-and-licensing.md").read_text())

if __name__ == "__main__":
    unittest.main()
