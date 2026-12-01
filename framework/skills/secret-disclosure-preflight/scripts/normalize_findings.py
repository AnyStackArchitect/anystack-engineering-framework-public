"""Confidential-output boundary for Betterleaks v1 native JSON (no raw matches)."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

class UntrustedReport(ValueError):
    pass

SAFE_RULE = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9_.:/-]{0,127}$')

def parse_native(text: str, staging_manifest: dict, native_exit: int, stage_root: Path | None = None):
    try:
        data = json.loads(text)
    except (ValueError,TypeError) as ex:
        raise UntrustedReport('native JSON unreadable') from ex
    if not isinstance(data, list):
        raise UntrustedReport('native JSON must be an array')
    if native_exit not in (0,19):
        raise UntrustedReport('native process did not reach a known exit state')
    if (len(data)>0) != (native_exit==19):
        raise UntrustedReport('native exit and finding count disagree')
    eligible = {x['stage_rel']:x for x in staging_manifest['entries'] if x['kind']=='text'}
    findings=[]
    occurrences={}
    if len(data)>10000:
        raise UntrustedReport('native findings exceed maximum count')
    for row in data:
        if not isinstance(row,dict):
            raise UntrustedReport('finding must be object')
        rule=row.get('RuleID') or row.get('rule_id')
        if not isinstance(rule,str) or not SAFE_RULE.fullmatch(rule):
            raise UntrustedReport('missing or invalid native rule ID')
        nativepath=row.get('File') or row.get('file')
        if not isinstance(nativepath,str):
            raise UntrustedReport('missing native file')
        # Native scanner paths are expected relative to its private staged root.
        raw=Path(nativepath)
        if raw.is_absolute():
            if stage_root is None:
                raise UntrustedReport('native absolute path without staging root')
            root=stage_root.resolve()
            canonical=raw.resolve()
            if not canonical.is_relative_to(root):
                raise UntrustedReport('native finding escapes staged input')
            rel=canonical.relative_to(root).as_posix()
        else:
            rel=nativepath.replace('\\','/').removeprefix('./')
            if any(part in ('.','..') for part in Path(rel).parts):
                raise UntrustedReport('native report contains invalid relative path')
        if rel not in eligible:
            raise UntrustedReport('native finding references unscoped file')
        try:
            line=int(row.get('StartLine',row.get('line',0)))
        except (TypeError,ValueError):
            raise UntrustedReport('invalid native finding line')
        if line < 1 or line > 10_000_000:
            raise UntrustedReport('invalid native finding line')
        # Separate multiple matches from the same rule, file, and source line
        # without ever hashing the credential itself into a public ID.
        key=(rule,eligible[rel]['id'],line)
        n=occurrences.get(key,0)
        occurrences[key]=n+1
        secret_free_id = hashlib.sha256(f'{rule}:{eligible[rel]["id"]}:{line}:{n}'.encode()).hexdigest()[:20]
        # Deliberately drop Secret, Match, Fingerprint, context and everything else.
        findings.append({'id':secret_free_id,'rule_id':rule,'file_id':eligible[rel]['id'],'line':line,'severity':'REVIEW'})
    return {'native_status':'FINDINGS' if findings else 'PASS','finding_count':len(findings),'findings':findings}


def sanitized_public_report(result:dict)->str:
    """Use only fields returned by parse_native, never raw native JSON text."""
    return json.dumps(result,indent=2,sort_keys=True)+'\n'
