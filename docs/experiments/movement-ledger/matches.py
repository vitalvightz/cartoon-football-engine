"""Use practice.compare.one and lab.many on the same 320 new seeds in each checkout."""
import csv,sys
import numpy as np
from practice import lab,compare,real
sys.modules['yard']=real

def sample(seed,observe=None):
    (P,B,side,live),events=compare.one(seed)
    row=dict(seed=seed,seconds=live.sum()/5)
    for k in ('pass','ok','clearance','shot','behind',4,5,8,10,11):
        row[lab.EVENTS[k] if isinstance(k,int) else k]=events[k]
    for key in ('travel','reversal','spacing','ball_gap','threat_gap','defending','recovery','losses'):
        row[key]=0.
    for t in (0,1):
        q,b=real.mine(P,B,t)
        us,them=q[:,0],q[:,1]
        cb=us[:,2:4]
        dx=np.diff(cb[:,:,0],axis=0)
        mask=live[1:]&live[:-1]
        row['travel']+=abs(dx[mask]).sum()/4
        # Total backtracking in contiguous live spans of one possession.
        cuts=np.flatnonzero(np.diff(np.where(live,side,-1)))+1
        for start,end in zip(np.r_[0,cuts],np.r_[cuts,len(live)]):
            if live[start]:
                row['reversal']+=(abs(dx[start:end-1]).sum()-abs(cb[end-1,:,0]-cb[start,:,0]).sum())/4
        defend=live&(side!=t)
        row['defending']+=int(defend.sum())
        norm=lambda x:np.linalg.norm(x,axis=-1)
        row['spacing']+=norm(cb[defend,0]-cb[defend,1]).sum()
        row['ball_gap']+=norm(us[defend,1:]-b[defend,None,:2]).min(axis=1).sum()
        first=norm(them-[0,34]).argsort(axis=1)[:,:2]
        threats=them[np.arange(len(q))[:,None],first]
        row['threat_gap']+=norm(us[defend,1:,None]-threats[defend,None]).min(axis=1).mean(axis=1).sum()
        # Fraction of the next 3 s's end positions goal side of the ball.
        loss=np.flatnonzero((side[:-1]==t)&defend[1:]&live[:-1])+1
        for i in loss:
            if i+15<len(q) and defend[i:i+16].all():
                row['losses']+=1
                row['recovery']+=np.mean(cb[i+15,:,0]<b[i+15,0])
    return row if observe is None else (row,observe(P,B,side,live))

if __name__=='__main__':
    lab.lib()
    rows=lab.many([(sample,9327101+i) for i in range(320)])
    with open(sys.argv[1],'w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
