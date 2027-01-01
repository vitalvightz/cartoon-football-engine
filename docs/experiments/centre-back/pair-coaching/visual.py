"""Actual tracked/live positions, not schematic or forced movement."""
import json,sys,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
P=Path(__file__).resolve().parent
def pitch(ax,b,t,defence,attack,ball,labels=None,lim=(0,45,15,55)):
 ax.set_facecolor('#14251f');ax.add_patch(Rectangle((0,13.84),16.5,40.32,fill=False,color='white',lw=.7));ax.plot([0,0],[30.34,37.66],color='white',lw=3)
 ax.scatter(defence[:,0],defence[:,1],c='#40d7f4',s=50,zorder=3);ax.scatter(attack[:,0],attack[:,1],c='#ff796c',s=50,zorder=3);ax.scatter(ball[0],ball[1],c='white',s=25,zorder=4)
 for k,p in enumerate(defence):ax.text(*p,str(labels[k] if labels else k),fontsize=8,color='white',ha='left',va='bottom')
 ax.set(xlim=lim[:2],ylim=lim[2:],aspect='equal',title=f'{t:.1f}s');ax.set_xticks([]);ax.set_yticks([])
def frames(row):
 return [(q['t'],np.c_[q['x'],q['y']],q['ball'][:2]) for q in row['frames']]
def live_plot(rows,filename):
 fig,axes=plt.subplots(len(rows),6,figsize=(15,3.05*len(rows)),squeeze=False)
 for axrow,r in zip(axes,rows):
  fs=frames(r)
  for ax,t in zip(axrow,[0,1,2,3,4,5]):
   at,xy,b=min(fs,key=lambda q:abs(q[0]-t));d=xy[[0,2,3]];a=xy[[20,21]];pitch(ax,b,at,d,a,b,[0,2,3],lim=(0,40,10,58))
  axrow[0].set_ylabel(f"{r['case']} {r['mirror']} strict {r['strict']}\n{'full' if r['full'] else '2v2'}",fontsize=8)
 fig.tight_layout();fig.savefig(P/filename,dpi=130);plt.close(fig)
def pro_plot(row,filename):
 u=np.array(row['us']);a=np.array(row['them']);b=np.array(row['ball']);h=row['holders'];idx=np.linspace(0,len(b)-1,6,dtype=int);fig,axs=plt.subplots(1,6,figsize=(15,3))
 for ax,i in zip(axs,idx):
  # All players shown, highlight the two CBs and current/next receivers.
  pitch(ax,b[i],i*.2,u[i],a[i],b[i],list(range(11)),lim=(0,45,15,55))
  ax.scatter(u[i,[2,3],0],u[i,[2,3],1],facecolors='none',edgecolors='yellow',s=135,lw=1.2)
  ax.set_title(f'{i*.2:.1f}s holder {h[i]}')
 fig.suptitle(f'Professional learning tracking {row["seed"]}: actual pair, ball transfer and retreat; yellow rings actual CBs')
 fig.tight_layout();fig.savefig(P/filename,dpi=140);plt.close(fig)
if __name__=='__main__':
 rows=json.load(open(P/'base.json'));live_plot([r for r in rows if (r['case'],r['mirror']) in [('runner_moves',0),('wide',0),('breakthrough',1)]],'LIVE_BASE.png')
 a=json.load(open(P.parent/'cb-next-shooter/evidence/base-learning.json'));pro_plot(next(r for r in a if r['seed']==8955035),'PRO_TRANSFER.png')
 if (P/'context.json').exists():live_plot([r for r in json.load(open(P/'context.json')) if r['mirror']==0],'CONTEXT.png')
