import io, json, os, sys, stat, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from safe_stage import Limits, SourceRejected, normalized_rel, stage
from normalize_findings import UntrustedReport, parse_native, sanitized_public_report


def mkzip(path,members):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in members:
            z.writestr(name,data)

class StageTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def stage(self,source,lim=Limits()): return stage(source,self.root/'staged',lim)
    def test_zip_success_and_inventory(self):
        source=self.root/'article.zip'
        mkzip(source,[('article.md',b'Architecture note'),('data/config.json',b'{"foo": "bar"}'),('photo.jpg',b'opaque')])
        out=self.stage(source)
        self.assertEqual(out['file_count'],3)
        self.assertEqual(out['eligible_count'],2)
        self.assertEqual(out['unsupported_count'],1)
        self.assertEqual((self.root/'staged'/'article.md').read_bytes(),b'Architecture note')
        self.assertFalse((self.root/'staged'/'photo.jpg').exists())
        self.assertRegex(out['inventory_sha256'],r'^[0-9a-f]{64}$')
    def test_nested_archive(self):
        mem=io.BytesIO()
        with zipfile.ZipFile(mem,'w') as z:z.writestr('secret.txt', 'REDACTED-FAKE-TEST-TOKEN')
        source=self.root/'z.zip'; mkzip(source,[('inside.zip',mem.getvalue())])
        out=self.stage(source)
        self.assertEqual(out['eligible_count'],1)
        self.assertEqual(out['entries'][0]['source'],'inside.zip!/secret.txt')
    def test_path_traversal(self):
        source=self.root/'evil.zip';mkzip(source,[('../outside.txt',b'a')])
        with self.assertRaises(SourceRejected): self.stage(source)
        self.assertFalse((self.root/'outside.txt').exists())
    def test_absolute_drive_and_backslash(self):
        for value in ('/etc/passwd','C:\\tmp\\x.txt','foo\\..\\bar.txt','foo//bar.txt'):
            with self.subTest(value=value):
                with self.assertRaises(SourceRejected): normalized_rel(value,Limits())
    def test_encrypted_flag(self):
        # Python zipfile refuses to create encrypted ZIPs; simulate a symlink instead.
        source=self.root/'symlink.zip'
        with zipfile.ZipFile(source,'w') as z:
            info=zipfile.ZipInfo('private.env');info.create_system=3
            info.external_attr=(stat.S_IFLNK|0o777)<<16
            z.writestr(info,'../outside')
        with self.assertRaises(SourceRejected): self.stage(source)
    def test_duplicate_colliding_path(self):
        source=self.root/'dup.zip';mkzip(source,[('a.TXT',b'one'),('a.txt',b'two')])
        with self.assertRaises(SourceRejected): self.stage(source)
    def test_file_budget(self):
        source=self.root/'many.zip';mkzip(source,[(f'f{i}.md',b'a') for i in range(5)])
        with self.assertRaises(SourceRejected): self.stage(source,Limits(max_files=4))
    def test_oversized(self):
        source=self.root/'large.zip';mkzip(source,[('b.txt',b'x'*1024)])
        with self.assertRaises(SourceRejected): self.stage(source,Limits(max_file_bytes=500))
    def test_zip_bomb(self):
        source=self.root/'bomb.zip';mkzip(source,[('b.txt',b'A'*700000)])
        with self.assertRaises(SourceRejected): self.stage(source,Limits(max_expansion_ratio=30))
    def test_missing_source(self):
        with self.assertRaises(SourceRejected): self.stage(self.root/'no.zip')
    def test_empty_zip(self):
        source=self.root/'empty.zip';mkzip(source,[])
        with self.assertRaises(SourceRejected): self.stage(source)
    def test_symlink_directory(self):
        src=self.root/'src';src.mkdir();(src/'note.md').write_text('hello')
        (src/'link.md').symlink_to(src/'note.md')
        with self.assertRaises(SourceRejected):self.stage(src)
    def test_directory_excludes_git_history(self):
        src=self.root/'src';src.mkdir();(src/'article.md').write_text('clean')
        (src/'.git').mkdir();(src/'.git'/'logs.md').write_text('historic')
        out=self.stage(src);self.assertEqual(out['file_count'],1)

class NormalizeTest(unittest.TestCase):
    @property
    def inv(self):return {'entries':[{'id':'f0001','kind':'text','stage_rel':'a.md'}]}
    def test_clean(self):
        r=parse_native('[]',self.inv,0)
        self.assertEqual(r['native_status'],'PASS')
    def test_known_bad_credential_cannot_escape(self):
        native=[{'RuleID':'generic-api-key','File':'a.md','StartLine':4,'Secret':'FAKE_PRIVATE_TOKEN_234567', 'Match':'token=FAKE_PRIVATE_TOKEN_234567','Fingerprint':'SECRET_VALUE_HERE'}]
        report=parse_native(json.dumps(native),self.inv,19)
        public=sanitized_public_report(report)
        self.assertEqual(report['native_status'],'FINDINGS')
        for forbidden in ['FAKE_PRIVATE_TOKEN_234567','SECRET_VALUE_HERE','token=']:
            self.assertNotIn(forbidden,public)
    def test_exit_disagrees(self):
        for code,data in [(0,'[{"RuleID":"x"}]'),(19,'[]'),(3,'[]')]:
            with self.subTest(code=code):
                with self.assertRaises(UntrustedReport):parse_native(data,self.inv,code)
    def test_malformed(self):
        for blob in ('null','{}','broken','[7]'):
            with self.subTest(blob=blob):
                with self.assertRaises(UntrustedReport):parse_native(blob,self.inv,19)
    def test_wrong_file(self):
        blob=json.dumps([{'RuleID':'aws-access-key','File':'../private.txt','StartLine':2}])
        with self.assertRaises(UntrustedReport):parse_native(blob,self.inv,19)
    def test_nasty_rule(self):
        blob=json.dumps([{'RuleID':'credential=HIDDEN_SECRET','File':'a.md','StartLine':2}])
        with self.assertRaises(UntrustedReport):parse_native(blob,self.inv,19)
    def test_duplicate_rule_on_same_line_gets_distinct_ids(self):
        tok='DUMMY_SYNTHETIC_TOKEN_DO_NOT_USE'
        bad=[{'RuleID':'github-pat','File':'a.md','StartLine':2,'Secret':tok},
             {'RuleID':'github-pat','File':'a.md','StartLine':2,'Secret':tok}]
        normalized=parse_native(json.dumps(bad),self.inv,19)
        self.assertEqual(normalized['finding_count'],2)
        self.assertEqual(len({f['id'] for f in normalized['findings']}),2)
        self.assertNotIn(tok,sanitized_public_report(normalized))
    def test_line_zero_rejected(self):
        blob=json.dumps([{'RuleID':'aws-access-key','File':'a.md','StartLine':0}])
        with self.assertRaises(UntrustedReport):parse_native(blob,self.inv,19)

if __name__=='__main__':unittest.main()

class NativeAbsolutePathTest(unittest.TestCase):
    def test_absolute_path_within_staged_root_allowed(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'a.md').write_text('hello')
            inv={'entries':[{'id':'f0001','kind':'text','stage_rel':'a.md'}]}
            blob=json.dumps([{'RuleID':'test-token','File':str(root/'a.md'),'StartLine':1, 'Secret':'fake-raw-token'}])
            output=parse_native(blob,inv,19,root)
            self.assertEqual(output['native_status'],'FINDINGS')
            self.assertNotIn('fake-raw-token',sanitized_public_report(output))
    def test_absolute_path_outside_staging_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            inv={'entries':[{'id':'f0001','kind':'text','stage_rel':'a.md'}]}
            blob=json.dumps([{'RuleID':'test-token','File':'/etc/passwd','StartLine':1}])
            with self.assertRaises(UntrustedReport):parse_native(blob,inv,19,root)

class EvidenceBindingTest(unittest.TestCase):
    def _fixture(self, root:Path):
        from safe_stage import hash_source,stage
        from run_scan import SCHEMA,RELEASE,EXPECTED_SHA
        src=root/'src';src.mkdir();(src/'article.md').write_text('This is a fixture')
        inventory=stage(src,root/'tmp')
        from run_scan import EXPECTED_BIN_SHA
        pin=EXPECTED_BIN_SHA
        data={'schema_version':SCHEMA,'engine':'Betterleaks','version':RELEASE,'status':'PASS',
          'reason_code':'NATIVE_COMPLETED','archive_sha256':EXPECTED_SHA,'binary_sha256':pin,
          'source_sha256':hash_source(src),'inventory':{k:inventory[k] for k in ('file_count','eligible_count','unsupported_count','kinds','inventory_sha256','git_history_excluded')},
          'finding_count':0,'findings':[]}
        report=root/'secret-scan.json';report.write_text(json.dumps(data))
        return src,report,data
    def test_fixture_source_hash_verifies_then_invalidates(self):
        from verify_scan import verify, VerificationFailure
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            src,report,data=self._fixture(root)
            self.assertEqual(verify(src,report,Path(__file__).resolve().parents[1])['status'],'PASS')
            (src/'article.md').write_text('Different content')
            with self.assertRaisesRegex(VerificationFailure,'changed'):
                verify(src,report,Path(__file__).resolve().parents[1])
    def test_malformed_metadata_rejected(self):
        from verify_scan import verify, VerificationFailure
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            src,report,data=self._fixture(root)
            data['finding_count']=2
            report.write_text(json.dumps(data))
            with self.assertRaises(VerificationFailure):verify(src,report,Path(__file__).resolve().parents[1])
    def test_zip_repack_invalidates_source_identity(self):
        from safe_stage import hash_source
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            for method,name in [(zipfile.ZIP_DEFLATED,'first.zip'),(zipfile.ZIP_STORED,'second.zip')]:
                with zipfile.ZipFile(root/name,'w',compression=method) as z:z.writestr('article.md','same content')
            self.assertNotEqual(hash_source(root/'first.zip'),hash_source(root/'second.zip'))
