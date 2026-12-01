import sys
import json
import tempfile
import os
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from preflight_runtime import assess

ROOT=Path(__file__).resolve().parents[1]

class RuntimePreflightTests(unittest.TestCase):
 def test_real_runtime_probe(self):
  r=assess(ROOT)
  self.assertEqual(r['status'],'READY',r)
  self.assertEqual(r['slopvac_gate_status'],'NOT_EXECUTED')
  self.assertFalse(r['network_required'])
 def test_missing_bundle_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   r=assess(Path(d))
   self.assertEqual(r['status'],'BLOCKED_RUNTIME')
 def test_unsupported_arch_blocks(self):
  with patch('offline_runtime.platform.machine',return_value='arm64'):
   self.assertEqual(assess(ROOT)['status'],'BLOCKED_RUNTIME')
 def test_python312_launcher_blocks_without_provisioned_cpython313(self):
  with patch('offline_runtime.sys.version_info',(3,12,1)):
   r=assess(ROOT)
   self.assertEqual(r['status'],'BLOCKED_RUNTIME')
   self.assertIn('CPython 3.13',r['detail'])
 def test_missing_vale_archive_blocks(self):
  with patch.dict(os.environ, {'ANYSTACK_VALE_ARCHIVE': ''}):
   r=assess(ROOT)
  self.assertEqual(r['status'],'BLOCKED_RUNTIME')
  self.assertIn('ANYSTACK_VALE_ARCHIVE',r['detail'])
if __name__=='__main__':unittest.main()
