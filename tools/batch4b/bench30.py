import sys, os, json, hashlib, random, time
sys.path.insert(0, os.getcwd())
from concurrent.futures import ProcessPoolExecutor
def chunk(idx):
    import engine
    fixtures=[f for r in engine.fixtures() for f in r][:30]
    out=[]
    for seed in idx:
        home,away=fixtures[seed]
        out.append(engine.match(engine.new(),home,away,random.Random(seed)))
    return out
if __name__=='__main__':
    t=time.time()
    parts=[list(range(i,30,4)) for i in range(4)]
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(chunk,parts))
    matches=[None]*30
    for p,r in zip(parts,res):
        for i,m in zip(p,r): matches[i]=m
    canon=json.dumps(matches,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    passes=[e for m in matches for e in m['pass_events']]
    print(json.dumps(dict(sha=hashlib.sha256(canon).hexdigest(),passes=len(passes),completed=sum(e['completed'] for e in passes),
        goals=sum(sum(m['score']) if isinstance(m['score'],(list,tuple)) else 0 for m in matches),secs=round(time.time()-t,1))))
    json.dump(matches,open(sys.argv[1],'w'))
