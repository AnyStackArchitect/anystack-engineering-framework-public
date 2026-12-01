import hashlib, json, os, sys, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from bounded_zip import ReleaseZipRejected,unpack_release

class PackageSecurity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.dir=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def zip(self,name,members):
        zpath=self.dir/name
        with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for path,data in members:z.writestr(path,data)
        return zpath
    def test_clean(self):
        z=self.zip('clean.zip',[('article.md',b'hello'),('images/art.png',b'PNG')])
        self.assertEqual(unpack_release(z,self.dir/'work'),8)
        self.assertEqual((self.dir/'work/article.md').read_bytes(),b'hello')
    def test_zip_path_traversal(self):
        z=self.zip('evil.zip',[('../escape.md',b'secret')]);work=self.dir/'work';work.mkdir()
        with self.assertRaises(ReleaseZipRejected):unpack_release(z,work)
        self.assertFalse((self.dir/'escape.md').exists())
    def test_zip_absolute_path(self):
        z=self.zip('evil.zip',[('/etc/password',b'x')])
        with self.assertRaises(ReleaseZipRejected):unpack_release(z,self.dir/'work')
    def test_repeated_path(self):
        z=self.zip('dup.zip',[('a.txt',b'first'),('A.txt',b'second')])
        with self.assertRaises(ReleaseZipRejected):unpack_release(z,self.dir/'work')
    def test_member_limits(self):
        z=self.zip('limit.zip',[('one.txt',b'abcd'),('two.txt',b'efgh')])
        with self.assertRaises(ReleaseZipRejected):unpack_release(z,self.dir/'work',max_members=1)
    def test_large_compression_expansion(self):
        z=self.zip('bomb.zip',[('bomb.txt',b'0'*1000000)])
        with self.assertRaises(ReleaseZipRejected):unpack_release(z,self.dir/'work')
    def test_scanner_redacts_text_secrets(self):
        import scan_package
        found=[]
        fake='FAKE_PRIVATE_TOKEN_987654321';scan_package.scan_text('password='+fake,'article.md',found)
        self.assertTrue(found)
        self.assertNotIn(fake,json.dumps(found))
        self.assertEqual(found[0]['location'],'line 1')
    def test_scanner_directory_hash_changes(self):
        # Runtime CLI first-pass directory hashes are content-bound.
        import subprocess
        src=self.dir/'src';src.mkdir();(src/'a.md').write_text('clean')
        def call(ix):
            target=self.dir/f'out{ix}'
            subprocess.run([sys.executable,str(Path(__file__).parents[1]/'scripts'/'scan_package.py'),str(src),'--out-dir',str(target)],check=True,capture_output=True)
            return json.loads((target/'disclosure-scan-raw.json').read_text())['baseline']
        first=call(1)
        (src/'a.md').write_text('changed')
        second=call(2)
        self.assertNotEqual(first,second)
        self.assertTrue(first.startswith('directory-sha256:'))

if __name__=='__main__':unittest.main()

class DisclosureBinding(unittest.TestCase):
    def test_final_zip_binding_fails_stale(self):
        import csv,subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            target=root/'article.zip'
            with zipfile.ZipFile(target,'w') as z:z.writestr('article.md','Hello')
            qa=root/'qa';qa.mkdir()
            with (qa/'disclosure-findings.csv').open('w') as fp:
                fp.write('finding_id,severity,kind,file,location,disposition,notes\n')
            report={'schema_version':'1.0','baseline':hashlib.sha256(target.read_bytes()).hexdigest(), 'overall_status':'PASS','unresolved_high':0,'unresolved_medium':0,'files_scoped':1}
            (qa/'disclosure-scan.json').write_text(json.dumps(report))
            (qa/'disclosure-scan-report.md').write_text('Disclosure gate: PASS')
            checker=Path(__file__).parents[1]/'scripts'/'validate_disclosure_evidence.py'
            secret={'schema_version':'p2-secret-disclosure-v1','engine':'Betterleaks','version':'1.9.0','status':'PASS','reason_code':'NATIVE_COMPLETED',
               'source_sha256':report['baseline'],
               'archive_sha256':'f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7',
               'binary_sha256':'0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1',
               'inventory':{'file_count':1,'eligible_count':1,'unsupported_count':0,'inventory_sha256':'a'*64,'kinds':{'text':1}},
               'finding_count':0,'findings':[]}
            p2=root/'p2.json';p2.write_text(json.dumps(secret))
            base_cmd=[sys.executable,str(checker),str(qa),'--target',str(target),'--secret-scan-report',str(p2)]
            proc=subprocess.run(base_cmd,capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stdout)
            with zipfile.ZipFile(target,'a') as z:z.writestr('another.md','Material change')
            proc=subprocess.run(base_cmd,capture_output=True)
            self.assertNotEqual(proc.returncode,0)
            self.assertIn(b'does not match',proc.stdout)

    def test_scoped_file_count_cannot_understate_final_zip(self):
        import subprocess
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);target=root/'final.zip'
            with zipfile.ZipFile(target,'w') as z:
                z.writestr('article.md','Technical article')
                z.writestr('source-notes.md','Source notes')
            qa=root/'qa';qa.mkdir()
            (qa/'disclosure-findings.csv').write_text('finding_id,severity,kind,file,location,disposition,notes\n')
            report={'schema_version':'1.0','baseline':hashlib.sha256(target.read_bytes()).hexdigest(), 'overall_status':'PASS','unresolved_high':0,'unresolved_medium':0,'files_scoped':1}
            (qa/'disclosure-scan.json').write_text(json.dumps(report))
            (qa/'disclosure-scan-report.md').write_text('Disclosure gate: PASS')
            p2={'schema_version':'p2-secret-disclosure-v1','engine':'Betterleaks','version':'1.9.0','status':'PASS','reason_code':'NATIVE_COMPLETED','source_sha256':report['baseline'],'archive_sha256':'f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7','binary_sha256':'0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1','inventory':{'file_count':2,'eligible_count':2,'unsupported_count':0,'inventory_sha256':'a'*64,'kinds':{'text':2}},'finding_count':0,'findings':[]}
            native=root/'p2.json';native.write_text(json.dumps(p2))
            checker=Path(__file__).parents[1]/'scripts'/'validate_disclosure_evidence.py'
            cmd=[sys.executable,str(checker),str(qa),'--target',str(target),'--secret-scan-report',str(native)]
            bad=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(bad.returncode,0)
            self.assertIn('scoped-file count',bad.stdout)
            report['files_scoped']=2
            (qa/'disclosure-scan.json').write_text(json.dumps(report))
            good=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(good.returncode,0,good.stdout)
