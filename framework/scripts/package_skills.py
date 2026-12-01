#!/usr/bin/env python3
"""Generate one native skill.zip per skill from a verified distribution; no upload/install."""
import argparse, sys, zipfile
from pathlib import Path
# Do not create an unmanifested bytecode cache in the source distribution.
sys.dont_write_bytecode=True
from verify_distribution import verify

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--skill',action='append');p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args()
    root=a.root.resolve();out=a.out.resolve()
    if out==root or root in out.parents: p.error('Output must be outside the distribution')
    try:
        m,errors=verify(root)
        if errors: raise ValueError('Distribution integrity failed: '+str(errors[:5]))
        allnames={x['name'] for x in m['skills']};names=list(dict.fromkeys(a.skill or sorted(allnames)))
        if not set(names)<=allnames: raise ValueError('Unknown skill selection')
        available=[]
        manifested = {}
        for row in m['files']:
            relative = Path(row['path'])
            if len(relative.parts) > 2 and relative.parts[0] == 'skills':
                manifested.setdefault(relative.parts[1], []).append(relative)
        for name in names:
            folder=root/'skills'/name
            if not (folder/'SKILL.md').is_file() or not (folder/'agents/openai.yaml').is_file(): raise ValueError('Missing skill metadata: '+name)
            dest=out/name/'skill.zip'
            if dest.exists() or dest.is_symlink(): raise ValueError('Refuse to overwrite: '+str(dest))
            available.append((name,dest))
        for name,dest in available:
            dest.parent.mkdir(parents=True,exist_ok=True)
            with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
                for relative in sorted(manifested[name]):
                    z.write(root / relative, Path(*relative.parts[1:]).as_posix())
            with zipfile.ZipFile(dest) as z:
                if z.testzip() is not None:raise ValueError('ZIP CRC failure: '+str(dest))
            print(f'PACKAGED {name}: {dest}')
        print(f'{len(available)} individual skill ZIPs created from the manifest.')
        return 0
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as e:
        print('BLOCKED: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
