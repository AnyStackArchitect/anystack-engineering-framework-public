"""Regression tests for separately provisioned runtimes."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import offline_runtime as runtime


class ProvisionedRuntimeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skill = self.root / 'skill'
        self.skill.mkdir()
        self.archive = self.root / 'vale.tar.gz'
        self.archive.write_bytes(b'verified test archive bytes')
        self.digest = runtime.sha256_file(self.archive)

    def archive_for(self, path):
        return runtime.vale_archive(
            self.skill, {'ANYSTACK_VALE_ARCHIVE': str(path)}, self.digest)

    def test_unsupported_python_has_no_download_fallback(self):
        with patch('offline_runtime.sys.version_info', (3, 12, 14)):
            with self.assertRaisesRegex(runtime.OfflineRuntimeError, 'no network fallback'):
                runtime.select_python()

    def test_free_threaded_python_cannot_load_gil_enabled_vendor(self):
        with patch('offline_runtime.sys.version_info', (3, 13, 16)), patch(
                'offline_runtime.sysconfig.get_config_var', return_value=1):
            with self.assertRaisesRegex(runtime.OfflineRuntimeError, 'GIL-enabled'):
                runtime.select_python()

    def test_exact_external_archive_is_accepted(self):
        self.assertEqual(self.archive_for(self.archive), self.archive)

    def test_changed_archive_fails_before_extraction(self):
        self.archive.write_bytes(b'changed')
        with self.assertRaisesRegex(runtime.OfflineRuntimeError, 'SHA-256'):
            self.archive_for(self.archive)

    def test_relative_archive_is_rejected(self):
        with self.assertRaisesRegex(runtime.OfflineRuntimeError, 'absolute path'):
            self.archive_for('vale.tar.gz')

    def test_in_skill_archive_is_rejected(self):
        path = self.skill / 'vale.tar.gz'
        path.write_bytes(self.archive.read_bytes())
        with self.assertRaisesRegex(runtime.OfflineRuntimeError, 'outside the skill'):
            self.archive_for(path)
