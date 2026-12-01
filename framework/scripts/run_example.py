#!/usr/bin/env python3
"""Run the synthetic sample in a new temporary Git repository; no network or real project changes."""
import argparse, json, os, shutil, subprocess, sys, tempfile, platform
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',type=Path);args=a.parse_args()
    if args.out:
        output=args.out.resolve()
        if output.exists() or output==ROOT or ROOT in output.parents:a.error('Report must be a new file outside the distribution')
    sample=ROOT/'examples/retention-cli';env=dict(os.environ)
    for key in list(env):
        if key.startswith('GIT_'):env.pop(key)
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_AUTHOR_NAME='Example Developer',GIT_AUTHOR_EMAIL='developer@example.com',GIT_COMMITTER_NAME='Example Developer',GIT_COMMITTER_EMAIL='developer@example.com',GIT_AUTHOR_DATE='2026-01-01T00:00:00Z',GIT_COMMITTER_DATE='2026-01-01T00:00:00Z',PYTHONDONTWRITEBYTECODE='1')
    report={'scope':'Synthetic sample development and regression checks; not independent release approval','platform':platform.platform(),'python':platform.python_version(),'checks':[]}
    with tempfile.TemporaryDirectory(prefix='anystack-example-') as tmp:
        repo=Path(tmp)/'sample';shutil.copytree(sample/'baseline',repo)
        def run(label,cmd,expected=0,stdout=None):
            r=subprocess.run(cmd,cwd=repo,env=env,capture_output=True,text=True,timeout=60)
            ok=r.returncode==expected and (stdout is None or r.stdout.strip()==stdout)
            # Strip temporary paths, retain actual commands and exit codes.
            report['checks'].append({'label':label,'command':[Path(x).name if x==sys.executable else x for x in cmd],'expected_exit':expected,'actual_exit':r.returncode,'stdout':r.stdout.replace(str(repo),'[sample-repo]').replace(str(repo.parent),'[sample-temp]'),'stderr':r.stderr.replace(str(repo),'[sample-repo]').replace(str(repo.parent),'[sample-temp]'),'pass':ok})
            if not ok:raise RuntimeError(label+' failed')
            return r.stdout.strip()
        git=lambda label,*args:run(label,['git',*args])
        git('initialize','init','-q','-b','main');git('no line ending conversion','config','core.autocrlf','false');git('stage baseline','add','--all');git('commit baseline','-c','commit.gpgsign=false','commit','-qm','Synthetic baseline')
        report['baseline']={'sha':git('baseline identity','rev-parse','HEAD'),'tree':git('baseline tree','rev-parse','HEAD^{tree}')}
        run('baseline regression',[sys.executable,'-B','-m','unittest','discover','-s','tests','-v']);run('baseline CLI',[sys.executable,'-B','capacity.py','10','7'],stdout='70 GiB')
        run('new flag not implemented on baseline',[sys.executable,'-B','capacity.py','10','7','--copies','2'],expected=2)
        git('create feature branch','switch','-c','feature/independent-copies')
        shutil.copytree(sample/'candidate',repo,dirs_exist_ok=True)
        git('stage candidate','add','--all');git('commit candidate','-c','commit.gpgsign=false','commit','-qm','Synthetic copies feature')
        report['candidate']={'sha':git('candidate identity','rev-parse','HEAD'),'tree':git('candidate tree','rev-parse','HEAD^{tree}')}
        run('candidate regression',[sys.executable,'-B','-m','unittest','discover','-s','tests','-v']);run('candidate CLI default',[sys.executable,'-B','capacity.py','10','7'],stdout='70 GiB');run('candidate CLI new behavior',[sys.executable,'-B','capacity.py','10','7','--copies','2'],stdout='140 GiB');run('candidate rejects bad copies',[sys.executable,'-B','capacity.py','10','7','--copies','0'],expected=2)
        if git('verify clean worktree','status','--porcelain'):raise RuntimeError('Sample worktree changed during checks')
        if git('verify unchanged candidate','rev-parse','HEAD')!=report['candidate']['sha']:raise RuntimeError('Candidate identity changed')
        report['independent_gate']='NOT RUN';report['status']='DEVELOPMENT CHECKS PASS'
    print(json.dumps(report,indent=2) if not args.out else report['status'])
    if args.out:
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
    return 0
if __name__=='__main__':raise SystemExit(main())
