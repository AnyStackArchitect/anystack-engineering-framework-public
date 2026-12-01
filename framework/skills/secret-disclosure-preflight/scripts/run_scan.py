#!/usr/bin/env python3
"""P2 native Betterleaks 1.9.0 secret scan with confidential evidence boundary.

This scanner never emits detected secret text in public results. It does not
provide OS kernel sandboxing or guarantee network isolation.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
# Keep CLI imports from writing files into the verified skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from safe_stage import Limits, SourceRejected, hash_source, sha256_file, stage
from normalize_findings import UntrustedReport, parse_native
from tool_gate_runtime import bounded_process, GateFailure

SCHEMA = 'p2-secret-disclosure-v1'
RELEASE = '1.9.0'
EXPECTED_SHA = 'f8b185a39ffcece2a1ca82bf3a4e7435cd81963ffd16b7a9128daf75f35f6de7'
EXPECTED_BIN_SHA = '0ace40b41652344608f89967fe93c6caf4faae9a4df20423632c7efb02a4d4e1'

class GateError(Exception):
    def __init__(self, status: str, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code


def runtime_archive(root: Path) -> Path:
    configured = os.environ.get('ANYSTACK_BETTERLEAKS_ARCHIVE')
    if not configured:
        raise GateError('BLOCKED', 'BETTERLEAKS_ARCHIVE_MISSING',
                        'Set ANYSTACK_BETTERLEAKS_ARCHIVE to the approved upstream v1.9.0 archive')
    archive = Path(configured)
    if (not archive.is_absolute() or archive.is_symlink() or not archive.is_file()
            or archive.resolve().is_relative_to(root.resolve())):
        raise GateError('BLOCKED', 'BETTERLEAKS_ARCHIVE_INVALID',
                        'Use an absolute path to a regular archive outside the skill')
    return archive


def binary_from_bundle(root: Path, work: Path) -> Path:
    if not (sys.platform.startswith('linux') and platform.machine().lower() in ('x86_64','amd64')):
        raise GateError('BLOCKED','PLATFORM_UNSUPPORTED','Pinned Linux x64 binary cannot execute here')
    archive = runtime_archive(root)
    manifest_path = root/'assets'/'expected-release.json'
    try:
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        binary_sha = manifest['binary_sha256']
        if not re.fullmatch(r'[a-f0-9]{64}',binary_sha) or binary_sha != EXPECTED_BIN_SHA:
            raise ValueError('invalid binary pin')
    except (OSError,ValueError,KeyError,TypeError) as e:
        raise GateError('BLOCKED','BIN_PIN_MISSING','Pinned native executable digest is not yet verified') from e
    if sha256_file(archive) != EXPECTED_SHA:
        raise GateError('BLOCKED','RELEASE_SHA_MISMATCH','Operator-provisioned upstream release archive hash mismatch')
    try:
        with tarfile.open(archive,'r:gz') as z:
            members = [m for m in z.getmembers() if m.name in ('betterleaks','./betterleaks')]
            if len(members) != 1 or not members[0].isfile() or members[0].size>70*1024*1024:
                raise GateError('BLOCKED','ARCHIVE_CONTENT_INVALID','Native tool tar member missing or unsafe')
            stream = z.extractfile(members[0]); assert stream is not None
            executable = stream.read(members[0].size + 1)
            if len(executable)!=members[0].size or hashlib.sha256(executable).hexdigest()!=binary_sha:
                raise GateError('BLOCKED','BIN_SHA_MISMATCH','Verified native executable hash mismatch')
    except (tarfile.TarError,OSError) as e:
        raise GateError('BLOCKED','ARCHIVE_CONTENT_INVALID','Native tool archive unreadable') from e
    out = work/'betterleaks'
    with out.open('xb') as f:f.write(executable)
    out.chmod(0o700)
    try:
        code, version_out, _, _ = bounded_process([str(out),'version'], cwd=work, timeout=8, output_limit=8192)
    except (GateFailure,OSError) as e:
        raise GateError('BLOCKED','BIN_VERSION_ERROR','Could not probe provisioned Betterleaks version') from e
    if code!=0 or version_out.decode('utf-8',errors='replace').strip()!=RELEASE:
        raise GateError('BLOCKED','BIN_VERSION_MISMATCH','Provisioned Betterleaks is not the pinned version')
    return out


def invoke_native(bin_path:Path, staged:Path, work:Path)->tuple[int,str]:
    report=work/'native-private.json'
    # Native stdout/stderr are NOT copied to outward-facing evidence. --redact
    # applies at the tool boundary but is not treated as proof raw JSON is safe.
    # Force trusted built-in rule defaults. Source-provided configs can disable detection.
    trusted_config = work/'trusted-default.toml'
    trusted_config.write_text('[extend]\nuseDefault = true\n', encoding='utf-8')
    args=[str(bin_path),'dir',str(staged),'--config',str(trusted_config),
          '--gitleaks-ignore-path',str(work/'no-ignores'), '--ignore-gitleaks-allow',
          '--redact=100','--validation=false',
          '--no-banner','--no-color','--max-archive-depth=0','--max-decode-depth=3',
          '--max-target-megabytes=20','--exit-code=19','--report-format=json',
          '--report-path',str(report)]
    # Reuse the P0 bounded subprocess implementation: bounded stdout/stderr,
    # process-group termination and a fixed wall-time budget, no shell.
    try:
        code, _, _, _ = bounded_process(args,cwd=work,timeout=50,output_limit=512*1024)
    except (GateFailure,OSError) as e:
        raise GateError('ERROR','NATIVE_EXECUTION_FAILED','Betterleaks could not complete bounded scan') from e
    if code not in (0,19):
        raise GateError('ERROR','NATIVE_EXIT_UNEXPECTED','Betterleaks returned unexpected native exit status')
    if not report.is_file() or report.stat().st_size>10*1024*1024:
        raise GateError('ERROR','NATIVE_REPORT_MISSING','Betterleaks JSON report missing or oversized')
    try:
        return code,report.read_text(encoding='utf-8')
    except (OSError,UnicodeError) as e:
        raise GateError('ERROR','NATIVE_REPORT_BAD','Betterleaks JSON report unreadable') from e


def run(source:Path,root:Path,out:Path)->dict:
    # Reports must never become new input files or mutate installed tool assets.
    canonical_out=out.absolute().resolve(strict=False)
    source_real=source.absolute().resolve(strict=False)
    skill_real=root.absolute().resolve(strict=False)
    if out.is_symlink() or any(part.is_symlink() for part in (out.absolute(),out.absolute().parent)):
        raise GateError('BLOCKED','OUTPUT_UNSAFE','Output path must not be a symlink')
    if (source_real.is_dir() and (canonical_out==source_real or source_real in canonical_out.parents)) or canonical_out==skill_real or skill_real in canonical_out.parents:
        raise GateError('BLOCKED','OUTPUT_WITHIN_SOURCE','Use QA directory outside source and installed skill')
    if out.exists():
        raise GateError('ERROR','STALE_OUTPUT','Output directory already exists; use fresh QA path')
    out.mkdir(mode=0o700,parents=True)
    result={'schema_version':SCHEMA,'engine':'Betterleaks','version':RELEASE,'status':'BLOCKED','reason_code':'UNEXECUTED'}
    try:
        # Do not extract/execute the source archive supplied for scanning.
        with tempfile.TemporaryDirectory(prefix='betterleaks-p2-') as d:
            work=Path(d)
            work.chmod(0o700)
            source_hash_before=hash_source(source)
            native=binary_from_bundle(root,work)
            src_stage=work/'scanned-files'
            inventory=stage(source,src_stage,Limits())
            if source_hash_before != hash_source(source):
                raise GateError('ERROR','SOURCE_CHANGED','Source mutated during staging')
            if inventory['eligible_count']==0 or any(inventory['kinds'].get(k,0)>0 for k in ('unsupported-archive','tool-control','unsupported')):
                raise GateError('INCOMPLETE','INVENTORY_INCOMPLETE','No eligible files or unscannable configuration/archive/material present')
            code, native_text = invoke_native(native,src_stage,work)
            try:
                normalized=parse_native(native_text,inventory,code,src_stage)
            except UntrustedReport as e:
                raise GateError('ERROR','NATIVE_REPORT_MALFORMED',str(e)) from e
            if source_hash_before != hash_source(source):
                raise GateError('ERROR','SOURCE_CHANGED','Source mutated during native scan')
            if sha256_file(native) != json.loads((root/'assets'/'expected-release.json').read_text())['binary_sha256']:
                raise GateError('ERROR','BIN_CHANGED','Native scanner binary changed during scan')
            if any(sha256_file(src_stage / ent['stage_rel']) != ent['sha256'] for ent in inventory['entries'] if ent['kind']=='text'):
                raise GateError('ERROR','STAGED_CHANGED','Staged input mutated during native scan')
            # The private member-by-member mapping stays outside the public summary.
            inventory_public={k:inventory[k] for k in ('file_count','eligible_count','unsupported_count','kinds','inventory_sha256','git_history_excluded')}
            result.update({'status':normalized['native_status'],'reason_code':'NATIVE_COMPLETED',
                'source_sha256':source_hash_before,
                'inventory':inventory_public,'archive_sha256':EXPECTED_SHA,
                'binary_sha256':json.loads((root/'assets'/'expected-release.json').read_text())['binary_sha256'],
                'finding_count':normalized['finding_count'],
                'findings':normalized['findings'],'native_json_sha256':hashlib.sha256(native_text.encode()).hexdigest(),
                'coverage_note':'Only staged text eligible for secrets scanning; opaque/image/PDF/Office members explicitly delegated to Agent 007; Git history excluded'})
    except GateError as e:
        result.update(status=e.status,reason_code=e.code,message=str(e))
    except SourceRejected as e:
        result.update(status='INCOMPLETE',reason_code='SOURCE_REJECTED',message=str(e))
    except Exception:
        result.update(status='ERROR',reason_code='UNHANDLED_FAILURE',message='Unexpected scan failure; no valid native PASS')
    (out/'secret-scan.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    (out/'secret-scan.md').write_text('# P2 Secret Scanner\n\n'+f"- Status: **{result['status']}**\n- Reason: {result['reason_code']}\n"+(''.join(f"- {k}: {result[k]}\n" for k in ('finding_count','source_sha256') if k in result))+'\nThis scan cannot independently certify whole-package public disclosure safety.\n',encoding='utf-8')
    os.chmod(out/'secret-scan.json',0o600)
    os.chmod(out/'secret-scan.md',0o600)
    return result


def main()->int:
    p=argparse.ArgumentParser(description='P2 Betterleaks source-bound offline scanner')
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--skill-root',type=Path,default=Path(__file__).resolve().parents[1])
    args=p.parse_args()
    try:
        r=run(args.source,args.skill_root,args.out)
    except GateError as e:
        print(f'{e.status} {e.code}')
        return 3
    print(f"{r['status']} {r['reason_code']}")
    return {'PASS':0,'FINDINGS':1,'INCOMPLETE':2,'BLOCKED':2,'ERROR':3}[r['status']]

if __name__=='__main__':raise SystemExit(main())
