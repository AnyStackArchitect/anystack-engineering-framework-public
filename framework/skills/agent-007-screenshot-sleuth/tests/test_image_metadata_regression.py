import io
import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from PIL import Image
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from scan_package import scan_image,scan_text


def chunk(t,p):
    return struct.pack('>I',len(p))+t+p+struct.pack('>I',zlib.crc32(t+p)&0xffffffff)

class MetadataHardening(unittest.TestCase):
    def test_png_itxt_and_c2pa_are_detected_without_revealing_text(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'feature.png'
            Image.new('RGB',(8,8),'blue').save(p)
            b=p.read_bytes()
            pos=b.find(b'IEND')-4
            b=b[:pos]+chunk(b'iTXt',b'XML:com.adobe.xmp\0\0\0\0\0<OpenAI provenance>')+chunk(b'caBX',b'jumbf content credentials')+b[pos:]
            p.write_bytes(b)
            found=[];scan_image(p,'feature.png',found)
            kinds={x['kind'] for x in found}
            self.assertIn('image-ai-provenance',kinds)
            self.assertIn('image-provenance-container',kinds)
            self.assertTrue(all(x['value']=='[redacted]' for x in found))
    def test_jpeg_app1_and_webp_xmp(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.jpg'
            Image.new('RGB',(16,16),'white').save(p)
            b=p.read_bytes()
            app=b'Exif\0\0source=author'
            segment=b'\xff\xe1'+struct.pack('>H',len(app)+2)+app
            p.write_bytes(b[:2]+segment+b[2:])
            found=[];scan_image(p,p.name,found)
            self.assertIn('image-container-metadata',{x['kind'] for x in found})
            w=Path(d)/'a.webp'
            Image.new('RGB',(10,10),'white').save(w)
            b=w.read_bytes();extra=b'XMP '+struct.pack('<I',9)+b'GPStagxyz'+b'\x00'
            w.write_bytes(b[:4]+struct.pack('<I',struct.unpack('<I',b[4:8])[0]+len(extra))+b[8:]+extra)
            found=[];scan_image(w,w.name,found)
            self.assertIn('image-container-metadata',{x['kind'] for x in found})
    def test_version_context_is_review_not_silent_allowlist(self):
        findings=[]
        scan_text('Veeam VBR build 13.1.1.18 is documented.\nA server uses 10.1.2.3 on this network.\nPublic endpoint 8.8.8.8', 'article.md', findings)
        self.assertEqual([x['kind'] for x in findings].count('version-like-dotted-quad'),1)
        self.assertEqual([x['kind'] for x in findings].count('ip-address'),2)
        self.assertEqual([x['severity'] for x in findings if x['kind']=='ip-address'],['MEDIUM','HIGH'])
    def test_oversized_png_metadata_does_not_allocate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.png';p.write_bytes(b'\x89PNG\r\n\x1a\n'+struct.pack('>I',0xFFFFFFFF)+b'iTXt'+b'abcd')
            found=[];scan_image(p,p.name,found)
            self.assertIn('image-container-unreadable',{x['kind'] for x in found})

if __name__=='__main__':unittest.main()
