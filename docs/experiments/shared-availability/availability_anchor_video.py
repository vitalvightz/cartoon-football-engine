from PIL import Image,ImageDraw,ImageFont
import gzip,json,sys,pathlib,subprocess,numpy as np,bisect,math
W,H=1080,1350
BG='#101b26';PITCH='#193e31';LINE='#94b5a5';TEAL='#61e6fa';ORANGE='#ffad67';GOLD='#ffdb77';WHITE='#f6f8fc';MUTED='#aebfc9';PURPLE='#d7b9ff'
FONT={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n) for n in (18,20,22,24,26,28,30,32,34)}
BOLD={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n) for n in (20,22,24,26,28,30,32,34)}
for arg in sys.argv[1:]:
 c,k=map(int,arg.split(':'));group='settled' if c>=1000 else 'counter';q=json.load(gzip.open(f'{"../counterattack-audit/traces" if group=="counter" else "settled-base/traces"}/{c:04}.json.gz'));m=q['meta'];r=q['real']
 versions=[q]+[json.load(gzip.open(f'{v}-{group}/traces/{c:04}.json.gz'))for v in ['availability-helper-select','availability-helper-anchor']]
 shadows=[next(s for s in d['shadows']if s['who']==k)for d in versions];times=[[n['t']for n in a['notes']]for a in shadows]
 schedule=sorted({round(t,5) for ts in times for t in ts})
 def frame(t,paused=False):
  im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
  def tx(x,y,s,n=22,color=WHITE,b=False):d.text((x,y),str(s),font=(BOLD if b else FONT)[n],fill=color)
  i=min(len(r['ball'])-1,int(math.floor(t*5+1e-6)))
  tx(18,13,f'CASE {c}   |   {m["our_pos"][k]}   |   SOURCE {t:.2f}s / {m["seconds"]:.1f}s',30,WHITE,True)
  tx(18,53,f'{m["match"]}   |   Actual source frame {i/5:.1f}s   |   '+('THOUGHT PAUSE' if paused else 'PLAY'),22,MUTED)
  for j in range(4):
   x=18+(j%2)*526;y=100+(j//2)*583;w=510;h=w*68/105;xx=lambda v:x+v*w/105;yy=lambda v:y+42+(68-v)*w/105
   title=['PROFESSIONAL TRACKING','OUR BASELINE','PREVIOUS HELPER','ACTUAL-TIME HELPER'][j]
   tx(x,y,title,24,TEAL if j==0 else GOLD,True)
   d.rectangle((x,y+42,x+w,y+42+h),fill=PITCH,outline=LINE,width=2)
   for a,b,z,e in [(0,13.85,16.5,54.15),(88.5,13.85,105,54.15)]:d.rectangle((xx(a),yy(e),xx(z),yy(b)),outline=LINE,width=2)
   d.line((xx(52.5),yy(0),xx(52.5),yy(68)),fill=LINE,width=2)
   d.ellipse((xx(43.35),yy(43.15),xx(61.65),yy(24.85)),outline=LINE,width=2)
   u=[p[:]for p in r['us'][i]];v=[p[:]for p in r['them'][i]];ball=r['ball'][i];n=None
   if j:
    s=shadows[j-1];ts=times[j-1];ni=bisect.bisect_right(ts,t+1e-4)-1;n=s['notes'][ni] if ni>=0 else None
    z=max(0,min(len(s['t'])-1,bisect.bisect_right(s['t'],t+1e-4)-1));u[k]=[s['x'][z][k],s['y'][z][k]]
    if paused and n and abs(n['t']-t)<.001:
     u=[p[:2]for p in n['actual'][:11]];v=[p[:2]for p in n['actual'][11:]];ball=n['actual_ball'][:2]
    px,py=r['us'][i][k];d.ellipse((xx(px)-11,yy(py)-11,xx(px)+11,yy(py)+11),outline=TEAL,width=2)
    if n:
     a,b=n['chosen'][2:4];d.line((xx(u[k][0]),yy(u[k][1]),xx(a),yy(b)),fill=GOLD,width=2)
     a,b=n['place'];d.rectangle((xx(a)-6,yy(b)-6,xx(a)+6,yy(b)+6),outline=PURPLE,width=2)
   for z,p in enumerate(u+v):
    color=GOLD if j and z==k else TEAL if z<11 else ORANGE;rr=10 if z==k else 5;d.ellipse((xx(p[0])-rr,yy(p[1])-rr,xx(p[0])+rr,yy(p[1])+rr),fill=color,outline=BG,width=1)
    if z in m['cb_slots']:tx(xx(p[0])+8,yy(p[1])-23,m['our_pos'][z],18,color)
   d.ellipse((xx(ball[0])-5,yy(ball[1])-5,xx(ball[0])+5,yy(ball[1])+5),fill=WHITE)
   yy0=y+42+h+10
   if j and n:
    a=n['chosen'];hld=n['perceived_holder'];holder='Loose/unknown' if hld<0 else ('Ours '+m['our_pos'][hld] if hld<11 else 'Opp '+m['their_pos'][hld-11])
    tx(x,yy0,f'Thought {n["t"]:.3f}s | {holder}',22,GOLD,True)
    tx(x,yy0+32,f'Target ({a[2]:.1f},{a[3]:.1f}) | Pace {a[4]:.2f}',22)
    tx(x,yy0+62,f'Role ({n["place"][0]:.1f},{n["place"][1]:.1f})',22,PURPLE)
    tx(x,yy0+92,f'Gain {1000*a[6]:+.1f}  Price {1000*a[7]:+.1f}  Effort {1000*a[8]:.1f}',20)
    tx(x,yy0+120,f'Raw {1000*a[5]:+.1f} | Kept old choice: '+('yes'if n['kept'] else 'no'),20)
   elif j:tx(x,yy0,'First thought not yet made.',22,MUTED)
   else:
    tx(x,yy0,'Actual recorded players and ball.',22,TEAL,True)
    tx(x,yy0+34,'No professional private thoughts known.',20,MUTED)
    tx(x,yy0+64,'Gold = our independent substituted CB.',20)
    tx(x,yy0+94,'Purple = role reference; gold line = target.',20)
    tx(x,yy0+124,'Values ×1000, not a probability of success.',20)
  tx(18,1264,'Same recorded 21 players and ball in each independent shadow.',22,MUTED)
  tx(18,1296,'Actual scheduled thoughts; no joint alternative match outcome.',22,MUTED)
  return im
 out=f'Final shared availability comparison {c}-{k}.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
 at=0;count=0
 for i in range(len(r['ball'])):
  t=i/5
  while at<len(schedule) and schedule[at]<=t+1e-5:
   data=frame(schedule[at],True).tobytes()
   for _ in range(7):p.stdin.write(data);count+=1
   at+=1
  data=frame(t).tobytes()
  for _ in range(2):p.stdin.write(data);count+=1
 p.stdin.close();assert p.wait()==0;print(out,count,count/10)
