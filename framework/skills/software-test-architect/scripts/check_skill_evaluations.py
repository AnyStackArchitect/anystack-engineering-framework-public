#!/usr/bin/env python3
"""Read-only self-contained fixture inventory check, not a skill behavior execution."""
import argparse
import json
import sys
from pathlib import Path

CASES = {'EV-01','EV-02','EV-03','EV-04','EV-05','EV-06','EV-07','EV-08','EV-09','EV-10'}
MAX_JSON = 4 * 1024 * 1024


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--suite', type=Path, default=Path(__file__).resolve().parents[1]/'references'/'skill-behavior-evaluations.json')
    cli.add_argument('--fixture-root', type=Path, default=Path(__file__).resolve().parents[1]/'references')
    args = cli.parse_args()
    suitepath = args.suite
    if not suitepath.is_file() or suitepath.is_symlink() or suitepath.stat().st_size > MAX_JSON:
        print('FAIL: missing/unsafe/oversized suite')
        return 1
    try:
        suite=json.loads(suitepath.read_text(encoding='utf-8'))
        if suite.get('suite_version') != '1.0.0' or suite.get('execution_status')!='proposed-not-run':
            print('FAIL: suite version or execution-state mismatch')
            return 1
        cases=suite['cases']
        got=[c['id'] for c in cases]
        if len(got)!=len(set(got)) or set(got)!=CASES:
            print('FAIL: missing/duplicate case IDs')
            return 1
        root=args.fixture_root.resolve(strict=True)
        violations=[]
        for c in cases:
            ref=Path(c['fixture_ref'])
            if ref.is_absolute() or '..' in ref.parts:
                violations.append('invalid fixture path')
                continue
            source=(root/ref).resolve(strict=False)
            if not source.is_relative_to(root) or not source.is_file() or source.is_symlink():
                violations.append('case lacks safe local fixture')
            if c.get('expected_state')!='proposed-not-run' or c.get('observed_result')!='not-run' or c.get('observed_run_id') is not None:
                violations.append('unexecuted case represented as observed')
            if not c.get('applies_to') or not c.get('pass_if_all') or not c.get('fail_if_any') or not c.get('scenario'):
                violations.append('missing acceptance/failure requirements')
            if any(not isinstance(s,str) or not s.strip() for s in c['pass_if_all'] + c['fail_if_any']):
                violations.append('empty expected behavior')
        if violations:
            print('FAIL: '+'; '.join(sorted(set(violations))))
            return 1
        print('STRUCTURAL PASS: 10 proposed cases and fixtures; 0 model behavior cases executed')
        return 0
    except (OSError,KeyError,TypeError,ValueError,json.JSONDecodeError) as exc:
        print('FAIL: malformed suite: '+type(exc).__name__)
        return 1


if __name__=='__main__':
    sys.exit(main())
