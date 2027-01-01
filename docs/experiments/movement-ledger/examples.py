"""Extract pre-gear alternatives and executed scores from parity-checked #179 traces."""
import gzip,json,sys
from pathlib import Path
def examples(root):
    for case,k,t in [(58,2,10.683),(68,2,None),(156,3,None),(225,2,2.883),(1006,3,.575),(1008,3,5.575)]:
        q=json.load(gzip.open(root/f'{case:04}.json.gz'))
        ns=next(s['notes'] for s in q['shadows'] if s['who']==k)
        n=min(ns,key=lambda n:abs(n['t']-t)) if t else next(n for n in ns if n['kept'])
        i=n['choice']
        j=max((j for j in range(len(n['felt'])) if j!=i),key=n['felt'].__getitem__)
        yield case,k,n,i,j
if __name__=='__main__':
    for case,k,n,i,j in examples(Path(sys.argv[1])):
        print(f"\n**{case} / CB{k} at {n['t']:.3f}s**. Doubt {n['doubt']:.4f} against {n['sure']:.4f}.", 'Commitment overrides the felt leader.' if n['kept'] else 'Felt leader selected.')
        for label,o,f in [('Selected',n['options'][i],n['felt'][i]),('Rival',n['options'][j],n['felt'][j]),('Executed',n['chosen'],None)]:
            assert abs(o[5]-(o[6]-o[7]-o[8]))<1e-6
            print(f"\n- {label} {'win' if o[0] else 'go'} ({o[2]:.2f}, {o[3]:.2f}) ×{o[4]:.2f}  {o[6]:.7f} − ({o[7]:.7f}) − {o[8]:.7f} = {o[5]:.7f}"+(f", felt {f:.7f}" if f is not None else ""))
