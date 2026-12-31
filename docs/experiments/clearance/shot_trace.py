"""Read-only trace of the exact changed seed pairs from clearance_sample.py."""
import collections, json, math, sys
from pathlib import Path
from practice import lab
from practice.movement_replay import TEAM
# Same measures in both versions; source path is supplied by the experiment's checkout.
import importlib.util
spec=importlib.util.spec_from_file_location('clearance_sample', Path(__file__).resolve().parents[3]/'practice/clearance_sample.py')
sample=importlib.util.module_from_spec(spec);spec.loader.exec_module(sample)
E=sample.E
TERMINAL={E['goal'],E['out'],E['wide'],E['offside']}
CONTACT={E[k] for k in ['kicked','got','lost','tackled','saved','caught','goal','wide','out','offside','blocked']}
def event(e):
    return [float(e.t),lab.EVENTS[e.what],int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)]
def option(o):
    return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth)]
def clearance(e): return e.what==E['kicked'] and e.kind==2 and e.to<0
def nearest(f,e):
    side=e.who//11
    return [min((math.hypot(f.x[i]-e.x,f.y[i]-e.y),i) for i in range(s*11,(s+1)*11) if i!=e.who) for s in (side,1-side)]
def trace(seed,expected):
    team=lab.side(**TEAM); r=lab.Run(team,team,seed,keeps=True).go(90)
    F,T,Ev,c=r.told(); frames=list(F); events=list(Ev); thoughts=list(T)
    observed=dict(sample.measures(F,Ev,15)); assert all(observed.get(k,0)==expected.get(k,0) for k in set(observed)|set(expected) if k not in ('thoughts','running_m')), (seed,observed,expected)
    def frame(t): return frames[min(len(frames)-1,max(0,int(round(t*10))))]
    def describe(j):
        e=events[j]; f=frame(e.t); side=e.who//11
        # actual first touch/deflection/strike after the kick, and first sampled controlled ball.
        touch=next((k for k in range(j+1,len(events)) if events[k].what in CONTACT),None)
        held=next((q for q in frames if q.t>e.t and q.holder>=0),None)
        # Distinguish a dead ball/restart from a live recovery, and keep the initial segment.
        terminal=next((k for k in range(j+1,len(events)) if events[k].what in TERMINAL),None)
        recovered=None if held is None or terminal is not None and events[terminal].t<=held.t else [float(held.t),int(held.holder),float(held.bx),float(held.by)]
        next_contacts=[event(events[k]) for k in range(j+1,len(events)) if events[k].what in CONTACT and events[k].t<=min(e.t+3,held.t+.1 if held else e.t+3)]
        segment=[(float(q.t),float(q.bx),float(q.by),float(q.bz),int(q.holder)) for q in frames if e.t<q.t<=min(e.t+.35,events[touch].t if touch is not None else e.t+.35)]
        # Last held-possession choice, if actual release derived from doing rather than first.
        first=j>0 and events[j-1].what==E['got'] and events[j-1].who==e.who and events[j-1].t==e.t
        th=next((q for q in reversed(thoughts) if q.who==e.who and q.t<=e.t and q.holder==e.who%11),None)
        notes=None
        if not first and th is not None and e.t-th.t<1:
            v=r.inside(e.who,max(0.,th.t-1e-5))
            if v and v.notes.n:
                n=v.notes; actual=option(n.options[n.chosen]); mapped=(e.tx,e.ty) if side==0 else (105-e.tx,68-e.ty)
                if actual[0]==e.kind and actual[1]==(e.to%11 if e.to>=0 else -1) and math.hypot(actual[2]-mapped[0],actual[3]-mapped[1])<.05:
                    notes={'t':float(v.t),'chosen':actual,'best_raw':sorted([option(o) for o in n.options[:n.n]],key=lambda x:x[-1],reverse=True)[:4],'doubt':float(n.doubt),'sure':float(n.sure),'seen':[[i,float(n.x[i]),float(n.y[i]),float(n.age[i]),float(n.unsure[i])] for i in range(22)],'actual_at_thought':[[i,float(frame(th.t).x[i]),float(frame(th.t).y[i])] for i in range(22)]}
        return {'event_index':j,'release':event(e),'clearance':clearance(e),'first_time':first,'first_time_chance':float(events[j-1].tx) if first else None,'near':nearest(f,e),'first_contact':event(events[touch]) if touch is not None else None,'first_control':recovered,'initial_flight':segment,'contacts_until_control':next_contacts,'notes':notes}
    losses=[]; previous=None
    for f in frames:
        if f.holder<0:continue
        side=f.holder//11
        if previous is not None and previous[0]!=side and f.t>=15:
            old=previous[1]
            if not any(e.what in TERMINAL and old.t<=e.t<=f.t for e in events):losses.append((side^1,old,f))
        previous=(side,f)
    clearances=[describe(j) for j,e in enumerate(events) if clearance(e)]
    byindex={q['event_index']:q for q in clearances}
    rows=[]
    for losing,old,new in losses:
        arrival=float(new.t)
        if arrival+10>frames[-1].t:continue
        shotids=[j for j,e in enumerate(events) if e.what==E['kicked'] and e.kind==5 and e.who//11!=losing and arrival<=e.t<=arrival+10]
        if not shotids:continue
        # Last losing-team kick and actual timeline from old held sample through the first shot.
        last=next((j for j in range(len(events)-1,-1,-1) if events[j].what==E['kicked'] and events[j].who//11==losing and old.t-.11<=events[j].t<=arrival),None)
        prior=[q for q in clearances if q['release'][2]//11==losing and q['release'][0]<=arrival]
        j=shotids[0]; s=events[j]
        own_between=any(q.holder>=0 and q.holder//11==losing for q in frames if arrival<q.t<s.t)
        rows.append({'old':[float(old.t),int(old.holder),float(old.bx),float(old.by)],'new':[arrival,int(new.holder),float(new.bx),float(new.by)],'losing':losing,'shot_ids':shotids,'shots':[event(events[k]) for k in shotids],'own_regained_before_first_shot':own_between,'last_release':(byindex.get(last) or describe(last)) if last is not None else None,'prior_clearance':prior[-1] if prior else None,'events':[event(e) for e in events if old.t-.11<=e.t<=s.t],'last_choices':[{'t':float(q.t),'who':int(q.who),'holder':int(q.holder),'chosen':option(q.chose),'next':option(q.nearly)} for q in thoughts if q.who==old.holder and old.t-1<q.t<=arrival]})
    assert len(rows)==expected.get('shots_after_loss',0),(seed,len(rows),expected)
    return {'seed':seed,'metrics':observed,'events':[event(e) for e in events],'clearances':clearances,'episodes':rows}
def main():
    base,candidate,mode,out=sys.argv[1:5]
    a,b=[json.load(open(z)) for z in (base,candidate)]
    assert len(a)==len(b)==48
    changed=[(x,y) for x,y in zip(a,b) if x['metrics'].get('shots_after_loss',0)!=y['metrics'].get('shots_after_loss',0)]
    lab.lib()
    import concurrent.futures
    jobs=[(x if mode=='base' else y) for x,y in changed]
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(trace,[x['seed'] for x in jobs],[x['metrics'] for x in jobs]))
    Path(out).write_text(json.dumps(rows,separators=(',',':')))
    print(mode,len(rows),sum(len(r['episodes']) for r in rows),sum(len(r['clearances']) for r in rows),flush=True)
if __name__=='__main__':main()
