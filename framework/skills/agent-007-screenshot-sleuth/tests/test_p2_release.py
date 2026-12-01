"""Agent 007 validator P2 contract tests (simulated report *shapes*, not upstream run)."""
from __future__ import annotations
import csv,hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validate_disclosure_evidence import check_secret_evidence,main as validate_main
from validate_disclosure_evidence import P2_ARCHIVE_SHA,P2_BINARY_SHA

class SecretReleaseEvidence(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.target=self.root/'final.zip'
        with zipfile.ZipFile(self.target,'w') as z:z.writestr('article.md','A technical article')
        self.sha=hashlib.sha256(self.target.read_bytes()).hexdigest()
        self.report=self.root/'secret-scan.json'
        self.base={
          'schema_version':'p2-secret-disclosure-v1','engine':'Betterleaks','version':'1.9.0',
          'status':'PASS','reason_code':'NATIVE_COMPLETED','source_sha256':self.sha,
          'archive_sha256':P2_ARCHIVE_SHA,'binary_sha256':P2_BINARY_SHA,
          'inventory':{'file_count':1,'eligible_count':1,'unsupported_count':0,'inventory_sha256':'0'*64,'kinds':{'text':1}},
          'finding_count':0,'findings':[]}
    def tearDown(self):self.tmp.cleanup()
    def check(self,obj=None,disp=None):
        self.report.write_text(json.dumps(obj or self.base))
        failures=[]
        check_secret_evidence(self.report,self.sha,disp,failures)
        return failures
    def test_p2_pass(self):self.assertFalse(self.check())
    def test_p2_stale_sha(self):
        o=dict(self.base,source_sha256='1'*64)
        self.assertTrue(any('exact final ZIP' in f for f in self.check(o)))
    def test_missing_p2_and_blocked(self):
        failures=[];check_secret_evidence(self.root/'missing',self.sha,None,failures)
        self.assertTrue(failures)
        o=dict(self.base,status='BLOCKED',reason_code='UNEXECUTED')
        self.assertTrue(self.check(o))
    def test_p2_finding_requires_human_disposition(self):
        f={'id':'a'*20,'rule_id':'github-pat','file_id':'f0001','line':1,'severity':'REVIEW'}
        o=dict(self.base,status='FINDINGS',finding_count=1,findings=[f])
        self.assertTrue(any('human disposition' in q for q in self.check(o)))
        ledger=self.root/'dispositions.csv'
        with ledger.open('w',newline='') as fp:
            writer=csv.DictWriter(fp,fieldnames=['finding_id','disposition','reason','reviewer']);writer.writeheader()
            writer.writerow({'finding_id':f['id'],'disposition':'INTENTIONAL_SAFE','reason':'Documentation-only fake test credential verified as non-live','reviewer':'Independent reviewer'})
        self.assertEqual(self.check(o,ledger),[])
        ledger.write_text('finding_id,disposition,reason,reviewer\n')
        self.assertTrue(self.check(o,ledger))
    def test_native_match_cannot_reappear_in_normalized(self):
        f={'id':'a'*20,'rule_id':'github-pat','file_id':'f0001','line':1,'severity':'REVIEW','Secret':'bad'}
        o=dict(self.base,status='FINDINGS',finding_count=1,findings=[f])
        self.assertTrue(any('unsupported' in x for x in self.check(o)))
    def test_count_and_pin_tampering(self):
        for changes in ({'finding_count':5},{'archive_sha256':'x'*64},{'binary_sha256':'0'*64},{'status':'FINDINGS'}):
            with self.subTest(changes=changes):self.assertTrue(self.check(dict(self.base,**changes)))
    def test_unscannable_inventory_never_pass(self):
        o=dict(self.base, inventory=dict(self.base['inventory'],file_count=2,unsupported_count=1,kinds={'text':1,'tool-control':1}))
        self.assertTrue(self.check(o))

if __name__=='__main__':unittest.main()
