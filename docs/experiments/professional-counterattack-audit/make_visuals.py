"""Full synchronized source/shadow playback for predeclared representative deeper, control and first-signal examples."""
import json,gzip, pathlib,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
R=json.load(open('screen-results.json'))
# All seven deeper-start adverse case IDs, prior #174 source and first anticipation and first positive controls.
ids=sorted({z['id']for z in R if z['group']=='german' and z.get('depth_prior')=='shadow_deeper'}|{158,225,25,130,172})
# The 198/2 control is from the same actual period as 197/2 and has already entered deeper list for 198/3.
def read(i):return json.loads(gzip.decompress(pathlib.Path(f'traces/{i:04}.json.gz').read_bytes()))
D={}
for i in ids:
 q=read(i);m=q['meta'];r=q['real'];A=[]
 for s in q['shadows']:
  # Native thoughts and full frames summarized for viewer only; exact complete trace in compressed records.
  N=[]
  for n in s['notes']:
   j=n['choice'];best=max(n['options'],key=lambda x:x[5],default=n['chosen'])
   N.append({'t':round(n['t'],4),'self':list(map(lambda x:round(x,2),n['actual'][n['who']])),'holder':n['perceived_holder'],'ball':list(map(lambda x:round(x,2),n['ball'])),'ball_age':round(n['ball_age'],2),'chosen':list(map(lambda x:round(x,5),n['chosen'])),'best':list(map(lambda x:round(x,5),best)),'kept':n['kept'],'doubt':round(n['doubt'],3),'sure':round(n['sure'],3),'gaze':round(n['gaze'],3),'face':round(n['facing'],3)})
  A.append(dict(who=s['who'],x=np.array(s['x']).round(3).tolist(),y=np.array(s['y']).round(3).tolist(),notes=N))
 rr={k:v for k,v in r.items() if k in ['observed_home','observed_away','holders','phase','live']}
 rr.update(us=np.array(r['us']).round(3).tolist(),them=np.array(r['them']).round(3).tolist(),ball=np.array(r['ball']).round(3).tolist())
 D[str(i)]={'meta':m,'real':rr,'shadows':A,'flags':[dict(who=z['who'],adverse=z['adverse'],positive=z['positive'],first=z.get('first_signals',[])) for z in R if z['id']==i]}
template='''<!doctype html><meta charset="utf-8"><title>Genuine professional counterattacks — defensive readiness</title><style>*{box-sizing:border-box}body{font:15px system-ui;color:#ebf0f2;background:#101722;padding:18px;margin:0 auto;max-width:1500px}h1{margin-bottom:0}p{color:#becad7}#grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.card{border:1px solid #52677a;border-radius:8px;padding:10px}canvas{background:#163b30;width:100%;aspect-ratio:105/68}button,select{font:inherit;padding:8px;background:#27384a;color:white;border:1px solid #8295a8}input{width:100%;accent-color:#63e5ff}.note{font:12px monospace;white-space:pre-wrap;min-height:155px;color:#c5d4de}@media(max-width:900px){#grid{grid-template-columns:1fr}}</style><h1>Genuine professional counterattacks</h1><p>Same observed football from fixed German cameras, entire preceding possession through actual source resolution. Two shadows independently replace one defender, with the other 21 and ball fixed. Gold is our player; teal the actual defenders; orange the actual attackers. No actual counterfactual contact or team's outcome. Data shown at original clock and full-pitch scale. Raw thoughts retained separately.</p><select id="sel"></select> <button id="play">Play</button> <b id="time"></b><input id="slider" type="range" step="1" min="0" value="0"><p id="info"></p><div id="grid"></div><script>const D=DATA,sel=document.querySelector('#sel'),time=document.querySelector('#time'),sl=document.querySelector('#slider'),grid=document.querySelector('#grid');Object.keys(D).forEach(k=>sel.add(new Option('Source '+k+' — '+D[k].meta.match,k)));['Professional source','Shadow 1: same other 21','Shadow 2: same other 21'].forEach(v=>grid.insertAdjacentHTML('beforeend','<div class="card"><b>'+v+'</b><canvas width="630" height="408"></canvas><pre class="note"></pre></div>'));let i=0,playing=false;function draw(){let d=D[sel.value],R=d.real,m=d.meta;sl.max=R.us.length-1;i=Math.min(i,+sl.max);sl.value=i;let t=i/5;time.textContent=t.toFixed(1)+'s  |  loss '+m.turn_t.toFixed(1)+'s';document.querySelector('#info').textContent=(t<m.turn_t?'Prior own phase':R.phase[i]===1?'Opposition phase':'Defending side phase')+'  •  endpoint '+m.end_reason+'  •  source frames '+R.holders.length;[...grid.querySelectorAll('canvas')].forEach((can,j)=>{let u=R.us[i].map(x=>x.slice()),v=R.them[i],sh=j?d.shadows[j-1]:null;if(sh){let z=Math.min(sh.x.length-1,2*i);u[sh.who]=[sh.x[z][sh.who],sh.y[z][sh.who]]}let x=can.getContext('2d'),w=630,h=408;x.clearRect(0,0,w,h);x.strokeStyle='#90a59a';x.strokeRect(0,0,w,h);x.strokeRect(0,83,99,242);x.strokeRect(w-99,83,99,242);x.beginPath();x.moveTo(w/2,0);x.lineTo(w/2,h);x.stroke();x.beginPath();x.arc(w/2,h/2,54.9,0,7);x.stroke();u.concat(v).forEach((p,k)=>{let own=k<11,id=own?k:k-11,sim=sh&&own&&id===sh.who,cb=own&&m.cb_slots.includes(id),co=sim?'#ffcf56':own?'#63e5ff':'#ffad59';x.fillStyle=co;x.beginPath();x.arc(p[0]*6,p[1]*6,cb?7:5,0,7);x.fill();if(cb){x.font='11px system-ui';x.fillText(m.our_pos[id],p[0]*6+7,p[1]*6-7)}});let b=R.ball[i];x.fillStyle='white';x.beginPath();x.arc(b[0]*6,b[1]*6,4,0,7);x.fill();let pre=can.nextElementSibling;if(!sh){pre.textContent='Recorded holder proxy: '+R.holders[i]+'\nNo access to professional thoughts.\nSource pitch 105×68m, original tracking 5Hz.';return}let n=sh.notes.filter(n=>n.t<=t).at(-1);if(!n){pre.textContent='No thought recorded yet';return}let c=n.chosen;pre.textContent=m.our_pos[sh.who]+' | thought '+n.t+'s\nperceived holder '+n.holder+' | ball age '+n.ball_age+'s\nchosen target '+c[2]+','+c[3]+' pace '+c[4]+'\nworth '+c[5]+' gain '+c[6]+' price '+c[7]+' effort '+c[8]+'\nactual vx/vy '+n.self.slice(2)+' | facing '+n.face+'\nretained '+n.kept+' doubt '+n.doubt+' / '+n.sure;})}sel.onchange=()=>{i=0;draw()};sl.oninput=()=>{i=+sl.value;draw()};document.querySelector('#play').onclick=e=>{playing=!playing;e.target.textContent=playing?'Pause':'Play'};setInterval(()=>{if(playing){i=i<+sl.max?i+1:0;draw()}},200);draw();</script>'''
pathlib.Path('Counterattack Full Passage Review.html').write_text(template.replace('DATA',json.dumps(D,separators=(',',':')),1))
# Render contact sheets selected actual examples: deeper-start urgency and professional anticipation.
for id,k in [(197,2),(179,2),(36,3),(158,2),(225,2),(25,2),(130,3)]:
 q=read(id);m=q['meta'];r=q['real'];sh=next(s for s in q['shadows'] if s['who']==k);z=next(x for x in R if x['id']==id and x['who']==k);start=m['turn_t'];event=z.get('first_exposure',max(start,m['seconds']-2));times=sorted({0.,max(0,start-1),start,min(m['seconds'],start+1.5),event,m['seconds']})
 fig,axes=plt.subplots(len(times),2,figsize=(11,2.7*len(times)),facecolor='#17202a')
 for n,t in enumerate(times):
  i=min(len(r['us'])-1,round(t*5))
  for j in range(2):
   ax=axes[n,j];ax.set_facecolor('#163b30');ax.set_xlim(0,105);ax.set_ylim(0,68);ax.set_aspect('equal');ax.add_patch(Rectangle((0,0),105,68,fill=False,edgecolor='#9bbbad'));ax.add_patch(Rectangle((0,13.85),16.5,40.3,fill=False,edgecolor='#9bbbad'));ax.add_patch(Rectangle((88.5,13.85),16.5,40.3,fill=False,edgecolor='#9bbbad'));ax.add_patch(Circle((52.5,34),9.15,fill=False,edgecolor='#9bbbad'));ax.axvline(52.5,color='#9bbbad');ax.set_xticks([]);ax.set_yticks([])
   u=np.array(r['us'][i]);v=np.array(r['them'][i]);f=min(range(len(sh['t'])),key=lambda z:abs(sh['t'][z]-t))
   if j:u[k]=[sh['x'][f][k],sh['y'][f][k]]
   ax.scatter(u[:,0],u[:,1],color='#63e5ff',s=20);ax.scatter(v[:,0],v[:,1],color='#ffad59',s=20)
   for p in m['cb_slots']:
    col='#ffcf56' if j and p==k else '#63e5ff';ax.scatter(*u[p],color=col,s=44);ax.text(u[p,0]+2,u[p,1]+2,m['our_pos'][p],color=col,fontsize=8)
   ax.scatter(*r['ball'][i][:2],color='white',s=12);ax.set_title(('Real source' if j==0 else 'Individual shadow')+f'   {t:.1f}s',color='white')
 fig.suptitle(f'Source {id} | {m["match"]} | {m["our_pos"][k]} | loss at {start:.1f}s',color='white',fontsize=16,y=.995);fig.tight_layout(rect=(0,0,1,.98));fig.savefig(f'case-{id}-{k}.png',dpi=100,facecolor=fig.get_facecolor());plt.close(fig)
print('Visual cases',ids)
