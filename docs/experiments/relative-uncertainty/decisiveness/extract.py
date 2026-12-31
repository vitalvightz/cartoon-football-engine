"""Recover already existing nominal option fields for archived pair distributions."""
from pathlib import Path
import json, subprocess
root=Path(__file__).resolve().parent.parent
shared=root/'relative-uncertainty-audit'
for source in ['shared-results.jsonl','real-results.jsonl']:
    with (root/'decisiveness-audit'/('nominal-'+source)).open('w') as out:
        for cap in map(json.loads,(shared/source).open()):
            if not cap['rows']: continue
            cid=cap['case']
            folder=shared/'real-incoming' if cap['group']=='real' else root/'median-persistence-audit'/('panel' if cap['group']=='panel' else 'pressure')
            text=''.join(f"{r['ordinal']} {r['purpose']} {r['a']} {r['b']}\n" for r in cap['rows'])
            q=subprocess.run([str(shared/'eval/nominal'),str(folder/(cid+'.bin'))],input=text,text=True,capture_output=True,check=True)
            rows=list(map(json.loads,q.stdout.splitlines()))
            index={(r['ordinal'],r['purpose'],r['a'],r['b']):r for r in rows}
            assert len(index)==len(cap['rows'])
            for r in cap['rows']:
                n=index[r['ordinal'],r['purpose'],r['a'],r['b']]
                assert n['player']==r['player'] and n['time']==r['time']
                n['value_error']=max(abs(a[5]-b) for a,b in zip(n['options'],r['base']))
                print(json.dumps({'group':cap['group'],'case':cid,**n}),file=out)
