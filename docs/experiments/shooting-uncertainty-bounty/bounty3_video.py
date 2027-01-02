"""Synchronized professional tracking and actual native replay traces; no invented movement."""
import gzip,json,sys,subprocess,bisect,math
from PIL import Image,ImageDraw,ImageFont
W,H=1560,720; BG='#101b26';WHITE='#f6f8fc';MUTED='#a9bacb';GOLD='#ffe080';BLUE='#5fe0ec';ORANGE='#ffa66c'
FONT={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)for n in (16,18,20,23,26,30)}
K=['Hold/move','Tackle','Pass','Cross','Carry','Shoot']
S=['out of view','hidden','not taken in','taken in']
def get(root,id):return json.load(gzip.open(f'{root}/{id}.json.gz'))
def draw(id,phase):
 a,b=get('bounty3-trace-base',id),get('bounty3-trace-candidate',id)
 q=a['case'];k=q['k'];real=a['real'];start=0 if phase=='shadow' else q['cut']-q['a']
 ra,rb=a[phase],b[phase];frames=[r['frames'] for r in (ra,rb)];notes=[r['notes'] for r in (ra,rb)]
 out=f'Bounty 3 - {id} - {phase}.mp4'
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
 n=max(map(len,frames));times=[[x['t']for x in z]for z in notes]
 for i in range(n):
  t=i/10
  im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
  def txt(x,y,s,size=20,c=WHITE):d.text((x,y),str(s),font=FONT[size],fill=c)
  txt(20,12,f'SHOOTING UNDER UNCERTAINTY | {t:.1f}s | learning event {id[-5:]}',30)
  txt(20,48,'Gold = selected attacker; hollow white = perceived keeper; circle = current position uncertainty (1 SD).',20,MUTED)
  for j in range(3):
   x=20+j*516;y=126;w=488;h=316
   X=lambda a:x+a*w/105;Y=lambda a:y+(68-a)*h/68
   label=['PROFESSIONAL TRACKING','BASELINE','UNCERTAINTY CANDIDATE'][j];txt(x,86,label,26,GOLD if j==2 else WHITE)
   d.rectangle((x,y,x+w,y+h),fill='#193b32',outline='#8aa79b',width=2)
   for l,u,r,v in ((0,13.85,16.5,54.15),(88.5,13.85,105,54.15),(0,24.84,5.5,43.16),(99.5,24.84,105,43.16)):d.rectangle((X(l),Y(v),X(r),Y(u)),outline='#8aa79b',width=1)
   d.line((X(52.5),Y(0),X(52.5),Y(68)),fill='#8aa79b',width=1)
   d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline='#8aa79b',width=1)
   for goal in (0,105):d.line((X(goal),Y(37.66),X(goal),Y(30.34)),fill=WHITE,width=3)
   m=None
   if j==0:
    fi=start+int(t*5+1e-8)
    if fi>=len(real['ball']):
     txt(x+35,y+145,'Recorded phase resolved',23); continue
    points=real['us'][fi]+real['them'][fi];px,py=real['ball'][fi][:2]
   else:
    f=frames[j-1][min(i,len(frames[j-1])-1)];points=list(zip(f[5],f[6]));px,py=f[1:3]
    idx=bisect.bisect_right(times[j-1],f[0]+.0001)-1
    if idx>=0:m=notes[j-1][idx]
   for k0,(u,v) in enumerate(points):
    color=GOLD if k0==k else BLUE if k0<11 else ORANGE;r=8 if k0 in (0,11,k) else 4
    d.ellipse((X(u)-r,Y(v)-r,X(u)+r,Y(v)+r),fill=color,outline=BG)
   d.ellipse((X(px)-4,Y(py)-4,X(px)+4,Y(py)+4),fill=WHITE)
   if j==0:
    et=(q['event']-q['a']-start)/5
    txt(x,461,f'Recorded shot at {et:.1f}s | {q["distance"]:.1f}m',20)
    txt(x,491,f'xG {100*(q["xg"] or 0):.1f}% | {q["outcome"]}',20,MUTED)
    txt(x,521,'Player thoughts are not available.',18,MUTED)
   if m:
    o=m['chosen'];ku,kv=m['seen'][11];sd=m['unsure'][11]
    cx,cy=X(ku),Y(kv);rad=min(sd*w/105,120);d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline='#efefef',width=2);d.ellipse((cx-4,cy-4,cx+4,cy+4),outline=WHITE,width=2)
    d.line((X(points[k][0]),Y(points[k][1]),X(o[2]),Y(o[3])),fill=GOLD,width=2)
    shot=next((v for v in m['options']if v[0]==5),None)
    alt=max((v for v in m['options']if v[0]!=5),key=lambda v:v[6],default=None)
    txt(x,458,f'Thought {m["t"]:.2f}s: {K[o[0]]}',23,GOLD)
    txt(x,488,f'Keeper perceived ({ku:.1f}, {kv:.1f}) | SD {sd:.2f}m',18)
    txt(x,515,f'Last clear look {m["age"][11]:.2f}s | {S[min(3,max(0,m["sight"][11]))]}',18,MUTED)
    if shot:txt(x,546,f'Shot: {100*shot[4]:.1f}% chance | raw {shot[6]*1000:.2f}',20)
    else:txt(x,546,'No shot offered in current menu',20,MUTED)
    if alt:txt(x,574,f'Best other: {K[alt[0]]} | raw {alt[6]*1000:.2f}',20)
    txt(x,604,f'Chosen raw gain {o[6]*1000:.2f}',18)
  txt(20,660,('SHADOW: only the selected attacker is autonomous; the other 21 players and ball follow recorded paths.' if phase=='shadow' else 'LIVE: all 22 players and the ball are autonomous from the identical recorded reception, velocity and seed.'),20)
  txt(20,688,'Raw values ×1000. Actual goal outcomes are not inferred from the shadow decisions.',18,MUTED)
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0;print(out,flush=True)
if __name__=='__main__':draw(sys.argv[1],sys.argv[2])
