#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, shutil, tempfile, zipfile
from pathlib import Path
from bounded_zip import unpack_release, ReleaseZipRejected
from image_container_metadata import records as metadata_records, ContainerError

TEXT_EXT = {'.txt','.md','.markdown','.html','.htm','.css','.js','.ts','.py','.ps1','.sh','.bash','.zsh','.yaml','.yml','.json','.xml','.csv','.ini','.conf','.cfg','.properties','.toml','.sql','.log','.svg','.env','.pem','.key','.tf','.tfvars','.hcl'}
OFFICE_EXT = {'.docx','.xlsx','.pptx'}
IMAGE_EXT = {'.jpg','.jpeg','.tif','.tiff','.png','.webp'}
ARCHIVE_EXT = {'.zip','.7z','.tar','.gz','.tgz','.bz2','.xz'}
DOC_IP_RANGES = ('192.0.2.', '198.51.100.', '203.0.113.')

PATTERNS = [
    ('private-key','HIGH', re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----')),
    ('aws-access-key','HIGH', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('github-token','HIGH', re.compile(r'\bgh[pousr]_[A-Za-z0-9_]{20,}\b')),
    ('bearer-token','HIGH', re.compile(r'(?i)\bAuthorization\s*:\s*Bearer\s+[A-Za-z0-9._~+\-/]+=*')),
    ('secret-assignment','HIGH', re.compile(r'(?i)\b(password|passwd|api[_-]?key|secret|token)\b\s*[:=]\s*["\']?([^\s"\']{8,})')),
    ('email','MEDIUM', re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')),
    ('windows-user-path','MEDIUM', re.compile(r'(?i)\b[A-Z]:\\Users\\[^\\\s]+')),
    ('unix-user-path','MEDIUM', re.compile(r'(?<![A-Za-z0-9_])/(?:home|Users)/[^/\s]+')),
    ('internal-domain','MEDIUM', re.compile(r'(?i)\b(?:https?://)?[A-Za-z0-9._-]+\.(?:local|corp|internal|lan)(?::\d+)?(?:/[^\s"\']*)?')),
    ('mac-address','MEDIUM', re.compile(r'(?i)\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b')),
    ('ipv4','REVIEW', re.compile(r'(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)')),
]

SCRATCH = re.compile(r'(?i)(?:^|[-_. ])(draft|backup|bak|old|tmp|temp|scratch|debug|internal|copy)(?:[-_. ]|$)')

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()

def add(findings, severity, kind, file, value, location=''):
    findings.append({'severity':severity,'kind':kind,'file':file,'location':location,'value':'[redacted]','disposition':'UNREVIEWED'})

def scan_text(text, rel, findings):
    for kind, sev, rx in PATTERNS:
        for m in rx.finditer(text):
            val=m.group(0)
            if kind=='ipv4':
                parts=val.split('.')
                if any(int(x)>255 for x in parts): continue
                if val.startswith(DOC_IP_RANGES): continue
                if val.startswith('127.'): continue
                if val.startswith('10.') or val.startswith('192.168.') or (val.startswith('172.') and 16 <= int(parts[1]) <= 31):
                    sev2='MEDIUM'
                else:
                    sev2='HIGH'
                line_no=text.count(chr(10),0,m.start())+1
                line_start=text.rfind(chr(10),0,m.start())+1
                line_end=text.find(chr(10),m.end())
                if line_end==-1: line_end=len(text)
                context=text[line_start:line_end]
                # A dotted product build can resemble an IPv4 address. Do not
                # silently ignore it or lower a true IP without strong context.
                if re.search(r'(?i)\b(?:veeam|vbr|build|version|release)\b.{0,55}\b'+re.escape(val)+r'\b',context):
                    add(findings,'REVIEW','version-like-dotted-quad',rel,val,f'line {line_no}')
                else:
                    add(findings, sev2, 'ip-address', rel, val, f'line {line_no}')
            else:
                add(findings, sev, kind, rel, val, f"line {text.count(chr(10),0,m.start())+1}")

def scan_office(path, rel, findings):
    try:
        with zipfile.ZipFile(path) as z:
            infos=z.infolist()
            if len(infos)>5000 or sum(i.file_size for i in infos)>128*1024*1024:
                add(findings,'HIGH','oversized-office-archive',rel,'[redacted]');return
            for n in z.namelist():
                if n.lower().endswith(('.xml','.rels','.txt')):
                    info=z.getinfo(n)
                    if info.file_size>12*1024*1024:
                        add(findings,'HIGH','oversized-office-member',rel,n);continue
                    data=z.read(n).decode('utf-8','replace')
                    scan_text(data, f'{rel}!{n}', findings)
                if n == 'docProps/core.xml':
                    if z.getinfo(n).file_size>12*1024*1024:
                        add(findings,'HIGH','oversized-office-metadata',rel,'[redacted]');continue
                    data=z.read(n).decode('utf-8','replace')
                    for tag in ('creator','lastModifiedBy','title','subject','keywords'):
                        for m in re.finditer(rf'<[^>]*{tag}[^>]*>(.*?)</[^>]+>', data, re.I|re.S):
                            v=re.sub(r'<[^>]+>','',m.group(1)).strip()
                            if v: add(findings,'MEDIUM','office-metadata',rel,f'{tag}={v}',n)
    except Exception as e:
        add(findings,'MEDIUM','unreadable-office',rel,str(e))

def scan_image(path, rel, findings):
    try:
        for kind,severity,location in metadata_records(path):
            add(findings,severity,kind,rel,'[metadata record]',location)
    except (ContainerError, OSError) as exc:
        add(findings,'HIGH','image-container-unreadable',rel,str(exc))
    try:
        from PIL import Image
        with Image.open(path) as im:
            exif=im.getexif()
            if not exif: return
            gps = exif.get(34853)
            if gps: add(findings,'HIGH','exif-gps',rel,str(gps))
            for tag, name in ((315,'artist'),(270,'description'),(305,'software'),(42032,'owner')):
                v=exif.get(tag)
                if v: add(findings,'MEDIUM','image-metadata',rel,f'{name}={v}')
    except Exception:
        add(findings,'HIGH','unreadable-image',rel,'[redacted]')

def scan_pdf(path, rel, findings):
    try:
        from pypdf import PdfReader
        r=PdfReader(str(path))
        md=r.metadata or {}
        for k,v in md.items():
            if v and str(v).strip(): add(findings,'MEDIUM','pdf-metadata',rel,f'{k}={v}')
    except Exception:
        add(findings,'HIGH','unreadable-pdf',rel,'[redacted]')

def scan_tree(root, findings):
    files=[]
    for p in root.rglob('*'):
        if len(files)>=5000:
            add(findings,'HIGH','package-file-count-exceeded','[release-package]','[redacted]');break
        if p.is_symlink():
            add(findings,'HIGH','symlink-member',str(p.relative_to(root)),'[redacted]'); continue
        if not p.is_file(): continue
        rel=str(p.relative_to(root))
        files.append(rel)
        if SCRATCH.search(p.name): add(findings,'MEDIUM','scratch-or-draft-file',rel,p.name)
        if p.suffix.lower() in ARCHIVE_EXT: add(findings,'MEDIUM','nested-archive',rel,p.name)
        if p.suffix.lower() in TEXT_EXT or p.name.lower() in {'.env','dockerfile','makefile'}:
            if p.stat().st_size>12*1024*1024:
                add(findings,'HIGH','oversized-text',rel,'[redacted]');continue
            try: scan_text(p.read_text(encoding='utf-8',errors='replace'), rel, findings)
            except Exception as e: add(findings,'MEDIUM','unreadable-text',rel,str(e))
        elif p.suffix.lower() in OFFICE_EXT: scan_office(p,rel,findings)
        elif p.suffix.lower() in IMAGE_EXT: scan_image(p,rel,findings)
        elif p.suffix.lower()=='.pdf': scan_pdf(p,rel,findings)
        elif p.suffix.lower() not in ARCHIVE_EXT:
            add(findings,'MEDIUM','unreviewed-file-type',rel,p.suffix or '[extensionless]')
    return files

def main():
    ap=argparse.ArgumentParser(description='First-pass disclosure scan for a public release directory or ZIP.')
    ap.add_argument('target')
    ap.add_argument('--out-dir',required=True)
    ap.add_argument('--sensitive-term',action='append',default=[])
    args=ap.parse_args()
    target=Path(args.target).resolve(); out=Path(args.out_dir).resolve(); out.mkdir(parents=True,exist_ok=True)
    findings=[]; tmp=None
    if target.is_file() and target.suffix.lower()=='.zip':
        baseline=sha256(target); tmp=Path(tempfile.mkdtemp(prefix='disclosure-'))
        try:
            unpack_release(target,tmp)
            root=tmp
            files=scan_tree(root,findings)
        except Exception as e:
            files=[]; add(findings,'HIGH','unreadable-package',target.name,str(e))
    elif target.is_dir():
        hh=hashlib.sha256()
        for f in sorted(target.rglob('*')):
            if f.is_symlink():
                hh.update(f.relative_to(target).as_posix().encode()+b':SYMLINK')
            elif f.is_file():
                hh.update(f.relative_to(target).as_posix().encode()+b':'+sha256(f).encode())
        baseline='directory-sha256:' + hh.hexdigest()
        root=target; files=scan_tree(root,findings)
    else:
        raise SystemExit('Target must be a directory or .zip file')
    for term in args.sensitive_term:
        if not term: continue
        rx=re.compile(re.escape(term), re.I)
        for rel in files:
            p=root/rel
            if p.suffix.lower() in TEXT_EXT:
                try:
                    for m in rx.finditer(p.read_text(encoding='utf-8',errors='replace')):
                        add(findings,'HIGH','user-sensitive-term',rel,m.group(0))
                except Exception: pass
    high=sum(1 for f in findings if f['severity']=='HIGH')
    med=sum(1 for f in findings if f['severity']=='MEDIUM')
    review=sum(1 for f in findings if f['severity']=='REVIEW')
    status='FAIL' if high else ('REVIEW' if med or review else 'PASS')
    fields=['severity','kind','file','location','value','disposition']
    with open(out/'disclosure-findings-raw.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(findings)
    payload={'schema_version':'1.0','baseline':baseline,'target':target.name,'files_scoped':len(files),'raw_scan_status':status,'high_findings':high,'medium_findings':med,'review_findings':review,'coverage_status':'REVIEW_REQUIRED' if findings else 'SCANNED_SUPPORTED_SURFACES','findings':findings}
    (out/'disclosure-scan-raw.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    lines=['# Raw disclosure scan','',f'- Target: `{target.name}`',f'- Baseline: `{baseline}`',f'- Files scoped: {len(files)}',f'- Raw status: **{status}**',f'- High findings: {high}',f'- Medium findings: {med}','', 'This is a deterministic first pass. Human/visual review and disposition are still required.']
    (out/'disclosure-scan-raw.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'status':status,'files':len(files),'high':high,'medium':med,'out_dir':str(out)}))
    if tmp: shutil.rmtree(tmp,ignore_errors=True)
    raise SystemExit(2 if high else 0)

if __name__=='__main__': main()
