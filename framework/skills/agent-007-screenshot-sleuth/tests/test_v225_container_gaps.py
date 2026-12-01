"""TEST_ONLY canaries for container coverage and raw REVIEW aggregation."""
import io,json,struct,subprocess,sys,tempfile,unittest,zlib
from pathlib import Path
from PIL import Image
S=Path(__file__).resolve().parents[1]/'scripts';sys.path.insert(0,str(S))
from scan_package import scan_image

def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
class ContainerCases(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
 def tearDown(self):self.tmp.cleanup()
 def image(self,ext='png'):
  p=self.root/('feature.'+ext);Image.new('RGB',(10,10),'white').save(p);return p
 def scan(self,p):
  f=[];scan_image(p,p.name,f);return f
 def test_unknown_private_png_is_review(self):
  p=self.image();b=p.read_bytes();i=b.find(b'IEND')-4;p.write_bytes(b[:i]+chunk(b'vpAg',b'TEST_ONLY hidden fixture')+b[i:]);f=self.scan(p)
  self.assertTrue(any(x['kind']=='image-container-coverage-unknown' for x in f));self.assertTrue(all(x['value']=='[redacted]' for x in f))
 def test_png_post_iend_trailer_is_review(self):
  p=self.image();p.write_bytes(p.read_bytes()+b'TEST_ONLY trailer');self.assertIn('image-container-trailing-data',{x['kind'] for x in self.scan(p)})
 def test_jpeg_trailer_is_review(self):
  p=self.image('jpg');p.write_bytes(p.read_bytes()+b'TEST_ONLY trailer');self.assertIn('image-container-trailing-data',{x['kind'] for x in self.scan(p)})
 def test_webp_trailer_is_review(self):
  p=self.image('webp');p.write_bytes(p.read_bytes()+b'TEST_ONLY trailer');self.assertIn('image-container-trailing-data',{x['kind'] for x in self.scan(p)})
 def test_compressed_png_metadata_inspected(self):
  p=self.image();b=p.read_bytes();i=b.find(b'IEND')-4;p.write_bytes(b[:i]+chunk(b'zTXt',b'comment\0\0'+zlib.compress(b'OpenAI TEST_ONLY content credentials'))+b[i:]);f=self.scan(p);self.assertIn('image-ai-provenance',{x['kind'] for x in f})
 def test_compressed_metadata_bomb_bounded(self):
  p=self.image();b=p.read_bytes();i=b.find(b'IEND')-4;p.write_bytes(b[:i]+chunk(b'zTXt',b'comment\0\0'+zlib.compress(b'x'*(1024*1024+1)))+b[i:]);self.assertTrue(self.scan(p))
 def test_corrupted_crc_reports_incomplete(self):
  p=self.image();b=bytearray(p.read_bytes());b[-1]^=255;p.write_bytes(b);self.assertIn('image-container-unreadable',{x['kind'] for x in self.scan(p)})
 def test_review_only_raw_scan_is_not_pass(self):
  p=self.root/'input';p.mkdir();(p/'article.md').write_text('Veeam VBR build 13.1.1.18 is documented.')
  out=self.root/'qa';r=subprocess.run([sys.executable,str(S/'scan_package.py'),str(p),'--out-dir',str(out)],capture_output=True,text=True,timeout=20)
  self.assertEqual(r.returncode,0,r.stderr);d=json.loads((out/'disclosure-scan-raw.json').read_text());self.assertEqual(d['raw_scan_status'],'REVIEW');self.assertGreater(d['review_findings'],0)
if __name__=='__main__':unittest.main()
