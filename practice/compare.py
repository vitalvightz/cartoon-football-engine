"""Is a new brain nearer to real football than an old one? The same questions, the same seeds, for any versions, against `real.json`.

    python3 -m practice.compare c0cf981 .             # two commits, or . for the files as they are now: 40 matches of 2 minutes each, about a minute a version
    python3 -m practice.compare c0cf981 . --all       # 120 matches in three batches: use this before believing a small difference
    python3 -m practice.compare c0cf981 . --cost      # short diagnostic, taking turns
    python3 -m practice.compare c0cf981 . --cost --all # 40 minutes of distinct seeds for the computing budget

"Distance from real" is the average of |log(ours/real)|: 0 is perfect. Between batches of the same brain it moves by about .02 to .03. It is a check, never a target."""
import collections, json, math, pathlib, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]; BATCHES=(200001,300001,500001); N=40
# A side in a real match, for the counts that real.py can't take from positions alone. Rounded top-league averages except the last, which is from the seven matches.
REAL={'passes':680,'passes that come off':.78,'shots':20,'goals':2.1,'tackles won':26,'beaten':13,'out of play':45,'offside':1.7,'got it behind the defence':15.9}
GOT,KICKED,PASSES,SHOOT,TOLD=2,1,(2,3),5,13          # event and kind numbers, as in lab.py

def one(seed):
    import numpy as np; from practice import lab; import yard
    a=dict(level=75,formation='4-3-3'); F,_,E,_=lab.play(lab.side(**a),lab.side(**a),120,seed); q=np.frombuffer(F,dtype=lab.Frame)[::2]
    P=np.stack([np.stack([q[k][:,:11],q[k][:,11:]],1) for k in 'xy'],-1).astype(np.float32); side=q['side'].astype(int); B=np.stack([q['bx'],q['by'],q['bz']],-1)
    still=np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=-1)*5<.05; live=(side>=0)&~still&(q['t']>15); C=collections.Counter(); E=[e for e in E if e.what!=TOLD]
    for k,e in enumerate(E):
        if e.t<=15: continue
        C[e.what]+=1
        if e.what==KICKED and e.kind==SHOOT: C['shot']+=1
        if e.what==KICKED and e.kind in PASSES and e.to<0: C['clearance']+=1
        if e.what==KICKED and e.kind in PASSES and e.to>=0:
            end=next((x for x in E[k+1:k+20] if x.what in (2,7,4,8,10,11)),None); C['pass']+=1; C['ok']+=bool(end and end.what in (2,7) and end.who//11==e.who//11)
    for t in (0,1):
        Q,b=yard.mine(P,B,t); c=yard.carrier(P,B,side,1-t); last=np.nanmin(Q[:,0,1:,0],1); at=np.where((c[1:]>0)&(c[1:]!=c[:-1])&live[1:]&(b[1:,0]<60))[0]+1
        C['behind']+=sum(b[i,0]<last[i] for i in at if i>5 and (c[i-5:i]!=c[i]).all())
    return (P,B,side,live),C

def score(first):
    from practice import lab; import yard
    Z=lab.many([(one,first+s) for s in range(N)]); C=sum((c for _,c in Z),collections.Counter()); g=2*sum(d[3].sum() for d,_ in Z)/300/90
    return {**yard.measure([d for d,_ in Z]),'passes':C['pass']/g,'clearances':C['clearance']/g,'passes that come off':C['ok']/max(1,C['pass']),'shots':C['shot']/g,'goals':C[8]/g,'tackles won':C[4]/g,'beaten':C[5]/g,'out of play':C[10]/g,'offside':C[11]/g,'got it behind the defence':C['behind']/g}

def timed(folder):
    """One version, waiting to be told which match to play: 25 s of it, then the time it took to think and how often it thought. 12 matches are 5 minutes: with 75 s the count alone was 12% out."""
    code=f"import sys; sys.path[:0]=[{str(folder)!r}]\nfrom practice import lab\na=dict(level=75,formation='4-3-3'); play=lambda t,s: lab.play(lab.side(**a),lab.side(**a),t,s)[3]; play(1,1); print('ready',flush=True)\nfor l in sys.stdin: c=play(25,int(l)); print(c.thinking,c.thoughts,flush=True)"
    p=subprocess.Popen([sys.executable,'-c',code],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    if p.stdout.readline()!='ready\n': sys.exit(f'{folder} did not start')
    return p
def think(p,seed): p.stdin.write(f'{seed}\n'); p.stdin.flush(); return [float(v) for v in p.stdout.readline().split()]

def ask(folder,what):
    """Every version runs in its own process, but is measured with today's real.py."""
    code=f"import sys,json; sys.path[:0]=[{str(folder)!r}]; import importlib.util as u\nfor n,f in (('yard','real.py'),('compare','compare.py')):\n    s=u.spec_from_file_location(n,{str(ROOT/'practice')!r}+'/'+f); m=u.module_from_spec(s); sys.modules[n]=m; s.loader.exec_module(m)\nprint(json.dumps(m.{what},default=float))"
    r=subprocess.run([sys.executable,'-c',code],cwd=folder,capture_output=True,text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return json.loads(r.stdout.splitlines()[-1])

def main(args):
    names=[a for a in args if not a.startswith('--')] or sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as tmp:
        at=[]
        for k,n in enumerate(names):
            d=ROOT if n=='.' else pathlib.Path(tmp)/str(k); at.append(d)
            if n!='.': d.mkdir(); subprocess.run(['tar','x','-C',str(d)],input=subprocess.run(['git','archive',n],cwd=ROOT,capture_output=True,check=True).stdout,check=True)
        if '--cost' in args:
            batches=8 if '--all' in args else 3; P=[timed(d) for d in at]; sums=[[0.,0.] for _ in at]  # 40 min for the gate; 15 min diagnostic
            for m in range(12*batches):         # taking turns match by match: this machine runs up to a quarter faster or slower from one minute to the next, and that has to hit every version alike
                for k in (range(len(P)) if m%2==0 else reversed(range(len(P)))):
                    for q,v in enumerate(think(P[k],91001+m)): sums[k][q]+=v
            for p in P: p.stdin.close(); p.wait()
            # Equal simulated exposure: aggregate thinking time and count, not minima of unrelated runs.
            each=[s/n for s,n in sums]
            for k,n in enumerate(names): freq=sums[k][1]/(300*22*batches); print(f'{n:12} {each[k]*1000:.3f} ms a thought, {freq:.2f} thoughts/s/player, {each[k]*freq*22*5400:.1f} s/90 min, {100*sums[k][0]/sums[0][0]:.1f}% of first')
            return
        J=[[ask(d,f'score({b})') for b in (BATCHES if '--all' in args else BATCHES[:1])] for d in at]
    real={**json.loads((ROOT/'practice/real.json').read_text()),**REAL}; M=[{k:sum(j[k] for j in js)/len(js) for k in js[0]} for js in J]; keys=[k for k in M[0] if k in real]
    marks=[k for k in keys if 'goes on for .9' not in k and 'somebody in front within 5 m, km' not in k]; far=lambda m: sum(min(1.5,abs(math.log(max(m[k],.01)/real[k]))) for k in marks)/len(marks)
    print(f'{"":72}{"real":>9}'+''.join(f'{n[:9]:>10}' for n in names))
    for k in keys: print(f'{k[:71]:72}{real[k]:9.2f}'+''.join(f'{m[k]:10.2f}' for m in M))
    print(f'{"distance from real":81}'+''.join(f'{far(m):10.3f}' for m in M)); print('  each batch: '+' | '.join(' '.join(f'{far(j):.3f}' for j in js) for js in J))

if __name__=='__main__': main(sys.argv[1:])
