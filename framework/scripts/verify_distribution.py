#!/usr/bin/env python3
"""Read-only verification of this exact distribution; not a signature or release gate."""
import argparse, hashlib, json, sys
from pathlib import Path, PurePosixPath

def digest(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def verify(root):
    root=Path(root).resolve(); errors=[]
    m=json.loads((root/'MANIFEST.json').read_text(encoding='utf-8'))
    expected={x['path']:x for x in m['files']}
    optional={x['path']:x for x in m.get('optional_local_files',[])}
    if len(expected)!=len(m['files']): errors.append('Duplicate manifest paths')
    for p in list(expected)+list(optional):
        rel=PurePosixPath(p)
        if rel.is_absolute() or '..' in rel.parts or '\\' in p or ':' in p or p=='MANIFEST.json': errors.append('Unsafe manifest path'); return m,errors
    actual={}
    for p in root.rglob('*'):
        rel=p.relative_to(root).as_posix()
        if p.is_symlink(): errors.append('Symlink: '+rel);continue
        if p.is_file() and rel!='MANIFEST.json':actual[rel]=p
    for rel in sorted(set(expected)-set(actual)): errors.append('Missing: '+rel)
    for rel in sorted(set(actual)-set(expected)-set(optional)): errors.append('Unexpected: '+rel)
    for rel,p in actual.items():
        row=expected.get(rel,optional.get(rel))
        if row and (p.stat().st_size!=row['size'] or digest(p)!=row['sha256']): errors.append('Hash/size mismatch: '+rel)
    return m,errors

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);args=a.parse_args()
    try:
        manifest,errors=verify(args.root)
    except (OSError,ValueError,KeyError,TypeError) as e:
        print('FAIL: '+str(e),file=sys.stderr);sys.exit(1)
    if errors:
        print('\n'.join(errors));sys.exit(1)
    print(f"INTEGRITY PASS: {len(manifest['files'])} manifest files; {len(manifest['skills'])} skill directories. Not a trust signature or behavioral qualification.")
