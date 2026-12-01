#!/usr/bin/env python3
"""Independent Agent 007 disclosure evidence shape + exact release SHA gate.

The P2 scanner must separately run its own source-bound verify_scan.py.
This checker is not proof that secret-scanner JSON was cryptographically signed.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

COLS={'finding_id','severity','kind','file','location','disposition','notes'}
RESOLVED={'REMOVED','SANITIZED','INTENTIONAL_SAFE','NOT_APPLICABLE'}
P2_RULE=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}$')
HEX=re.compile(r'^[0-9a-f]{64}$')
P2_ARCHIVE_SHA='f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7'
P2_BINARY_SHA='0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1'


def digest(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda:source.read(1048576),b''):
            h.update(chunk)
    return h.hexdigest()


def check_secret_evidence(report:Path,target_sha:str, disposition_file:Path | None,errors:list[str]):
    try:
        obj=json.loads(report.read_text(encoding='utf-8'))
    except (OSError,UnicodeError,ValueError):
        errors.append('P2 scan evidence missing or malformed')
        return
    if not isinstance(obj,dict) or obj.get('schema_version')!='p2-secret-disclosure-v1' or obj.get('engine')!='Betterleaks' or obj.get('version')!='1.9.0':
        errors.append('P2 schema/engine/version mismatch');return
    if obj.get('reason_code')!='NATIVE_COMPLETED' or obj.get('status') not in {'PASS','FINDINGS'}:
        errors.append('P2 native scan not completed or was blocked');return
    if obj.get('source_sha256')!=target_sha:
        errors.append('P2 evidence does not match exact final ZIP SHA256')
    if obj.get('archive_sha256')!=P2_ARCHIVE_SHA or obj.get('binary_sha256')!=P2_BINARY_SHA:
        errors.append('P2 native release pin mismatch')
    inv=obj.get('inventory')
    if not isinstance(inv,dict) or type(inv.get('eligible_count')) is not int or inv.get('eligible_count',0)<=0 or not HEX.fullmatch(str(inv.get('inventory_sha256',''))):
        errors.append('P2 selected-file inventory missing or empty')
    else:
        if type(inv.get('file_count')) is not int or inv.get('file_count',0)<inv['eligible_count'] or type(inv.get('unsupported_count')) is not int or inv['unsupported_count']!=inv['file_count']-inv['eligible_count']:
            errors.append('P2 inventory count contradiction')
        if any(inv.get('kinds',{}).get(name,0) for name in ('unsupported','unsupported-archive','tool-control')):
            errors.append('P2 inventory contains unscannable material')
    count=obj.get('finding_count'); findings=obj.get('findings')
    if type(count)!=int or count<0 or count>10000 or not isinstance(findings,list) or len(findings)!=count:
        errors.append('P2 native finding count incomplete');return
    if obj['status']!=('FINDINGS' if count else 'PASS'):
        errors.append('P2 status contradicts finding count')
    ids=set()
    for f in findings:
        if not isinstance(f,dict) or set(f)!={'id','rule_id','file_id','line','severity'}:
            errors.append('P2 finding includes unsupported/missing fields');continue
        if not isinstance(f['id'],str) or not re.fullmatch(r'[0-9a-f]{20}',f['id']) or not isinstance(f['rule_id'],str) or not P2_RULE.fullmatch(f['rule_id']) or not re.fullmatch(r'f\d{4,}',str(f['file_id'])) or type(f['line'])!=int or f['line']<1 or f['severity']!='REVIEW':
            errors.append('P2 finding identity or location invalid')
        ids.add(f['id'])
    if count and len(ids)!=count:errors.append('P2 duplicate finding IDs')
    if count:
        if disposition_file is None:
            errors.append('P2 findings need specific independent human disposition before disclosure PASS');return
        try:
            with disposition_file.open(newline='',encoding='utf-8') as fp:
                dr=list(csv.DictReader(fp))
        except (OSError,UnicodeError,ValueError):
            errors.append('P2 human-disposition CSV missing or malformed');return
        if len(dr)!=count or {d.get('finding_id') for d in dr}!=ids:
            errors.append('P2 disposition CSV does not cover exactly all native finding IDs')
        for d in dr:
            if d.get('disposition')!='INTENTIONAL_SAFE' or len((d.get('reason') or '').strip())<12 or not (d.get('reviewer') or '').strip():
                errors.append('P2 finding lacks a specific justified intentional-safe disposition')
    elif disposition_file is not None:
        errors.append('P2 disposition CSV provided for zero findings; remove stale exception evidence')


def main()->int:
    parser=argparse.ArgumentParser(description='Validate Agent 007 disclosure plus P2 source-bound evidence')
    parser.add_argument('qa_dir',nargs='?',default='.')
    parser.add_argument('--target',type=Path,help='Exact final publication ZIP; requires P2 evidence')
    parser.add_argument('--secret-scan-report',type=Path,help='P2 normalized secret-scan.json from real native scan')
    parser.add_argument('--secret-scan-dispositions',type=Path,help='Internal per-finding intentional-safe dispositions (not shipped)')
    args=parser.parse_args()
    root=Path(args.qa_dir)
    files=['disclosure-findings.csv','disclosure-scan.json','disclosure-scan-report.md'];errors=[]
    for n in files:
        if not (root/n).is_file():errors.append(f'missing {n}')
    if errors:
        print('\n'.join('ERROR '+e for e in errors));return 1
    with (root/files[0]).open(newline='',encoding='utf-8') as f:
        r=csv.DictReader(f);rows=list(r);fields=set(r.fieldnames or [])
    if COLS-fields:errors.append('findings schema missing: '+','.join(sorted(COLS-fields)))
    ids=[x.get('finding_id','').strip() for x in rows]
    if any(not x for x in ids) or len(ids)!=len(set(ids)):errors.append('finding IDs invalid')
    for x in rows:
        sev=x.get('severity','').strip().upper();disp=x.get('disposition','').strip().upper()
        if sev in {'HIGH','MEDIUM'} and disp not in RESOLVED:errors.append(f"{x.get('finding_id')} unresolved {sev}")
    try:rep=json.loads((root/files[1]).read_text())
    except (OSError,UnicodeError,ValueError):errors.append('invalid disclosure-scan.json');rep={}
    if not isinstance(rep,dict) or not rep:
        errors.append('disclosure-scan.json missing required metadata')
    else:
        if str(rep.get('schema_version')) not in {'1','1.0'}:errors.append('schema_version must be 1.0')
        if rep.get('overall_status')!='PASS':errors.append('overall_status must be PASS')
        if type(rep.get('unresolved_high')) is not int or rep['unresolved_high']!=0 or type(rep.get('unresolved_medium')) is not int or rep['unresolved_medium']!=0:
            errors.append('unresolved counts must be zero')
        if type(rep.get('files_scoped')) is not int or rep['files_scoped']<=0:errors.append('files_scoped must be > 0')
        if not str(rep.get('baseline','')).strip():errors.append('baseline missing')
        if args.target is not None:
            if not args.target.is_file() or args.target.suffix.lower()!='.zip':
                errors.append('target must be a final ZIP file')
            else:
                actual=digest(args.target)
                if rep.get('baseline')!=actual:errors.append('disclosure evidence does not match exact final ZIP SHA256')
                # A declared PASS cannot review fewer files than are actually
                # shipped in this exact ZIP. Extra nested-member review is OK.
                try:
                    with zipfile.ZipFile(args.target) as archive:
                        names=[x.filename for x in archive.infolist() if not x.is_dir()]
                    if not names or len(names)!=len(set(names)):
                        errors.append('final ZIP inventory is empty or contains duplicate paths')
                    elif type(rep.get('files_scoped')) is not int or rep['files_scoped']<len(names):
                        errors.append('Agent 007 scoped-file count does not cover complete final ZIP inventory')
                except (OSError,zipfile.BadZipFile):
                    errors.append('final ZIP member inventory cannot be read')
                if args.secret_scan_report is None:
                    errors.append('P2 secret scan evidence required for final ZIP disclosure PASS')
                else:
                    check_secret_evidence(args.secret_scan_report,actual,args.secret_scan_dispositions,errors)
        elif args.secret_scan_report is not None:
            errors.append('P2 secret scan report requires an exact --target ZIP')
    try:
        summary=(root/files[2]).read_text(encoding='utf-8',errors='replace')
        if 'Disclosure gate: PASS' not in summary:errors.append('summary lacks Disclosure gate: PASS')
    except OSError:errors.append('disclosure summary unreadable')
    if errors:
        print('\n'.join('ERROR '+e for e in errors));return 1
    print(f'PASS: {len(rows)} disclosure finding(s) resolved; P2 evidence matched final ZIP' if args.target else f'PASS: {len(rows)} disclosure finding(s), all resolved (no exact final ZIP checked)')
    return 0

if __name__=='__main__':raise SystemExit(main())
