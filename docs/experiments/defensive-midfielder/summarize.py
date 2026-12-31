"""Check exact parity; compact per-start evidence from ordinary notes and diagnostic components."""
import csv,copy,json,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]); rows=[]; errA=[];errB=[]
for prefix in ('','FOLLOW_','PHASE_'):
    a=json.loads((root/(prefix+'BASE.json')).read_text());b=json.loads((root/(prefix+'DIAG.json')).read_text())
    c=copy.deepcopy(b)
    for x in c:x.pop('diag',None)
    if a!=c: raise ValueError(f'{prefix or "primary"}: diagnostic parity failed')
    print(prefix or 'primary',len(a),'exact parity')
    for x in b:
        if not x.get('valid',True):continue
        s=x['diag']['summary'];o=x['opts'];d=x['diag']['options'];ch=x['chosen'];case=x.get('case','A')
        row=dict(dataset=prefix or 'primary',case=case,geometry=x.get('g',''),variant=x.get('v',''),phase=x.get('phase',''),mirror=int(x.get('mirror',False)),seed=x['seed'],t=x['t'],ball_x=x['ball'][0],ball_y=x['ball'][1],choice_kind=o[ch][0],choice_who=o[ch][1],choice_x=o[ch][2],choice_y=o[ch][3],choice_raw=o[ch][5],choice_felt=o[ch][9])
        if case=='A':
            for op,dp in zip(o,d):
                if dp[0]:errA.append(abs(op[5]-dp[7]))
            row.update(fresh=s[2],hurry=s[3],time_to_pressure=s[4],turnover_cost=s[5],present_value=s[6],hopes=s[7])
            for label,fn in [('forward7',lambda op,dp:op[1]==7 and dp[0]),('forward',lambda op,dp:dp[0] and op[2]>x['ball'][0]+4),('recycle',lambda op,dp:dp[0] and op[2]<x['ball'][0]),('carry',lambda op,dp:op[0]==4),('chosen',lambda op,dp:False)]:
                pair=[(op,dp) for op,dp in zip(o,d) if fn(op,dp)] if label!='chosen' else [(o[ch],d[ch])]
                if not pair:continue
                op,dp=max(pair,key=lambda p:p[0][5])
                vals=dict(kind=op[0],who=op[1],x=op[2],y=op[3],raw=op[5],felt=op[9],likely=op[4])
                if dp[0]:vals.update(completion=dp[1],immediate_gain=dp[2],immediate_harm=dp[3],free_to_turn=dp[4],future_gain=dp[5],interception_cost=dp[6],journey=dp[8])
                row.update({label+'_'+k:v for k,v in vals.items()})
        else:
            for op,dp in zip(o,d):
                if dp[0]:errB.append(max(abs(op[6]-dp[3]),abs(op[5]-dp[4]),abs(op[7]-dp[5])))
            row.update(central_risk_all=x['risk'][8],striker_risk_all=x['risk'][10],ground_central_risk=s[12],ground_striker_risk=s[15],reference_x=s[2],reference_y=s[3],cover_distance=s[7])
            for label,i in [('stay',0),('best_raw',max((i for i in range(len(o)) if d[i][0]),key=lambda i:o[i][5])),('chosen',ch)]:
                op,dp=o[i],d[i];vals=dict(x=op[2],y=op[3],raw=op[5],gain=op[6],price=op[7],effort=op[8],felt=op[9])
                if dp[0]:vals.update(late_central_risk=dp[13],late_striker_risk=dp[16],personal=dp[6],collective=dp[9])
                row.update({label+'_'+k:v for k,v in vals.items()})
        rows.append(row)
if not errA or not errB or not all(np.isfinite(e) and e<1e-6 for e in errA+errB):
    raise ValueError('Option reconstruction missing, non-finite or outside 1e-6')
print('recomputed pass/movement options',len(errA),len(errB),'max error',max(errA),max(errB))
fields=list(dict.fromkeys(k for r in rows for k in r))
with open(root/'EVIDENCE.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in r.items()} for r in rows)
print(len(rows),'valid rows')
