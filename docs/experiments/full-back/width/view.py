"""First candidate episodes with a gain, loss and competing pressure."""
from pathlib import Path
import csv
import sys
import matplotlib.pyplot as plt
from score import read, real

folder = Path(sys.argv[1])
with open(folder/'episodes.csv') as stream:
    rows = list(csv.DictReader(stream))
fig, axes = plt.subplots(3,2,figsize=(10,10),layout='constrained')
for ax, test in zip(axes, [lambda r:int(r['net'])>0 and float(r['pull'])>1,
                            lambda r:int(r['net'])<0 and float(r['pull'])>1,
                            lambda r:int(r['pressed'])]):
    row = next(r for r in rows if test(r))
    seed,side,i,h,fb,m = [int(row[k]) for k in ('seed','side','frame','carrier','fb','marker')]
    _,p,b,_,_ = read(folder/f'{seed}.npz')
    q,ball = real.mine(p,b,side)
    k = [i,i+8]
    mask = real.offers(q[k,0],q[k,1],ball[k,:2],[h,h])[1]
    mask[:,fb] = False
    for panel,t,available in zip(ax,k,mask):
        panel.set(xlim=(0,105),ylim=(0,68),aspect='equal',xticks=[],yticks=[],
                  title=f"{seed}   {t/5:.1f}s    {available.sum()} other outlets")
        panel.axvline(52.5,color='.85')
        for target in q[t,0,available]:
            panel.plot(*zip(ball[t,:2],target),color='teal')
        for s,color in enumerate(['royalblue','tomato']):
            panel.scatter(*q[t,s].T,color=color)
        for s,j,color in [(0,fb,'navy'),(1,m,'darkred')]:
            panel.plot(*q[i:t+1,s,j].T,color=color,lw=2)
            panel.scatter(*q[t,s,j],s=130,facecolors='none',edgecolors=color)
        panel.scatter(*ball[t,:2],color='black',s=22)
fig.savefig(Path(__file__).with_name('paths.png'))
