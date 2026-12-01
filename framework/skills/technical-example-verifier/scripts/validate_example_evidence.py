#!/usr/bin/env python3
import csv, json, sys
from pathlib import Path

INV='example-inventory.csv'; LED='example-verification.csv'; REP='example-verification.json'; SUM='example-verification-report.md'
INV_COLS={'example_id','source_location','language_or_type','summary','risk_class','target_product','target_version','material','inventory_notes'}
LED_COLS={'example_id','status','evidence_modes','syntax','version','prerequisites','privilege','scope','side_effects','success_check','failure_check','rollback','safety','prose_alignment','evidence','required_fix','regression_scope'}

def rows(path):
    with path.open(newline='',encoding='utf-8') as f:
        r=csv.DictReader(f); return list(r), set(r.fieldnames or [])

def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    errors=[]
    for n in (INV,LED,REP,SUM):
        if not (root/n).is_file(): errors.append(f'missing {n}')
    if errors: print('\n'.join('ERROR '+e for e in errors)); return 1
    inv,ic=rows(root/INV); led,lc=rows(root/LED)
    if INV_COLS-ic: errors.append('inventory schema missing: '+','.join(sorted(INV_COLS-ic)))
    if LED_COLS-lc: errors.append('verification schema missing: '+','.join(sorted(LED_COLS-lc)))
    ii=[x.get('example_id','').strip() for x in inv]; li=[x.get('example_id','').strip() for x in led]
    if len(ii)!=len(set(ii)) or any(not x for x in ii): errors.append('inventory IDs invalid')
    if len(li)!=len(set(li)) or any(not x for x in li): errors.append('verification IDs invalid')
    if set(ii)!=set(li): errors.append('verification coverage does not match inventory')
    im={x.get('example_id','').strip():x for x in inv}
    material=0
    for x in led:
        eid=x.get('example_id','').strip(); mv=im.get(eid,{}).get('material','').strip().lower()
        mat=mv not in {'false','no','0','nonmaterial','non-material'}
        material+=1 if mat else 0
        if mat and x.get('status','').strip() not in {'PASS_VERIFIED','NOT_EXECUTABLE'}: errors.append(f'{eid} status not pass')
        if x.get('status','').strip()=='PASS_VERIFIED' and not x.get('evidence','').strip(): errors.append(f'{eid} missing evidence')
    try: rep=json.loads((root/REP).read_text())
    except Exception as e: errors.append(f'invalid json: {e}'); rep={}
    if rep:
        if str(rep.get('schema_version')) not in {'1','1.0'}: errors.append('schema_version must be 1.0')
        if rep.get('overall_status')!='PASS': errors.append('overall_status must be PASS')
        if rep.get('total_examples')!=len(inv): errors.append('total_examples mismatch')
        if rep.get('material_examples')!=material: errors.append('material_examples mismatch')
        if rep.get('covered_examples')!=len(led): errors.append('covered_examples mismatch')
        if rep.get('blocking_example_ids') not in ([],None): errors.append('blocking_example_ids not empty')
        if not str(rep.get('baseline','')).strip(): errors.append('baseline missing')
    if 'Example gate: PASS' not in (root/SUM).read_text(encoding='utf-8',errors='replace'): errors.append('summary lacks Example gate: PASS')
    if errors:
        print('\n'.join('ERROR '+e for e in errors)); return 1
    print(f'PASS: {len(inv)} example(s), {material} material, full coverage')
    return 0
if __name__=='__main__': raise SystemExit(main())
