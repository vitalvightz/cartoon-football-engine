from practice import lab
import collections,math,json
# Same 40 original starts, plus direct blocker and second-ball pairs.
for name,x,y,press,open_outlet in [('central_box_trapped',11,34,True,False),('central_box_open',11,34,False,True),('edge_trapped',21,34,True,False),('wide_trapped',11,7,True,False),('box_safe_outlet',11,34,True,True)]:
 totals=collections.Counter(); examples=[]; val=[]
 for seed in range(1701,1709):
  ours=[(3,34),(x,y),(16,15),(16,48),(22,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
  them=[(100,34),(x+(1.35 if press else 14),y),*((a+1.4,b) if not open_outlet or j!=2 else (a+14,b+5) for j,(a,b) in enumerate(ours) if j not in (0,1,10)),(6,34) if press and not open_outlet else (75,34)];assert len(them)==11
  r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*them],(x+.40,y),1)).go(3)
  F,T,E,_=r.told(); t=next((t for t in T if t.who==1 and t.holder==1),None)
  if t is None:continue
  q=r.inside(1,t.t).notes; o=list(q.options[:q.n]); n=[a for a in o if a.kind in (2,3) and a.who<0]; ch=o[q.chosen]; totals['starts']+=1;totals['clearance_offered']+=bool(n);totals['ordinary_options']+=any(a.kind in (2,3,4) and a.who>=0 for a in o); totals['chosen_'+str(ch.kind)]+=1;totals['clearance_chosen']+=ch.kind in (2,3) and ch.who<0;totals['top_raw_negative']+=max(a.worth for a in o)<0
  first=next((a for a in E if a.who==1 and a.what==lab.EVENTS.index('kicked')),None);totals['kicked']+=first is not None;totals['kicked_no_target']+=first is not None and first.to==-1;totals['opponent_holds_at_3s']+=F[-1].holder>=11
  if n:val.append((max(a.worth for a in n),max(a.worth for a in o if a.who>=0),max(a.pace for a in n)))
  if seed==1701:examples.append((q.n,[(a.kind,a.who,round(a.x,1),round(a.y,1),round(a.worth,6)) for a in sorted(o,key=lambda a:a.worth,reverse=True)[:3]],(ch.kind,ch.who),[(round(a.x,2),round(a.y,2),round(a.worth,6),round(a.pace,3)) for a in n]))
 print(name,dict(totals),examples, 'avg (clearance,other,pace)',[round(sum(q)/len(q),6) for q in zip(*val)] if val else None,flush=True)
