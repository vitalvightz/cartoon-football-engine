"""Visual replay evidence from saved actual frames; no new simulations."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matches import ROOT
R=json.loads((ROOT/'REPLAYS.json').read_text())
P=json.loads((ROOT/'LIVE_NOTES.json').read_text())
fig,axs=plt.subplots(2,3,figsize=(14,9),layout='constrained')
for ax,seed in zip(axs.flat,[8930033,8930035,8930038,8930046,8930122,8930126]):
    r=next(x for x in R if x['seed']==seed);us=np.array(r['us']);them=np.array(r['them']);b=np.array(r['ball']);real=np.array(r['real']);own=np.array(r['ours'])
    ax.set_facecolor('#eef5ed');ax.scatter(us[5,1:,0],us[5,1:,1],c='#4b82b4',s=20,label='real teammates at 1s');ax.scatter(them[5,1:,0],them[5,1:,1],c='#be6155',s=20,label='real opponents at 1s')
    ax.plot(b[:,0],b[:,1],color='#c19120',lw=2,label='recorded ball')
    ax.plot(real[:,0],real[:,1],'-o',ms=2,c='#15854b',label='real keeper');ax.plot(own[:,0],own[:,1],'-o',ms=2,c='#173a85',label='simulated keeper')
    for i in (0,5,10,15,20):
        ax.text(real[i,0],real[i,1]+1.2,str(i//5),fontsize=8,color='#15854b');ax.text(own[i,0],own[i,1]-1.5,str(i//5),fontsize=8,color='#173a85')
    ax.plot([0,0],[30.34,37.66],c='black',lw=4);ax.set(xlim=(-1,75),ylim=(0,68),aspect='equal',title=f"{r['mode']} spell {r['spell']} | 4s Δx {own[-1,0]-real[-1,0]:+.1f}m");ax.grid(alpha=.12)
handles,labels=axs.flat[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=5);fig.suptitle('Same 21 real men and ball • four seconds • time labels 0–4s',fontsize=15)
fig.savefig(ROOT/'KEEPER_PATHS.png',dpi=120);plt.close(fig)
fig,axs=plt.subplots(1,3,figsize=(14,5.5),layout='constrained')
for ax,seed,label in zip(axs,[8920010,8920028,8920038],['hand-loss','hand-loss','hand-control']):
    r=next(x for x in P if int(x['event']['match'])==seed and x['label']==label);e=r['event'];k=int(e['who']);recipient=int(e['to']);t=float(e['t'])
    with np.load(ROOT/f'game-{seed}.npz') as z:f=z['frames']
    stop=next(v['t'] for v in r['next_events'] if v['what'] in ('got','caught','blocked','saved','tackled','out','goal','offside'))
    q=f[(f['t']>=t-.1)&(f['t']<=stop+.1)];order=([*range(11,22),*range(11)] if k>=11 else list(range(22)))
    positions=np.stack([q['x'],q['y']],-1);b=np.stack([q['bx'],q['by']],-1)
    if k>=11:positions=[105,68]-positions;b=[105,68]-b
    ax.set_facecolor('#eef5ed');ax.scatter(positions[0,order[:11],0],positions[0,order[:11],1],c='#4b82b4',s=22,label='own at release');ax.scatter(positions[0,order[11:],0],positions[0,order[11:],1],c='#be6155',s=22,label='opponents at release')
    ax.plot(b[:,0],b[:,1],'-o',ms=2,c='#c19120',label='ball path')
    ax.plot(positions[:,recipient,0],positions[:,recipient,1],'-o',ms=2,c='#173a85',label='intended receiver')
    who=next(v['who'] for v in r['next_events'] if v['what'] in ('got','caught','blocked','saved','tackled','out','goal','offside'));ax.plot(positions[:,who,0],positions[:,who,1],'-',c='#a62622',lw=2,label='first contact player')
    ax.scatter(*b[-1],marker='x',s=70,c='black',label='first contact')
    ax.plot([0,0],[30.34,37.66],c='black',lw=4);ax.set(xlim=(-1,50),ylim=(0,68),aspect='equal',title=f'{label} {seed}\n{stop-t:.2f}s to first contact');ax.grid(alpha=.12)
fig.legend(*axs[0].get_legend_handles_labels(),loc='outside lower center',ncol=3)
fig.suptitle('Actual practice keeper releases • first contact, not outcome probability',fontsize=15)
fig.savefig(ROOT/'DISTRIBUTION_PATHS.png',dpi=120);plt.close(fig)
