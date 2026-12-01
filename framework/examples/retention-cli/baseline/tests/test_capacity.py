import subprocess, sys, unittest
from capacity import capacity

class CapacityTests(unittest.TestCase):
    def test_known_answer(self): self.assertEqual(capacity(10,7),70)
    def test_minimum(self): self.assertEqual(capacity(1,1),1)
    def test_default_cli(self):
        p=subprocess.run([sys.executable,'-B','capacity.py','10','7'],capture_output=True,text=True)
        self.assertEqual((p.returncode,p.stdout.strip()),(0,'70 GiB'))
    def test_invalid_days(self):
        p=subprocess.run([sys.executable,'-B','capacity.py','10','0'],capture_output=True,text=True)
        self.assertEqual(p.returncode,2);self.assertEqual(p.stdout,'')
if __name__=='__main__':unittest.main()
