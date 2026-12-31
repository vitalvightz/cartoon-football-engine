from practice import lab
import collections,math,json
# Same edge geometry as baseline, varying one factor at a time.
items=[]
for gap in [1.35,3,7,14]:items.append(('pressure_'+str(gap),gap,None,None))
items += [('direct_block',1.35,(22.7,34.9),None),('side_block',1.35,(22.7,31.8),None),('mate_near',1.35,None,(48.,51.)),('mate_far',1.35,None,(38.,40.)),('outlet_open',1.35,None,None)]
for name,gap,block,mate in items:
    rows=[]
    for seed in range(1701,1709):
        x,y=21,34; ours=[(3,34),(x,y),(16,15),(16,48),(22,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
        if mate: ours[-1]=mate
        them=[(100,34),block or (x+gap,y),*((a+1.4,b) if name!='outlet_open' or j!=2 else (a+14,b+5) for j,(a,b) in enumerate(ours) if j not in (0,1,10)),(6,34)]
        r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*them],(x+.40,y),1)).go(.6)
        F,T,E,_=r.told(); q=r.inside(1,0).notes; o=list(q.options[:q.n]); clears=[a for a in o if a.kind==2 and a.who==-1]; normal=[a for a in o if a.who>=0]; ch=o[q.chosen];
        rows.append(dict(seed=seed,clear=[(round(a.x,2),round(a.y,2),a.pace,a.worth) for a in clears],best_normal=max(a.worth for a in normal),choice=(ch.kind,ch.who), raw_clear=max((a.worth for a in clears),default=None)))
    print(name,rows[0], 'choices',collections.Counter(tuple(q['choice']) for q in rows),flush=True)
