"""Real engine acceptance tests, not stubbed SlopVac or Vale checks."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / 'scripts' / 'run_gate.py'
SPEC = importlib.util.spec_from_file_location('offline_runtime', SKILL / 'scripts' / 'offline_runtime.py')
assert SPEC and SPEC.loader
runtime = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runtime)


class RealOfflineRuntimeTests(unittest.TestCase):
    def run_lint(self, content: str) -> tuple[subprocess.CompletedProcess[str], dict, dict, str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'article.md'
            source.write_text(content, encoding='utf-8')
            # Deliberately shadow the module in CWD; pinned -I entry must ignore it.
            shadow = root / 'slopvac'
            shadow.mkdir()
            (shadow / '__init__.py').write_text('raise RuntimeError("shadowed")\n')
            (shadow / 'cli.py').write_text('raise RuntimeError("shadowed")\n')
            digest_before = runtime.sha256_file(source)
            out = root / 'reports'
            environ = dict(os.environ)
            # Prove the script does not need any installer or network connection.
            environ.update({
                'PATH': '/usr/bin:/bin',
                'PIP_NO_INDEX': '1',
                'UV_OFFLINE': '1',
                'PYTHONNOUSERSITE': '1',
            })
            res = subprocess.run(
                [sys.executable, str(SCRIPT), '--profile', 'normal', '--no-uvx',
                 '--report-dir', str(out), str(source)],
                env=environ, cwd=root, text=True, capture_output=True, timeout=60,
            )
            summary = json.loads((out / 'gate-summary.json').read_text('utf8'))
            upstream = json.loads((out / 'slopvac-report.json').read_text('utf8'))
            digest_after = runtime.sha256_file(source)
            self.assertEqual(digest_before, digest_after)
            return res, summary, upstream, res.stderr

    def test_known_bad_sample_triggers_actual_upstream_rule(self) -> None:
        process, summary, report, stderr = self.run_lint(
            'As an AI, I hope this helps. This section would contain the data.\n'
        )
        self.assertEqual((process.returncode, summary['status']), (1, 'FINDINGS'), stderr)
        self.assertEqual(summary['slopvac_command_source'], 'bundled-offline')
        self.assertEqual(summary['slopvac_version'], 'slopvac, version 2.11.0')
        self.assertEqual(summary['vale_version'], 'vale version 3.24.0')
        self.assertTrue(summary['bundle_integrity_verified'])
        self.assertEqual(summary['vale_archive_origin'], 'operator-provisioned')
        self.assertEqual(summary['python_selection'], 'compatible-host')
        self.assertEqual(summary['checked_documents'], 1)
        self.assertEqual(summary['unchecked_entries'], 0)
        self.assertEqual(report['version'], '2.11.0')
        self.assertTrue(any(item['rule_id'] == 'ai-residue.chat-leakage'
                            for item in report['documents'][0]['findings']))

    def test_clean_sample_can_pass_selected_enforced_gate(self) -> None:
        process, summary, report, stderr = self.run_lint(
            'The backup completed. Verify the restore point.\n'
        )
        self.assertEqual((process.returncode, summary['status']), (0, 'PASS'), stderr)
        self.assertTrue(report['summary']['passed'])
        self.assertEqual(summary['unchecked_entries'], 0)
        self.assertTrue(summary['vale_compatible'])

    def test_documented_entry_points_leave_no_bytecode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            installed = root / SKILL.name
            shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            source = root / 'article.md'
            source.write_text('The backup completed. Verify the restore point.\n', encoding='utf-8')
            env = dict(os.environ)
            env.pop('PYTHONDONTWRITEBYTECODE', None)
            env.pop('PYTHONPYCACHEPREFIX', None)
            scripts = installed / 'scripts'
            calls = (
                [str(scripts / 'preflight_runtime.py'), '--out', str(root / 'preflight.json')],
                [str(scripts / 'run_gate.py'), '--profile', 'normal', '--no-uvx',
                 '--report-dir', str(root / 'reports'), str(source)],
                ['-I', '-S', str(scripts / 'offline_entry.py'), '--version'],
            )
            for call in calls:
                with self.subTest(call=call[0]):
                    result = subprocess.run(
                        [sys.executable, *call], cwd=installed, env=env,
                        text=True, capture_output=True, timeout=60,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(list(installed.rglob('*.pyc')), [])

    def test_detects_tampered_offline_asset(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'src').mkdir()
            (root / 'vendor-py313').mkdir()
            (root / 'src' / 'test.py').write_text('a=1\n')
            (root / 'vendor-py313' / 'test.py').write_text('b=2\n')
            (root / 'vale.tar.gz').write_bytes(b'valid-test-input')
            manifest = {
                'files': {'vale.tar.gz': runtime.sha256_file(root / 'vale.tar.gz')},
                'trees': {
                    'src': runtime.sha256_tree(root / 'src'),
                    'vendor-py313': runtime.sha256_tree(root / 'vendor-py313'),
                },
            }
            (root / 'offline-manifest.json').write_text(json.dumps(manifest))
            runtime.verify_assets(root)
            (root / 'vale.tar.gz').write_bytes(b'changed')
            with self.assertRaises(runtime.OfflineRuntimeError):
                runtime.verify_assets(root)


if __name__ == '__main__':
    unittest.main()
