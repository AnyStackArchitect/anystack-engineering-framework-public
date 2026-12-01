#!/usr/bin/env python3
"""Verify P2 normalised evidence against actual current source bytes.

Not a cryptographic signature or independent native-output attestation.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path
# Keep CLI imports from writing files into the verified skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from safe_stage import sha256_file
import tarfile
from safe_stage import Limits, SourceRejected, hash_source, stage
from run_scan import EXPECTED_SHA, EXPECTED_BIN_SHA, RELEASE, SCHEMA, GateError, runtime_archive

class VerificationFailure(ValueError):
    pass


def verify(source:Path,report_file:Path,skill_root:Path)->dict:
    try:
        data=json.loads(report_file.read_text(encoding='utf-8'))
    except (OSError,UnicodeError,ValueError) as e:
        raise VerificationFailure('missing or malformed normalized evidence') from e
    if not isinstance(data,dict) or data.get('schema_version')!=SCHEMA or data.get('engine')!='Betterleaks' or data.get('version')!=RELEASE:
        raise VerificationFailure('wrong evidence identity/version')
    if data.get('status') not in {'PASS','FINDINGS'} or data.get('reason_code')!='NATIVE_COMPLETED':
        raise VerificationFailure('source evidence is not from a completed native scan')
    if data.get('archive_sha256')!=EXPECTED_SHA:
        raise VerificationFailure('upstream release identity mismatch')
    try:
        sha=json.loads((skill_root/'assets'/'expected-release.json').read_text())['binary_sha256']
    except (KeyError,ValueError,OSError,TypeError) as e:
        raise VerificationFailure('missing installed binary pin') from e
    if not isinstance(sha,str) or sha != EXPECTED_BIN_SHA or data.get('binary_sha256')!=sha:
        raise VerificationFailure('binary SHA pin mismatch')
    # Evidence is valid only against the same *installed* official executable.
    # A changed/missing local tool cannot inherit a previous native PASS.
    try:
        archive=runtime_archive(skill_root)
        if sha256_file(archive) != EXPECTED_SHA:
            raise VerificationFailure('installed upstream archive missing or changed')
        with tarfile.open(archive,'r:gz') as z:
            members=[m for m in z.getmembers() if m.name in ('betterleaks','./betterleaks') and m.isfile()]
            if len(members)!=1 or members[0].size>70*1024*1024:
                raise VerificationFailure('installed binary member not pinned')
            stream=z.extractfile(members[0])
            if stream is None:
                raise VerificationFailure('installed binary unreadable')
            import hashlib
            h=hashlib.sha256()
            for chunk in iter(lambda:stream.read(1048576),b''):
                h.update(chunk)
            if h.hexdigest()!=EXPECTED_BIN_SHA:
                raise VerificationFailure('installed executable differs from upstream pin')
    except (GateError,tarfile.TarError,OSError) as e:
        raise VerificationFailure('installed upstream release unreadable') from e
    if data.get('source_sha256')!=hash_source(source):
        raise VerificationFailure('scanned source changed')
    try:
        with tempfile.TemporaryDirectory(prefix='p2-verify-') as path:
            manifest=stage(source,Path(path)/'staged',Limits())
    except (SourceRejected,OSError) as e:
        raise VerificationFailure('source inventory could not be safely inspected') from e
    info=data.get('inventory')
    if not isinstance(info,dict):
        raise VerificationFailure('missing staged inventory')
    for key in ('file_count','eligible_count','unsupported_count','kinds','inventory_sha256','git_history_excluded'):
        if info.get(key)!=manifest.get(key):
            raise VerificationFailure('selected file inventory changed or incomplete')
    findings=data.get('findings')
    count=data.get('finding_count')
    if type(count)!=int or not isinstance(findings,list) or len(findings)!=count or count>10000:
        raise VerificationFailure('finding count mismatch')
    if data.get('status')!=('FINDINGS' if count else 'PASS'):
        raise VerificationFailure('finding count contradicts native status')
    files={x['id'] for x in manifest['entries'] if x['kind']=='text'}
    seen_ids=set()
    for f in findings:
        if not isinstance(f,dict) or set(f)!={'id','rule_id','file_id','line','severity'} or f['file_id'] not in files or f['severity']!='REVIEW':
            raise VerificationFailure('invalid or unscoped normalized finding')
        if not isinstance(f['id'],str) or re.fullmatch('[0-9a-f]{20}',f['id']) is None or f['id'] in seen_ids:
            raise VerificationFailure('invalid or duplicate pseudonymous finding ID')
        seen_ids.add(f['id'])
        if type(f['line'])!=int or f['line']<1:
            raise VerificationFailure('invalid finding location')
        if not isinstance(f['rule_id'],str) or not re.fullmatch('[A-Za-z0-9_.:/-]{1,128}',f['rule_id']):
            raise VerificationFailure('invalid finding rule ID')
    return {'status':data['status'],'finding_count':count,'files':manifest['eligible_count'],'source_sha256':data['source_sha256']}


def main():
    p=argparse.ArgumentParser(description='Verify source-bound Betterleaks evidence')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True)
    p.add_argument('--skill-root',type=Path,default=Path(__file__).resolve().parents[1])
    args=p.parse_args()
    try:
        answer=verify(args.source,args.report,args.skill_root)
        print('PASS: source-bound P2 evidence: '+json.dumps(answer))
        return 0
    except (VerificationFailure,SourceRejected,OSError) as e:
        print('BLOCKED: '+str(e))
        return 2

if __name__=='__main__':raise SystemExit(main())
