"""Observed tracked paths for the three contrast examples; no new simulation."""
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matches import ROOT
R={q['spell']:q for q in json.loads((ROOT/'REPLAYS.json').read_text()) if q['mode']=='off' and q['lo']==20}
fig,axs=plt.subplots(1,3,figsize=(12,5),layout='constrained')
for ax,k in zip(axs,(156,469,521)):
    r=R[k];p=np.array(r['us']);q=np.array(r['them']);b=np.array(r['ball']);a=np.array(r['ours']);c=np.array(r['real'])
    ax.set_facecolor('#eef5ed')
    ax.scatter(p[15,1:,0],p[15,1:,1],c='#4b82b4',s=22,label='defenders at 3s')
    ax.scatter(q[15,1:,0],q[15,1:,1],c='#be6155',s=22,label='attackers at 3s')
    ax.plot(b[:,0],b[:,1],color='#c19120',label='recorded ball')
    ax.plot(c[:,0],c[:,1],'-o',ms=2,c='#15854b',label='real keeper')
    ax.plot(a[:,0],a[:,1],'-o',ms=2,c='#173a85',label='replacement')
    for j in (0,5,10,15,20):
        for z,col,off in ((a,'#173a85',-1),(c,'#15854b',1)):
            ax.text(z[j,0],z[j,1]+off,str(j//5),fontsize=8,color=col)
    ax.plot([0,0],[30.34,37.66],c='black',lw=4)
    ax.set(xlim=(-1,55),ylim=(0,68),aspect='equal',title=f'Spell {k} | 4s Δx {a[-1,0]-c[-1,0]:+.1f}m');ax.grid(alpha=.15)
fig.legend(*axs[0].get_legend_handles_labels(),loc='outside lower center',ncol=5)
fig.suptitle('Same 21 recorded players and ball • time 0–4s',fontsize=15)
fig.savefig(ROOT/'CONTEXT_PATHS.png',dpi=110)
