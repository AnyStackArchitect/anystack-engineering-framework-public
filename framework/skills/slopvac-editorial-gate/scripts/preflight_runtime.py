#!/usr/bin/env python3
"""Fail-closed, zero-network SlopVac/Vale runtime preflight before publication.

Requires host CPython 3.13 and an approved Vale archive, then checks ABI, hashes
and executable versions. Readiness is separate from lint execution.
"""
from __future__ import annotations
import argparse
import hashlib
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

# Keep CLI imports from writing files into the verified skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from offline_runtime import OfflineRuntimeError,setup_offline


def assess(skill_root:Path)->dict:
    result={'schema_version':'1.0','checked_at_utc':datetime.now(timezone.utc).isoformat(),
            'status':'BLOCKED_RUNTIME','slopvac_gate_status':'NOT_EXECUTED',
            'platform':platform.platform(),'python':platform.python_version(),
            'implementation':sys.implementation.name,'machine':platform.machine(),
            'network_required':False,'detail':''}
    result['runtime_fingerprints']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((skill_root/'scripts').glob('*.py'))}
    manifest=skill_root/'assets/offline-manifest.json'
    result['offline_manifest_sha256']=hashlib.sha256(manifest.read_bytes()).hexdigest() if manifest.is_file() else None
    result['readiness_is_lint_pass']=False
    try:
        with tempfile.TemporaryDirectory(prefix='slopvac-preflight-') as scratch:
            cmd,env,details=setup_offline(skill_root,Path(scratch),dict(os.environ))
            result.update(details)
            proc=subprocess.run(cmd+['--version'],capture_output=True,text=True,env=env,timeout=15)
            if proc.returncode!=0 or proc.stdout.strip().splitlines()[:1]!=['slopvac, version 2.11.0']:
                raise OfflineRuntimeError('SLOPVAC_VERSION_PROBE_FAILED')
            vale=Path(scratch)/'bin'/'vale'
            v=subprocess.run([str(vale),'--version'],capture_output=True,text=True,env=env,timeout=15)
            if v.returncode!=0 or v.stdout.strip().splitlines()[:1]!=['vale version 3.24.0']:
                raise OfflineRuntimeError('VALE_VERSION_PROBE_FAILED')
        result['status']='READY';result['detail']='Pinned runtime, ABI, bundle integrity and native versions verified'
    except (OfflineRuntimeError,OSError,ValueError,KeyError,subprocess.TimeoutExpired) as exc:
        result['status']='BLOCKED_RUNTIME';result['detail']=str(exc)[:500]
    return result


def main():
    p=argparse.ArgumentParser(description='SlopVac offline runtime preflight, no lint')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--skill-root',type=Path,default=Path(__file__).resolve().parents[1])
    a=p.parse_args()
    status=assess(a.skill_root)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(status,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':status['status'],'detail':status['detail'],'report':str(a.out)}))
    return 0 if status['status']=='READY' else 2
if __name__=='__main__':raise SystemExit(main())
