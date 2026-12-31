"""Compact evidence tables from the bounded positioning audit."""
import json,csv,collections
from pathlib import Path
import numpy as np
from matches import ROOT
def write(name,rows):
    with (ROOT/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def val():
    out=[]
    for r in json.loads((ROOT/'CONTEXT_VALUES.json').read_text()):
        a,c=r['a'],r['c'];n=r['same_next'];m=r['real_same_next']
        row={k:r[k] for k in ('spell','cut','lo','t','holder','end_residual','rad','angle','cover','line','screen')}
        row.update(dict(bx=r['ball'][0],by=r['ball'][1],kx=r['ours'][0],ky=r['ours'][1],real_x=r['real'][0],real_y=r['real'][1]))
        for k,i in [('worth',0),('shot',1),('here',2),('hurried',3),('loses',4),('next',5),('next_value',6)]:
            row[k]=a[i];row['real_'+k]=c[i]
        if n is not None:row.update(dict(next_eligible=n[0],next_net=n[1],next_shot=n[2],next_x=n[3],next_y=n[4],real_next_eligible=m[0],real_next_net=m[1],real_next_shot=m[2]))
        else:row.update({k:'' for k in ('next_eligible','next_net','next_shot','next_x','next_y','real_next_eligible','real_next_net','real_next_shot')})
        row.update(dict(screen_out_shot=r['screen_out_a'][1] if r['screen_out_a'] else '',screen_out_real_shot=r['screen_out_c'][1] if r['screen_out_c'] else '',screen_out_worth=r['screen_out_a'][0] if r['screen_out_a'] else '',screen_out_real_worth=r['screen_out_c'][0] if r['screen_out_c'] else ''))
        out.append(row)
    write('CONTEXT_VALUES.csv',out)
def notes():
    out=[]
    for r in json.loads((ROOT/'CONTEXT_NOTES.json').read_text()):
        for n in r['notes']:
            a=np.array(n['options']);q=a[n['chosen']];opts=a[a[:,0]==q[0]];z=opts[np.argmin(np.linalg.norm(opts[:,2:4]-n['real_future'],axis=1))]
            row=dict(spell=r['spell'],cut=r['cut'],seed=r['seed'],label=r['label'],residual=r['depth_residual'],t=n['t'],actual_holder=n['actual_holder'],holder=n['holder'],bx=n['ball'][0],by=n['ball'][1],actual_bx=n['actual_ball'][0],actual_by=n['actual_ball'][1],ball_error=np.linalg.norm(np.array(n['ball'])-n['actual_ball']),other_error=np.linalg.norm(np.array(n['seen'])[1:]-np.array(n['actual'])[1:],axis=1).mean(),real_future_x=n['real_future'][0],real_future_y=n['real_future'][1],future=n['future_holder'],weight=n['future_weight'])
            for tag,o in [('chosen',q),('alt',z)]:
                row.update({tag+'_'+k:o[i] for k,i in [('kind',0),('x',2),('y',3),('pace',4),('raw',5),('gain',6),('price',7),('effort',8),('felt',9)]});row[tag+'_distance']=np.linalg.norm(o[2:4]-n['real_future'])
            row['rawtop']=q[5]==max(a[:,5]);out.append(row)
    write('CONTEXT_NOTES.csv',out)
def line():
    out=[]
    for x in json.loads((ROOT/'CONTEXT_LINE.json').read_text()):
        if x is None:continue
        o=np.array(x['opts']);g=o[o[:,0]==0];k=x['keeper'][0];deep=g[g[:,1]<k-2];adv=g[g[:,1]>k+2]
        d=deep[np.argmax(deep[:,4])];v=adv[np.argmax(adv[:,4])];c=o[x['chosen']]
        row={k:x[k] for k in ('spell','t','seed','shift','line','cover','holder','perceived','future','weight','min_sep')};row.update(dict(place_x=x['place'][0],place_y=x['place'][1],keeper_x=k,keeper_y=x['keeper'][1],ball_x=x['ball'][0],ball_y=x['ball'][1]))
        for tag,a in [('deep',d),('advance',v),('chosen',c)]:
            row.update({tag+'_'+q:a[i] for q,i in [('kind',0),('x',1),('y',2),('pace',3),('raw',4),('gain',5),('price',6),('effort',7)]})
        out.append(row)
    write('CONTEXT_LINE.csv',out)
def matched():
    a=[r for r in csv.DictReader((ROOT/'POSITION.csv').open()) if r['mode']=='off' and r['depth']=='2']
    def ref(r):
        x,y=float(r['ballx']),float(r['bally'])-34;d=max(1,np.hypot(x,y));return max(.5,min(d*.6,3+.07*min(d,30)+.28*max(0,d-30))*x/d)
    def line(r):return float(r['kx'])+float(r['line_gap'])
    def cell(r):return tuple(r[k] for k in ('lateral','cover','approach','phase'))
    out=[]
    for field,fun,edges in [('line',line,[10,20]),('nearest',lambda r:float(r['near']),[3,6]),('angle',lambda r:abs(float(r['bally'])-34),[10,20]),('cover',lambda r:int(r['cover']),[1,2])]:
        for j in range(3):
            real=collections.defaultdict(list)
            for r in a:
                if r['source']=='real' and np.digitize(fun(r),edges)==j:real[cell(r)].append(r)
            s=[r for r in a if r['source']=='practice' and np.digitize(fun(r),edges)==j and len(real[cell(r)])>=5]
            if not s:continue
            def avg(f):return np.mean([f(r) for r in s]),np.mean([np.mean([f(q) for q in real[cell(r)]]) for r in s])
            x,y=avg(lambda r:float(r['kx']));u,v=avg(lambda r:float(r['kx'])-ref(r))
            out.append(dict(field=field,bin=j,practice=len(s),real_unique=sum(len(v) for k,v in real.items() if k in {cell(r) for r in s}),practice_x=x,real_x=y,practice_ref_residual=u,real_ref_residual=v))
    write('CONTEXT_MATCHED.csv',out)
if __name__=='__main__':val();notes();line();matched()
