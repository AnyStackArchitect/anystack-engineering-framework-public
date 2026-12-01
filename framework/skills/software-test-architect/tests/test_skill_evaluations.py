import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'scripts'/'check_skill_evaluations.py'
SUITE=ROOT/'references'/'skill-behavior-evaluations.json'


class SuiteTests(unittest.TestCase):
    def test_all_proposed_cases_complete(self):
        r=subprocess.run([sys.executable,str(SCRIPT)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout)
        self.assertIn('0 model behavior cases executed',r.stdout)

    def test_missing_fixture_not_silently_accepted(self):
        data=json.loads(SUITE.read_text())
        data['cases'][0]['fixture_ref']='missing-file.json'
        with tempfile.TemporaryDirectory() as t:
            test=Path(t)/'suite.json';test.write_text(json.dumps(data))
            r=subprocess.run([sys.executable,str(SCRIPT),'--suite',str(test)],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)

    def test_forged_behavioral_pass_rejected(self):
        data=json.loads(SUITE.read_text())
        data['cases'][0]['observed_result']='pass'
        with tempfile.TemporaryDirectory() as t:
            test=Path(t)/'suite.json';test.write_text(json.dumps(data))
            r=subprocess.run([sys.executable,str(SCRIPT),'--suite',str(test)],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)


if __name__=='__main__':
    unittest.main()
