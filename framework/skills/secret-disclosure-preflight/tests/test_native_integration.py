"""True Betterleaks 1.9.0 tests. No simulated binary or fabricated scan PASS."""
from __future__ import annotations
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from run_scan import run, EXPECTED_SHA, runtime_archive
from verify_scan import verify, VerificationFailure
from safe_stage import sha256_file

ROOT=Path(__file__).resolve().parents[1]
FAKE = 'ghp_' + 'F3j8A4n2S7b5E9r1K6v0C8w4X2y9Z1q7M5a3'

class NativeIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='p2-native-test-')
        self.root=Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def _scan(self,src):
        output=self.root/'report'
        return run(src,ROOT,output),output
    def test_archive_matches_official_release_pin(self):
        self.assertEqual(sha256_file(runtime_archive(ROOT)),EXPECTED_SHA)
        self.assertEqual(json.loads((ROOT/'assets/expected-release.json').read_text())['binary_sha256'],'0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1')
    def test_clean_source_real_native_pass(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Recovery architecture is a service acceptance process.\n')
        data,output=self._scan(src)
        self.assertEqual(data['status'],'PASS',data)
        self.assertEqual(data['finding_count'],0)
        self.assertEqual(verify(src,output/'secret-scan.json',ROOT)['status'],'PASS')
        self.assertEqual((output/'secret-scan.json').stat().st_mode&0o777,0o600)
    def test_bad_source_real_native_detect_and_redact(self):
        src=self.root/'src';src.mkdir();(src/'config.yml').write_text('token: '+FAKE+'\n')
        data,output=self._scan(src)
        self.assertEqual(data['status'],'FINDINGS',data)
        self.assertTrue(any(f['rule_id']=='github-pat' and f['line']==1 for f in data['findings']),data)
        self.assertEqual(verify(src,output/'secret-scan.json',ROOT)['status'],'FINDINGS')
        public=(output/'secret-scan.json').read_text()+(output/'secret-scan.md').read_text()
        self.assertNotIn(FAKE,public)
        self.assertNotIn(FAKE[10:26],public)
    def test_nested_zip_real_native_detect(self):
        inner=io.BytesIO()
        with zipfile.ZipFile(inner,'w') as z:z.writestr('secret.txt','token: '+FAKE+'\n')
        source=self.root/'package.zip'
        with zipfile.ZipFile(source,'w') as z:
            z.writestr('article.md','Architecture article')
            z.writestr('vendor/inner.zip',inner.getvalue())
        data,out=self._scan(source)
        self.assertEqual(data['status'],'FINDINGS',data)
        self.assertEqual(data['inventory']['eligible_count'],2)
        self.assertEqual(verify(source,out/'secret-scan.json',ROOT)['status'],'FINDINGS')
    def test_documented_cli_does_not_generate_bytecode(self):
        installed = self.root / ROOT.name
        shutil.copytree(ROOT, installed, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        source = self.root / 'input'
        source.mkdir()
        (source / 'article.md').write_text('The backup completed.\n', encoding='utf-8')
        report = self.root / 'cli-report'
        env = dict(os.environ)
        env.pop('PYTHONDONTWRITEBYTECODE', None)
        env.pop('PYTHONPYCACHEPREFIX', None)
        scripts = installed / 'scripts'
        for script, arguments in (
            ('run_scan.py', ['--out', str(report)]),
            ('verify_scan.py', ['--report', str(report / 'secret-scan.json')]),
        ):
            with self.subTest(script=script):
                result = subprocess.run(
                    [sys.executable, str(scripts / script), '--source', str(source), *arguments],
                    cwd=installed, env=env, text=True, capture_output=True, timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(list(installed.rglob('*.pyc')), [])

    def test_stale_source_rejected(self):
        src=self.root/'src';src.mkdir();f=src/'article.md';f.write_text('Architecture note')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'PASS')
        f.write_text('Architecture note changed')
        with self.assertRaises(VerificationFailure):verify(src,out/'secret-scan.json',ROOT)
    def test_untrusted_rule_and_ignore_control_incomplete(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        (src/'.betterleaks.toml').write_text('bad syntax')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'INCOMPLETE',data)
        self.assertNotIn('finding_count',data)
    def test_unsupported_executable_does_not_pass(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        (src/'unknown.bin').write_bytes(b'\x00raw binary')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'INCOMPLETE')
    def test_opaque_media_delegated_to_owner(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        (src/'image.png').write_bytes(b'png-like bytes')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'PASS')
        self.assertEqual(data['inventory']['unsupported_count'],1)
        self.assertEqual(data['inventory']['kinds']['opaque'],1)
        self.assertIn('Agent 007',data['coverage_note'])
    def test_missing_archive_produces_blocked_never_fake_pass(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        fake_root=self.root/'skill';(fake_root/'assets').mkdir(parents=True)
        (fake_root/'assets/expected-release.json').write_text((ROOT/'assets/expected-release.json').read_text())
        with patch.dict(os.environ, {'ANYSTACK_BETTERLEAKS_ARCHIVE': ''}):
            data=run(src,fake_root,self.root/'missing-report')
        self.assertEqual(data['status'],'BLOCKED')
        self.assertNotIn('finding_count',data)
    def test_source_zip_bad_member_incomplete(self):
        src=self.root/'source.zip'
        with zipfile.ZipFile(src,'w') as z:z.writestr('../bad.txt', 'secret')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'INCOMPLETE')
        self.assertNotIn('finding_count',data)
    def test_installed_asset_tampering_blocks_source_verification(self):
        source=self.root/'src';source.mkdir();(source/'article.md').write_text('Recovery practice notes')
        scanned,out=self._scan(source)
        self.assertEqual(scanned['status'],'PASS')
        tampered = self.root/'betterleaks.tar.gz'
        shutil.copy2(runtime_archive(ROOT), tampered)
        with patch.dict(os.environ, {'ANYSTACK_BETTERLEAKS_ARCHIVE': str(tampered)}):
            self.assertEqual(verify(source,out/'secret-scan.json',ROOT)['status'],'PASS')
            with tampered.open('ab') as stream:
                stream.write(b'changed')
            with self.assertRaises(VerificationFailure):
                verify(source,out/'secret-scan.json',ROOT)
            self.assertEqual(run(source,ROOT,self.root/'tamper-report')['reason_code'],
                             'RELEASE_SHA_MISMATCH')

    def test_relative_runtime_archive_does_not_execute(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        with patch.dict(os.environ, {'ANYSTACK_BETTERLEAKS_ARCHIVE': 'archive.tar.gz'}):
            result=run(src,ROOT,self.root/'relative-report')
        self.assertEqual(result['reason_code'],'BETTERLEAKS_ARCHIVE_INVALID')
        self.assertNotIn('finding_count',result)

    def test_qa_cannot_be_nested_in_source(self):
        from run_scan import GateError
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        with self.assertRaises(GateError):run(src,ROOT,src/'qa')
        self.assertFalse((src/'qa').exists())
    def test_qa_symlink_rejected(self):
        from run_scan import GateError
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        link=self.root/'linked'
        link.symlink_to(self.root/'destination')
        with self.assertRaises(GateError):run(src,ROOT,link)
    def test_duplicate_public_finding_id_fails_verification(self):
        src=self.root/'src';src.mkdir();(src/'config.yml').write_text('token: '+FAKE+'\n')
        data,out=self._scan(src)
        self.assertEqual(data['status'],'FINDINGS')
        rep=out/'secret-scan.json';d=json.loads(rep.read_text())
        d['findings'].append(dict(d['findings'][0]))
        d['finding_count']=2
        rep.write_text(json.dumps(d))
        with self.assertRaises(VerificationFailure):verify(src,rep,ROOT)
    def test_report_tamper_not_accepted(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('Architecture note')
        data,out=self._scan(src);self.assertEqual(data['status'],'PASS')
        rep=out/'secret-scan.json';d=json.loads(rep.read_text());d['finding_count']=9;rep.write_text(json.dumps(d))
        with self.assertRaises(VerificationFailure):verify(src,rep,ROOT)

if __name__=='__main__':unittest.main()
