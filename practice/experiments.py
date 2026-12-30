"""Layer 2 on the practice pitch: python3 -m practice.experiments [name ...]      all of them take a few minutes on four cores

Each says what to expect before it runs, and prints what came out. Nothing here changes a player: only managers, ratings, starts and
switches differ. RESULTS.md keeps the outcomes. Numbers from research are something to compare with, not a pass mark."""
import functools, math, sys
from collections import defaultdict
from statistics import mean, stdev
from practice import lab
from practice.lab import SIDE

SECONDS=90          # and shots, goals, passes and km are given for 90 minutes at that rate
def err(v): return stdev(v)/math.sqrt(len(v)) if len(v)>1 else 0.
def show(v,places=1): return f'{mean(v):.{places}f} ±{2*err(v):.{places}f}'

def match(seed,home,away,seconds=SECONDS,**on):
    """One run in numbers, kept small to come back from another process. The seed also says who kicks off."""
    h,a=lab.side(**home),lab.side(**away); swap=seed%2; r=lab.play(*((a,h) if swap else (h,a)),seconds,seed,**on); s=lab.summary(*r)
    F,T,E,c=r; last={}; turns=0; alone=drew=0; attack=0
    for t in T:
        k=t.who%SIDE; at=(t.sees[2*k]/10,t.sees[2*k+1]/10)
        if t.chose.kind==0:
            p=last.get(t.who)
            if p and math.dist(p,at)>3 and math.dist(at,(t.chose.x,t.chose.y))>3 and (p[0]-at[0])*(t.chose.x-at[0])+(p[1]-at[1])*(t.chose.y-at[1])<0: turns+=1
            last[t.who]=(t.chose.x,t.chose.y)
    for q in s: q['turns']=turns/22/(seconds/60)
    back=[]
    for t in (0,1):            # how long until each side has it again
        lost=None; out=[]
        for q in F:
            if q.holder<0: continue
            if q.holder//SIDE!=t: lost=q.t if lost is None else lost
            elif lost is not None: out.append(q.t-lost); lost=None
        back.append(out)
    for q,b in zip(s,back): q['back_in']=mean(b) if b else float('nan')
    s=s[::-1] if swap else s; return s,c.thinking,c.thoughts

def pair(home,away,n=12,seconds=SECONDS,**on):
    """[numbers of `home`], [numbers of `away`] over n seeds."""
    R=lab.many([(_match,(s+1,home,away,seconds),on) for s in range(n)]); return [r[0][0] for r in R],[r[0][1] for r in R]
def _match(args,on): return match(*args,**on)
def col(rows,k): return [r[k] for r in rows if r[k]==r[k]]
def slides(rows): p=[x for r in rows for x in r['slid']]; return lab.slope([a for a,_ in p],[b for _,b in p])      # m across for each m the ball is, two seconds on
def table(rows,keys,places={}):
    print('  '+' '.join(f'{k:>14}' for k in ['',*keys]))
    for name,r in rows: print('  '+f'{name:>14} '+' '.join(f"{f'{slides(r):.2f}' if k=='slides' else show(col(r,k),places.get(k,1)):>14}" for k in keys))

E433=dict(level=75,formation='4-3-3')

def shape():
    """2.1, 2.2. Expect: without the ball about 40 m wide and 27 to 41 long, wider with it (about 52), and the side slides across with the ball (over .2 m for each metre)."""
    a,b=pair(E433,E433); table([('all',a+b)],['wide_off','long_off','wide','long_m','slides','km','fast_km','turns','shots','goals'],dict(slides=2))
def managers():
    """1, 2.3 to 2.8. Expect: keep_ball passes most and shortest, counter defends deepest, all_out highest and widest."""
    rows=[(p,pair({**E433,'plan':p},E433,32)[0]) for p in lab.PLANS]; table(rows,['ball','passes','complete','long','wide','back','shots','goals'],dict(ball=2,complete=2,long=2,goals=2))
def blocks():
    """2.5, 2.6. Expect: the back line moves up with the height dial; fewest shots against the deep block."""
    rows=[(f'height {h}',pair({**E433},{**E433,'height':h},40)) for h in (.1,.5,.9)]
    table([(n,b) for n,(a,b) in rows],['back','long_off','wide_off']); print('  against it:'); table([(n,a) for n,(a,b) in rows],['shots','goals','ball','complete'],dict(goals=2,ball=2,complete=2))
def _looks(seed,more={},weights={},tired=0.,**on):
    """A row for each ball a team-mate gets to somebody, over the last 10 s, or since his side won it: how often he looked away from the ball by over 20, 30 and 41 degrees, and for how long by over 41, where an eye-tracker's picture loses it (Aksum 2021). Jordet 2020 counted every turn of the face away from the ball and gives no angle. How near the nearest opponent was as he got it, and who he is. And how wrong everyone was about each man."""
    import numpy as np
    me=lab.side(**{**E433,**more}); F,T,E,c=lab.play(me,me,60,seed,lab.start(tired=tired),weights=weights,**on); q=np.frombuffer(F,dtype=lab.Frame); X,Y=q['x'],q['y']; rows=[]; pi=np.pi; was=None
    apart=np.abs((q['gaze']/127*pi-np.arctan2(q['by'][:,None]-Y,q['bx'][:,None]-X)+pi)%(2*pi)-pi)*180/pi
    for e in E:
        if e.what!=2: continue
        p,frm,was=e.who,was,e.who; n=k=min(len(q)-1,int(e.t*10))
        if p%11==0 or frm is None or frm==p or frm//11!=p//11 or e.t<8: continue
        while k>0 and n-k<100 and q['side'][k-1]==p//11: k-=1
        if n-k<10: continue
        off=[apart[k:n,p]>w for w in (20,30,41)]; opp=slice(11-p//11*11,22-p//11*11); rows.append((*((a[1:]&~a[:-1]).sum() for a in off),(n-k)/10,off[2].sum()/10,np.hypot(X[n,opp]-X[n,p],Y[n,opp]-Y[n,p]).min(),p%11))
    wrong=[]
    for h in T:
        if h.t<8 or h.who%11==0: continue
        f=F[min(len(F)-1,round(h.t*10))]; away=h.who>10; flip=lambda x,y: (105-x,68-y) if away else (x,y); sees=lambda k: (h.sees[2*k]/10,h.sees[2*k+1]/10); own=(h.who+11)%22 if away else h.who; own%=11; me_=sees(own); ball=flip(f.bx,f.by)
        for k in range(22):
            if k==own: continue
            j=(k+11)%22 if away else k; r=flip(f.x[j],f.y[j]); wrong.append((math.dist(sees(k),r),math.dist(r,me_),math.dist(r,ball)))
    return np.array(rows).reshape(-1,7),np.array(wrong)
def seeing():
    """6, 9. Nothing says when to look round or how much he may take in, so all of this comes out by itself. One number was set by it: how much a metre of doubt about the ball matters (Weights.ball), so that the first lines are about right."""
    import numpy as np
    def run(n=12,**more): R=lab.many([(functools.partial(_looks,**more),910001+s) for s in range(n)]); return np.concatenate([r[0] for r in R]),np.concatenate([r[1] for r in R])
    L,wrong=run(96); some,more,far,over,away,near,slot=L.T; rate=some/over
    def say(name,m,real='',rate=rate): print(f'  {name:46} {rate[m].mean():.2f} +-{2*rate[m].std()/m.sum()**.5:.2f} a second, {m.sum():4} balls   {real}')
    print('  looks away in the last 10 s before he gets the ball'); every=over>0; say('  by over 20 degrees',every,'real: .44 a second, any turn of the face away (Jordet 2020)'); say('  by over 30',every,'',more/over); say('  by over 41',every,f'{away.sum()/far.sum():.2f} s each, real .40 (Aksum 2021)',far/over)
    print('  the same by over 20 degrees, for')
    for lo,hi,real in ((0,1,'fewest'),(1,4,'more'),(4,99,'most')): say(f'  nearest opponent {lo} to {hi} m',(near>=lo)&(near<hi),'real: '+real)
    for name,who,real in (('centre backs',(2,3),'as many as wingers'),('full backs',(1,4),'few'),('central midfield',(5,6,7),'most'),('wingers',(8,10),'as many as centre backs'),('striker',(9,),'fewest')): say('  '+name,np.isin(slot,who),'real: '+real)
    print('  how wrong he is about where a man is, m: the middling one, and one in ten is worse than')
    for name,w in (('  as he is',wrong),('  near the ball (12 m)',wrong[wrong[:,2]<12]),('  over 30 m from it',wrong[wrong[:,2]>30]),*((n,run(**m)[1]) for n,m in (('  vision 40',dict(more=dict(vision=40))),('  vision 95',dict(more=dict(vision=95))),('  concentration 5',dict(more=dict(concentration=5))),('  concentration 95',dict(more=dict(concentration=95))),('  worn out, concentration 5',dict(more=dict(concentration=5),tired=1.)),('  worn out, concentration 95',dict(more=dict(concentration=95),tired=1.)),('  sees everything',dict(sees_all=True))))): print(f'  {name:46} {np.median(w[:,0]):.2f} {np.percentile(w[:,0],90):.2f}')
    rows=[('as he is',pair(E433,E433,12)),('sees all',pair(E433,E433,12,sees_all=True)),('silent',pair(E433,E433,12,silent=True))]; table([(n,a+b) for n,(a,b) in rows],['complete','passes','slides','long_off','turns'],dict(complete=2,slides=2))
def tired():
    """Expect: tired and unfamiliar sides cover less ground, slide less and keep their shape worse."""
    base={**E433}; rows=[('fresh',lab.many([(_tired,s+1,0.,1.) for s in range(12)])),('tired',lab.many([(_tired,s+1,1.,1.) for s in range(12)])),('new system',lab.many([(_tired,s+1,0.,.3) for s in range(12)]))]
    table([(n,[x for p in r for x in p]) for n,r in rows],['km','slides','wide_off','long_off','complete'],dict(slides=2,complete=2))
def _tired(seed,tired,knows):
    from practice.lab import Start
    h,a=lab.side(**E433,knows=knows),lab.side(**E433,knows=knows); r=lab.play(h,a,SECONDS,seed,lab.start(tired=tired)); return lab.summary(*r)

def _cover(seed,away,ball=62):
    """A back four with one centre-back `away` metres up the pitch, everyone else where a real side settles (real.settles). How wide is the gap he left, moment by moment?"""
    me,them=lab.side(**E433),lab.side(**E433); w,x=me.plan.without,them.plan.with_ball
    where=[(8,34)]+[(.6*ball+8+w.dx[k],34+w.dy[k]) for k in range(1,11)]; backs=sorted(sorted(range(1,11),key=lambda k:w.dx[k])[:4],key=lambda k:w.dy[k]); gone=backs[1]; spot=where[gone]; where[gone]=(spot[0]+away,spot[1])
    where+=[(100,34)]+[(ball-5-x.dx[k],68-(34+x.dy[k])) for k in range(1,11)]; mid=min(range(12,22),key=lambda k:math.dist(where[k],(ball,34))); where[mid]=(ball,34)
    F,T,E,c=lab.play(me,them,4.,seed,lab.start(where,(ball-.5,34),mid)); return [abs(F[int(t*10)].y[backs[0]]-F[int(t*10)].y[backs[2]]) for t in (0,1.5,3,3.9)]
def covering():
    """2.2. Expect: with a centre-back caught 22 m up, the men either side of him close the gap by over 1 m more than when he is there."""
    for ball in (62,46):
        R=lab.many([(_cover,s+1,a,ball) for a in (0.,22.) for s in range(40)]); there,gone=R[:40],R[40:]; print(f'  ball {ball} m from their goal')
        for n,r in (('he is there',there),('caught up',gone)): print(f'  {n:>14}','  '.join(f'{t} s: {show([q[i] for q in r])}' for i,t in enumerate((0,1.5,3,3.9))))

def _long(seed,minutes=10):
    h=lab.side(**E433); F,T,E,c=lab.play(h,lab.side(**E433),60*minutes,seed); out=[]
    for half in range(2):
        rows=[]
        for q in F[half*len(F)//2:(half+1)*len(F)//2:20]:
            for t in (0,1):
                if q.side<0 or q.side==t: continue
                P=[(q.x[k],q.y[k]) if t==0 else (105-q.x[k],68-q.y[k]) for k in range(t*SIDE+1,t*SIDE+SIDE)]; W=[(h.plan.without.dx[k],h.plan.without.dy[k]) for k in range(1,11)]
                mx,my=mean(p[0] for p in P),mean(p[1] for p in P); P=[(x-mx,y-my) for x,y in P]
                dot=sum(p[0]*w[0]+p[1]*w[1] for p,w in zip(P,W)); cross=sum(w[0]*p[1]-w[1]*p[0] for p,w in zip(P,W)); size=math.sqrt(sum(x*x+y*y for x,y in P)/sum(x*x+y*y for x,y in W))
                like=math.hypot(dot,cross)/math.sqrt(sum(x*x+y*y for x,y in P)*sum(x*x+y*y for x,y in W)); rows.append((math.degrees(math.atan2(cross,dot)),size,like))
        out.append([mean(r[i] for r in rows) for i in range(3)]+[mean(abs(r[0]) for r in rows)])
    return out
def lasting():
    """2.2 over ten minutes. Expect: no drift. The shape's turn (degrees), size against the plan, and likeness to it (0 to 1) stay as they were."""
    R=lab.many([(_long,s+1) for s in range(4)])
    for half in (0,1): print(f"  {('first','last')[half]:>5} five minutes: turned {show([r[half][0] for r in R])}, by {show([r[half][3] for r in R])} either way; size {show([r[half][1] for r in R],2)}; likeness {show([r[half][2] for r in R],2)}")

def _runs(seed,follows):
    """How attackers without the ball go, and where opponents go because of it."""
    F,T,E,c=lab.play(lab.side(**E433),lab.side(**E433),SECONDS,seed,weights=dict(follows=follows)); away=n=mates=came=close=0
    for t in T:
        if t.side_on_ball!=1 or t.chose.kind!=0 or t.holder<0 or t.holder>10 or t.who%SIDE==0: continue
        k=t.who%SIDE; x,y=t.sees[2*k]/10,t.sees[2*k+1]/10; bx,by=t.sees[44]/10,t.sees[45]/10; dx,dy=t.chose.x-x,t.chose.y-y; d=math.hypot(dx,dy)
        if d<4 or t.chose.pace<.5: continue
        n+=1; leaves=((x-bx)*dx+(y-by)*dy)/d/max(1,math.dist((x,y),(bx,by)))>.5; away+=leaves
        f,g=F[min(len(F)-1,round(t.t*10))],F[min(len(F)-1,round(t.t*10)+20)]; w=t.who; near=min((SIDE*(1-w//SIDE)+j for j in range(1,SIDE)),key=lambda j:math.dist((f.x[j],f.y[j]),(f.x[w],f.y[w])))
        gap=math.dist((f.x[near],f.y[near]),(f.x[w],f.y[w]))
        if gap<8:
            close+=1; me=(g.x[w]-f.x[w],g.y[w]-f.y[w]); him=(g.x[near]-f.x[near],g.y[near]-f.y[near]); came+=(me[0]*him[0]+me[1]*him[1])/max(1,math.hypot(*me))/max(1,math.hypot(*me))
    s=lab.summary(F,T,E,c); return away/max(1,n),came/max(1,close),mean(q['wide'] for q in s),mean(q['shots'] for q in s),mean(q['complete'] for q in s)
def runs():
    """2.5. Expect: a good share of runs go away from the ball, markers are pulled along by them, and taking 'my marker will come with me' out of his head changes how he runs."""
    for n,f in (('as he is',1.),('no marker',0.)):
        R=lab.many([(_runs,s+1001,f) for s in range(32)]); print(f'  {n:>10}: runs away from the ball {show([r[0] for r in R],2)}; how far a marker within 8 m comes along {show([r[1] for r in R],2)} of the way; width with the ball {show([r[2] for r in R])}; shots per 90 {show([r[3] for r in R])}; passes complete {show([r[4] for r in R],2)}')
def goals():
    """Expect: about 12 shots and 1.4 goals a side, as in real football. Seeds nothing was set by."""
    R=[x for r in lab.many([(match,s+1001,E433,E433,150) for s in range(40)]) for x in r[0]]; print('  a side, per 90 minutes: shots',show(col(R,'shots')),' goals',show(col(R,'goals')))
def fair():
    """Two equal sides. Expect: half the ball each, within the luck of the draw."""
    R=lab.many([(_fair,s+1) for s in range(32)]); print('  side 0, after the first half minute',show(R,2))
def _fair(seed): F=lab.play(lab.side(**E433),lab.side(**E433),SECONDS+30,seed)[0][300:]; return mean(q.side==0 for q in F)
def better():
    """Expect: better players (85 against 65) keep it more, win it back sooner and score more."""
    a,b=pair({**E433,'level':85},{**E433,'level':65},40); table([('85',a),('65',b)],['ball','complete','back_in','shots','goals'],dict(ball=2,complete=2,goals=2))
# What seven real matches gave, lowest and highest of the seven; four of them helped to set the brain, the last three nothing about defending.
DEFENDING={'nearest defender is goal side of the ball, share':(.77,.85),'somebody in front of him within 5 m, ball 15-35 m out, share':(.54,.61),'ball comes on with somebody in front within 5 m, km/h':(.4,3.3),
    'ball comes on with nobody in front within 10 m, km/h':(8.4,12.1),'defenders goal side, ball 20-45 m out':(5.3,5.9),'defenders goal side, ball 20-45 m out, 6 s and more after losing it':(4.9,6.2)}
def defending():
    """2.2, 2.6 and what layer 3 builds on. Expect: each number inside the range of seven real matches, on seeds nothing was set by."""
    from practice import real
    parts=[real.pitch(16,first=120001+100*k) for k in range(4)]
    for k,(lo,hi) in DEFENDING.items(): v=[p[k] for p in parts]; print(f'  {k:75} {show(v,2)}   real {lo} to {hi}   {"yes" if lo<=mean(v)<=hi else "NO"}')
# Lowest and highest of the seven real matches (real.phases), written down on 24 December 2026 before the pitch was measured. How many real cases there are is in RESULTS.md.
MOMENTS={'2.3 at the back, left alone: over halfway in 10 s, share':(.24,.45),'2.3 at the back, left alone: lost in 10 s, share':(.22,.56),'2.3 at the back, with a man within 5 m: over halfway in 10 s, share':(.12,.33),'2.3 at the back, with a man within 5 m: lost in 10 s, share':(.52,.74),
    '2.4 middle third: into the last third in 5 s, share':(.26,.36),'2.4 middle third: lost in 5 s, share':(.30,.47),'2.4 middle third: ball goes 25 m across in 5 s, share':(.11,.22),
    '2.5 last third: into the box in 8 s, share':(.29,.48),'2.5 last third: still have it 8 s on, share':(.10,.20),'2.5 last third: opponents behind the ball':(3.87,4.38),
    '2.7 lost it in their half: have it back in 5 s, share':(.40,.52),'2.7 lost it in our half: have it back in 5 s, share':(.39,.65),'2.7 the three nearest: nearer the ball after 2 s, m':(-4.44,-3.27),'2.7 the other seven: run back in 4 s, m':(-.76,1.14),
    '2.8 won it: few men behind the ball, share':(.08,.17),'2.8 won it with few (5 or less) behind the ball: last 35 m in 10 s, share':(.25,.53),'2.8 won it with many (6 or more) behind the ball: last 35 m in 10 s, share':(.18,.24),'2.8 won it: still have it after 5 s, share':(.50,.62),'2.8 won it: ball is further up after 5 s if we still have it, m':(4.98,12.25)}
def moments(first=130001,n=96,a={},b={},weights={}):
    """2.3, 2.4, 2.5, 2.7, 2.8, each by itself. Expect: each inside the range of seven real matches."""
    import numpy as np
    from practice import real
    G=real.phases(lab.many([(real._run,first+s,120,{**E433,**a},{**E433,**b},weights) for s in range(n)]))
    for k,(lo,hi) in MOMENTS.items(): v=np.array(G.get(k,[np.nan])); v=v[~np.isnan(v)]; e=2*v.std()/max(1,len(v))**.5; print(f'  {k:75} {v.mean():.2f} ±{e:.2f}   real {lo} to {hi}   {"yes" if lo<=v.mean()<=hi else "near" if lo-e<=v.mean()<=hi+e else "NO"}   ({len(v)})')
def scene(seed,ours,theirs,ball,seconds=4.,**on):
    """A few men and the two keepers. Each place is (x, y); ours guard x = 0 and are numbers 1 up, theirs 12 up. The man at `ball` in theirs has it. Same players either side."""
    where=[(5,34)]+[(40,34)]*10+[(100,34)]+[(60,34)]*10; off=[lab.change(0,'off',i) for i in [*range(1+len(ours),11),*range(12+len(theirs),22)]]
    for k,p in enumerate(ours): where[1+k]=p
    for k,p in enumerate(theirs): where[12+k]=p
    x,y=theirs[ball]; return lab.play(lab.side(**E433),lab.side(**E433),seconds,seed,lab.start(where,(x-.5,y),12+ball),changes=off,**on)
def _scene(seed,ours,theirs):
    """While he still has it, up to 3 s: how fast the ball comes at our goal in km/h, how near each of ours gets in m, and whether anybody goes in, and is beaten."""
    F,T,E,_=scene(seed,ours,theirs,0); far=lambda q: math.dist((q.bx,q.by),(0,34)); n=next((i for i,q in enumerate(F[:31]) if i>5 and q.holder!=12 and q.holder>=0),30); d=[[math.dist((q.x[1+k],q.y[1+k]),(q.bx,q.by)) for q in F[:n+1]] for k in range(len(ours))]
    return (far(F[0])-far(F[n]))/F[n].t*3.6,[a[0]-a[-1] for a in d],[min(a) for a in d],any(t.chose.kind==1 and 1<=t.who<=len(ours) and t.holder>=11 and t.t<=3 for t in T),any(e.what==5 and e.who<11 and e.t<=3 for e in E)
def twos(n=96):
    """Step 4, D9 to D11: two or three men against each other, over many starts. Expect: one of two goes and the other covers; a man alone holds two up; he goes in no less readily with cover."""
    def many(ours,theirs): return lab.many([(_scene,s+1,[(x+s%3,y+s%5-2) for x,y in ours],theirs) for s in range(n)])
    R=many([(35,31),(33,40)],[(45,34),(47,46)]); both=mean(min(r[2])<3 and max(r[2])<3 for r in R); near=[sorted(r[2]) for r in R]
    print(f'  two against two: the nearer one gets to {show([q[0] for q in near])} m, the other to {show([q[1] for q in near])} m; both within 3 m {both:.2f}')
    alone=many([(34,36)],[(45,34),(45,46)]); nobody=many([],[(45,34),(45,46)]); print(f'  one against two: ball comes on at {show([r[0] for r in alone])} km/h, with nobody there {show([r[0] for r in nobody])}; goes in {mean(r[3] for r in alone):.2f}, beaten {mean(r[4] for r in alone):.2f}')
    for d in (3,5): print(f'  {d} m off him: goes in alone {mean(r[3] for r in many([(45-d,34)],[(45,34),(47,46)])):.2f}, with a mate behind him {mean(r[3] for r in many([(45-d,34),(33,36)],[(45,34),(47,46)])):.2f}')
def _duels(seed,home,away):
    """(what he gave it, came off) for each tackle, for a side with this rating at tackling and the other's."""
    _,T,E,_=lab.play(lab.side(**E433,defend=home),lab.side(**E433,defend=away),120,seed)
    return _tackle_pairs(T,E)
def _tackle_pairs(T,E):
    # Match the latest choice, in the same possession and against the actual opponent.
    # A prior attempt or intervening possession change cannot supply this attempt's estimate.
    out=[[],[]]; last={}; i=0
    for e in E:
        while i<len(T) and T[i].t<e.t:  # contacts happen after the tick; a thought at that time is subsequent
            last[T[i].who]=T[i]; i+=1
        if e.what in (4,5):
            t=last.pop(e.who,None)
            p=t.chose.pace if t is not None and t.chose.kind==1 and t.holder==SIDE+e.to%SIDE else None
            out[e.who//SIDE].append((p,e.what==4))
        if e.what in (1,2,3,4,6,7,8,9,10,11,12): last.clear()  # ball struck, possession lost/gained or play restarted
    return out
def tackles(n=160):
    """Step 4, D12 and D13. Expect: he gives a tackle about the chance it has (within .10), and 90 at tackling wins .10 more of his than 40."""
    R=lab.many([(_duels,40001+s,*((40,90) if s%2 else (90,40))) for s in range(n)]); A=[]
    for v in (40,90):
        q=[x for s,r in enumerate(R) for x in r[(v==90)==(s%2>0)]]; A+=q; won=mean(b for _,b in q); print(f'  tackling {v}: won {won:.2f} ±{2*(won*(1-won)/len(q))**.5:.2f} of {len(q)}')
    q=[x for x in A if x[0] is not None]
    if q: print(f'  all: he gives them {mean(a for a,_ in q):.2f}, won {mean(b for _,b in q):.2f}   ({len(q)} he had weighed, of {len(A)})')
    else: print(f'  no matched estimates, of {len(A)} attempts')
def cost():
    """What the thinking takes, with all 22 at it."""
    r,think,n=match(1,E433,E433,60); print(f'  {1e3*think/n:.2f} ms a thought, {n/60/22:.1f} thoughts a second each, {think*90:.0f} s of thinking for 90 minutes on one core')

ALL=dict(goals=goals,shape=shape,managers=managers,blocks=blocks,covering=covering,lasting=lasting,runs=runs,seeing=seeing,tired=tired,better=better,defending=defending,moments=moments,fair=fair,twos=twos,tackles=tackles,cost=cost)
if __name__=='__main__':
    for name in sys.argv[1:] or ALL: print(f'{name}: {ALL[name].__doc__}'); ALL[name](); print(flush=True)
