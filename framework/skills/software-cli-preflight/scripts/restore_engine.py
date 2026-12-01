#!/usr/bin/env python3
"""Reconstruct the original pinned P1 zipapp from three locally acquired upstream archives; no downloads or execution."""
import argparse, base64, hashlib, json, os, stat, tempfile
from pathlib import Path

def restore(source: Path, recipe: Path, output: Path) -> None:
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; do not overwrite an installed engine")
    r=json.loads(recipe.read_text(encoding="utf-8")); assert r['format']==1
    allowed={"actionlint_1.7.12_linux_amd64.tar.gz","zizmor-x86_64-unknown-linux-gnu.tar.gz","shellcheck-v0.11.0.linux.x86_64.tar.gz"}
    found=set(); chunks=[]
    for seg in r['segments']:
        if 'literal_b64' in seg:
            chunks.append(base64.b64decode(seg['literal_b64'],validate=True)); continue
        name=seg['archive']
        if name not in allowed or name in found: raise ValueError("Unexpected archive name")
        found.add(name); p=source/name
        if p.is_symlink() or not p.is_file() or p.stat().st_size!=seg['size']:
            raise ValueError(f"Missing, unsafe or wrong-size archive: {name}")
        data=p.read_bytes()
        if hashlib.sha256(data).hexdigest()!=seg['sha256']: raise ValueError(f"SHA-256 mismatch: {name}")
        chunks.append(data)
    if found!=allowed: raise ValueError("Missing archive in recipe")
    result=b''.join(chunks)
    if len(result)!=r['size'] or hashlib.sha256(result).hexdigest()!=r['sha256']:
        raise ValueError("Engine identity mismatch")
    output.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation protects the recipient's existing files.
    with output.open('xb') as f: f.write(result)
    if os.name!='nt': output.chmod(stat.S_IRUSR|stat.S_IWUSR|stat.S_IXUSR|stat.S_IRGRP|stat.S_IXGRP|stat.S_IROTH|stat.S_IXOTH)
    print(f"RESTORED {r['sha256']} ({len(result)} bytes)")

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archives',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'assets/preflight-engine.pyz')
    args=parser.parse_args()
    try: restore(args.archives,Path(__file__).resolve().parents[1]/'assets/engine-restore-recipe.json',args.output)
    except (OSError,ValueError,KeyError,AssertionError) as e: parser.exit(1,f'BLOCKED: {e}\n')
