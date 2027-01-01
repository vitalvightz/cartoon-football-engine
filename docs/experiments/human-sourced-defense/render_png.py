import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
q=json.load(open('german-passage-direct.json'));R=q['real'];sh=q['shadows'];m=q['meta'];cb=m['focal_cb_slots'];times=[0,4,8.2,11,14.2,16.6,22.4,29.4]
fig,ax=plt.subplots(len(times),3,figsize=(14,2.7*len(times)),facecolor='#17202a')
for n,t in enumerate(times):
 i=round(t*5)
 for j in range(3):
  a=ax[n,j];a.set_facecolor('#163b30');a.set_xlim(0,105);a.set_ylim(0,68);a.set_aspect('equal');a.add_patch(Rectangle((0,0),105,68,fill=False,edgecolor='#9bbbad'));a.add_patch(Rectangle((0,13.85),16.5,40.3,fill=False,edgecolor='#9bbbad'));a.add_patch(Rectangle((88.5,13.85),16.5,40.3,fill=False,edgecolor='#9bbbad'));a.add_patch(Circle((52.5,34),9.15,fill=False,edgecolor='#9bbbad'));a.axvline(52.5,color='#9bbbad');a.set_xticks([]);a.set_yticks([]);u=np.array(R['us'][i]);v=np.array(R['them'][i])
  if j:
   s=sh[j-1];k=s['who'];f=min(range(len(s['t'])),key=lambda z:abs(s['t'][z]-t));u[k]=[s['x'][f][k],s['y'][f][k]]
  a.scatter(u[:,0],u[:,1],color='#5ae5e5',s=20);a.scatter(v[:,0],v[:,1],color='#f6a07e',s=20)
  for k in cb:
   color='#ffd660' if j and k==sh[j-1]['who'] else '#5ae5e5';a.scatter(*u[k],color=color,s=45);a.text(u[k,0]+2,u[k,1]+2,m['home_positions'][k],color=color,fontsize=8)
  a.scatter(*R['ball'][i][:2],color='white',s=12)
  title=['Professional tracking','RCB shadow, same 21','LCB shadow, same 21'][j] if n==0 else ''
  a.set_title((title+'   ' if title else '')+f'{t:.1f}s',color='white',fontsize=11)
fig.suptitle('German full-pitch source: own possession → counterattack → second ball → dead ball',color='white',fontsize=18,y=.995);fig.tight_layout(rect=(0,0,1,.985));fig.savefig('german-comparison.png',dpi=110,facecolor=fig.get_facecolor());plt.close(fig)
