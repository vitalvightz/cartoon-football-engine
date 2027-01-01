"""Render exact source and shadow frames, with pauses at every actual scheduled thought.
No interpolation, no movement reruns, no inference about human thought. Native Notes and exact diagnostic print only."""
from PIL import Image,ImageDraw,ImageFont
import json,gzip,sys,subprocess,pathlib,numpy as np,bisect,math,csv
W,H=1080,1680; BG='#111b25'; PANEL='#1d2a35'; LINE='#9ab7a9'; TEAL='#62e6f7'; ORANGE='#ffac68'; GOLD='#ffda70'; WHITE='#f5f8fa'; MUTED='#aebfc9'; PITCH='#193d32'; PURPLE='#d3b8ff'
FONT={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)for n in (19,22,24,25,26,27,28,30,32,34,36,40)}
BOLD={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)for n in (22,24,26,28,30,32,34,36,40)}
for arg in sys.argv[1:]:
 case,k=map(int,arg.split(':')); sub='thought-diag-settled' if case>=1000 else 'thought-diag-counter'; q=json.load(gzip.open(f'{sub}/traces/{case:04d}.json.gz'));m=q['meta'];r=q['real'];s=next(a for a in q['shadows']if a['who']==k);N=s['notes']; times=[a['t']for a in N]; opt={};disc={}
 for l in open(f'{sub}/{case}.log'):
  p=l.strip().split(',')
  if p[0] not in ('OPTION','DISC'):continue
  try:z=list(map(float,p[1:]));
  except:continue
  if int(z[1])!=k:continue
  zkey=round(z[0],4)
  if p[0]=='OPTION':opt.setdefault(zkey,[]).append(z[2:])
  else:disc[zkey]=z[2:]
 def record(n):
  key=min(disc,key=lambda x:abs(x-n['t'])); return (disc[key],opt.get(key,[])) if abs(key-n['t'])<.0001 else ([n['perceived_holder'],1,None,None,None,None,None,n['place'][0]],[])
 def role(w):
  if w<0:return 'No holder / loose'
  if w<11:return 'Our '+m['our_pos'][w]
  if w<22:return 'Opp '+m['their_pos'][w-11]
  return 'Ball'
 def brief(o,n):
  kind=int(o[0]);ax=n['actual'][k][0];x=o[2]
  return {1:'Win ball',2:'Pass',3:'Cross',4:'Carry',5:'Shoot'}.get(kind,'Advance' if x>ax+.5 else 'Retreat' if x<ax-.5 else 'Stay/adjust')
 def matchopt(o,records):
  cands=[a for a in records if int(a[0])==int(o[0]) and abs(a[1]-o[2])<.0001 and abs(a[2]-o[3])<.0001]
  if not cands:return None
  return min(cands,key=lambda a:abs(a[3]-o[4])+abs(a[6]-o[6])*100)
 def menu_rows(n):
  options=n['options']; ix=n['choice']; groups=[('Chosen menu',ix),('Best raw',max(range(len(options)),key=lambda j:options[j][5]))]
  for label,cond in [('Advance',lambda a:a[0]==0 and a[2]>n['actual'][k][0]+.5),('Retreat',lambda a:a[0]==0 and a[2]<n['actual'][k][0]-.5),('Stay/adjust',lambda a:a[0]==0 and abs(a[2]-n['actual'][k][0])<=.5)]:
   inds=[j for j,a in enumerate(options)if cond(a)]
   if inds:groups.append((label,max(inds,key=lambda j:options[j][5])))
   else:groups.append((label,None))
  return groups
 def rowtxt(v):return f'{1000*v:+.1f}'
 def point(v):return f'{v[0]:.1f}, {v[1]:.1f}'
 def card(d,x,y,w,h,title):d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill=PANEL); d.text((x+12,y+8),title,font=BOLD[28],fill=GOLD)
 def render(t,i,nn,freeze=False):
  n=N[nn] if nn>=0 else None; prev=N[nn-1]if nn>0 else None;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
  def tx(x,y,v,size=28,col=WHITE,b=False):d.text((x,y),str(v),font=(BOLD if b else FONT)[size],fill=col)
  tx(22,18,f'CENTRE-BACK  |  CASE {case}',34,WHITE,True);tx(22,58,f'Real play {t:.2f}s / {m["seconds"]:.1f}s   •   '+('OWN PHASE' if r['phase'][i]==0 else 'OPPOSITION PHASE'),27)
  tx(22,94,f'{m["match"]}  |  Source frame {i/5:.1f}s  |  Phase boundary {m["turn_t"]:.1f}s',24,MUTED)
  for j in range(2):
   x=22+525*j;y=175;w=510;h=w*68/105;X=lambda a:x+a*w/105;Y=lambda a:y+(68-a)*w/105
   tx(x,138,'REAL FOOTBALL' if j==0 else 'OUR CB (BASELINE)',26,TEAL if j==0 else GOLD,True)
   d.rectangle((x,y,x+w,y+h),fill=PITCH,outline=LINE,width=2)
   for a,b,c,e in [(0,13.85,16.5,54.15),(88.5,13.85,105,54.15),(0,24.84,5.5,43.16),(99.5,24.84,105,43.16)]:d.rectangle((X(a),Y(e),X(c),Y(b)),outline=LINE,width=2)
   d.line((X(52.5),Y(0),X(52.5),Y(68)),fill=LINE,width=2);d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline=LINE,width=2)
   u=[a[:]for a in r['us'][i]];v=r['them'][i];ba=r['ball'][i]
   if j:
    if freeze and n:
     u=[a[:2]for a in n['actual'][:11]];v=[a[:2]for a in n['actual'][11:]];ba=n['actual_ball'][:2]
    else:
     z=min(i*2,len(s['t'])-1);u[k]=[s['x'][z][k],s['y'][z][k]]
    px,py=r['us'][i][k];d.ellipse((X(px)-10,Y(py)-10,X(px)+10,Y(py)+10),outline=TEAL,width=2)
    if n:
     cx,cy=n['chosen'][2:4];d.line((X(u[k][0]),Y(u[k][1]),X(cx),Y(cy)),fill=GOLD,width=3);d.line((X(cx)-5,Y(cy),X(cx)+5,Y(cy)),fill=GOLD,width=3);d.line((X(cx),Y(cy)-5,X(cx),Y(cy)+5),fill=GOLD,width=3)
     px,py=n['place'];d.rectangle((X(px)-5,Y(py)-5,X(px)+5,Y(py)+5),outline=PURPLE,width=2)
   for z,a in enumerate(u+v):
    col=GOLD if j and z==k else TEAL if z<11 else ORANGE;rr=10 if z==k else 5;xx,yy=X(a[0]),Y(a[1]);d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=col,outline=BG,width=1)
    if z==k:tx(int(xx+9),int(yy-24),m['our_pos'][k],22,col,True)
   xx,yy=X(ba[0]),Y(ba[1]);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=WHITE,outline=BG,width=1)
  tx(22,512,'Teal: real defenders  |  Orange: opponents  |  Gold: ours',22,MUTED)
  tx(22,542,'White ball; gold target; purple role. Same other 21 + ball fixed.',22,MUTED)
  if n is None:tx(22,600,'First thought has not happened yet.',34);return im
  D,O=record(n); h=int(n['perceived_holder']);side=int(D[1]);p,pw,tm,tu,tt=D[2:7];c=n['chosen']; menu=n['options'][n['choice']]; cho=matchopt(c,O)
  rr=np.asarray(n['risk']);ridx=int(np.argmax(rr));threat=11+ridx;known=rr[ridx]>0;fc=np.asarray(n['forecast']);f0=n['next_holder'][0];f1=n['next_holder'][1]
  card(d,20,582,1040,234,'1  WHAT HE SEES / REMEMBERS')
  tx(34,622,f'Holder: {role(h)}  |  Ball seen {n["ball_age"]:.2f}s ago',28)
  tx(34,658,f'Ball at ({point(n["ball"])})  |  role side: '+('own' if side>0 else 'opposition'),27)
  if known:
   tx(34,694,f'Threat: {role(threat)}  |  pass value {rr[ridx]*1000:.1f} (×1000)',27)
   tx(34,730,f'Seen {n["age"][threat]:.2f}s ago; position doubt {n["unsure"][threat]:.1f}m',26)
   pth=np.array([n['risk_x'][ridx],n['risk_y'][ridx]]);ds=[(np.linalg.norm(np.asarray(n['seen'][z])-pth),z)for z in range(1,11)if z!=k and n['playing'][z]]
   if ds:
    dist,z=min(ds);tx(34,766,f'Nearest perceived teammate to pass: {role(z)}, {dist:.1f}m (geometry)',24,MUTED)
  else:
   tx(34,702,'No receiver-risk value logged in this thought.',27,MUTED)
   if h==k:tx(34,742,'Source assigns holder to this slot; no shadow contact simulated.',24,GOLD)
  card(d,20,830,1040,232,'2  WHAT HE EXPECTS')
  tx(34,870,'On-ball brain branch: no off-ball race weight evaluated' if p is None else f'Own-side race weight: {p*100:.0f}% (without him)  /  {pw*100:.0f}% (with him)' if h<0 else f'Holder known: own-side weight {p*100:.0f}%',27)
  tx(34,906,'No off-ball reach/hold values for this decision' if tm is None else f'Predicted reach: self {tm:.2f}s  |  mate {tu:.2f}s  |  opp {tt:.2f}s',27)
  met=(tu if f0<11 else tt) if h<0 and f0>=0 else 0; early,late=n['when'];tx(34,942,f'Holders at {max(early,met):.1f}/{max(late,met):.1f}s: {role(f0)} / {role(f1)}',25)
  if f0>=0 and f1>=0 and len(fc)==44:tx(34,977,f'Holder location: ({point(fc[f0])}) → ({point(fc[22+f1])})',25)
  else:tx(34,977,'Future holder location unavailable.',25,MUTED)
  tx(34,1012,f'Role reference ({point(n["place"])})  |  actually at ({point(n["actual"][k])})',25)
  card(d,20,1074,1040,330,'3  OPTIONS HE ACTUALLY SCORED  (×1000)')
  # table columns with scores signed; felt before persistence, exact menu
  cols=[34,265,400,492,584,676,768,865,970]
  for x,label in zip(cols,['Option','Target x','Pace*','Gain','Price','Effort','Raw','Felt','Hold']):tx(x,1116,label,22,MUTED,True)
  for l,(label,ix) in enumerate(menu_rows(n)):
   yy=1150+35*l
   if ix is None:tx(34,yy,label+': unavailable',24,MUTED);continue
   o=n['options'][ix];a=matchopt(o,O);hold=f'{a[4]*100:.0f}/{a[5]*100:.0f}'if a else 'n/a';vals=[label,f'{o[2]:.1f}',f'{o[4]:.2f}',rowtxt(o[6]),rowtxt(o[7]),rowtxt(o[8]),rowtxt(o[5]),rowtxt(n['felt'][ix]),hold];co=GOLD if ix==n['choice'] else WHITE
   for x,val in zip(cols,vals):tx(x,yy,val,22,co)
  tx(34,1330,f'Doubt {n["doubt"]:.2f} / switch threshold {n["sure"]:.2f}  |  kept older option: '+('yes' if n['kept'] else 'no'),25)
  tx(34,1364,'Delay: credit at movement horizons (%). Pace* for tackle = win chance.',22,MUTED)
  card(d,20,1418,1040,210,'4  ACTUAL CHOICE & WHAT CHANGED')
  tx(34,1458,f'{brief(c,n)} ({point(c[2:4])}); '+('win chance' if c[0]==1 and h>=11 else 'pace')+f' {c[4]:.2f} | raw {rowtxt(c[5])}',30,GOLD,True)
  tx(34,1497,f'Gain {rowtxt(c[6])}  Price {rowtxt(c[7])}  Effort {rowtxt(c[8])}  (same scale)',26)
  if prev:
   dd,_=record(prev);old=prev['chosen'];tx(34,1533,f'From prior: target x {old[2]:.1f}→{c[2]:.1f}; role x {prev["place"][0]:.1f}→{n["place"][0]:.1f}',25)
   tx(34,1569, f'Holder {role(prev["perceived_holder"])} → {role(h)}' if p is None or dd[2] is None else f'First-to-ball {dd[2]*100:.0f}%→{p*100:.0f}%; holder {role(prev["perceived_holder"])} → {role(h)}',22,MUTED)
  else:tx(34,1533,'First decision in this recorded source passage.',26,MUTED)
  tx(22,1642,f'Thought {nn+1}/{len(N)} at {n["t"]:.3f}s  |  '+('PAUSED thought' if freeze else 'Moving'),24,GOLD,True)
  return im
 out=f'CB actual thoughts {case}-{k}.mp4';proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
 last=-1;written=0
 for i in range(len(r['us'])):
  t=i/5;nn=bisect.bisect_right(times,t+1e-8)-1
  for z in range(last+1,nn+1):
   nt=N[z]['t'];j=max(0,min(len(r['us'])-1,int(math.floor(nt*5+1e-8))));im=render(nt,j,z,True);data=im.tobytes()
   for _ in range(15):proc.stdin.write(data);written+=1
   if abs(nt-5.48)<.13:im.save(f'checked-{case}-{k}.png')
  last=nn;im=render(t,i,nn);data=im.tobytes()
  for _ in range(2):proc.stdin.write(data);written+=1
 proc.stdin.close();assert proc.wait()==0;print(out,'frames',written,'duration',written/10, 'bytes',pathlib.Path(out).stat().st_size)
