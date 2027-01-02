"""Complete ordinary live passage; exact same-state alternatives displayed only where actually evaluated."""
import gzip,json,math,subprocess,bisect
from PIL import Image,ImageDraw,ImageFont
W,H=1360,790;BG='#101b26';WHITE='#f6f8fc';MUTED='#b4c5cc';GOLD='#ffdc7a';BLUE='#56deef';ORANGE='#ffa665'
F={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)for n in (18,20,22,26,29)}
seed=8621270
A=[json.load(gzip.open(f'bounty3-ordinary-traces/{seed}-{k}.json.gz'))for k in ('base','candidate')]
start=70.7;end=88.1
K=['Move','Win/pursue','Pass','Cross','Carry','Shoot'];EV={1:'Kick',2:'Control',3:'Loss',4:'Tackle won',5:'Tackle missed',6:'Save',7:'Catch',8:'Goal',9:'Wide',10:'Out',11:'Offside',12:'Blocked',13:'Shout'}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart','Bounty 3 - ordinary adverse passage 8621270.mp4'],stdin=subprocess.PIPE)
for i in range(int(round(start*10)),int(round(end*10))+1):
 t=i/10;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 def txt(x,y,s,n=20,c=WHITE):d.text((x,y),str(s),font=F[n],fill=c)
 txt(18,12,f'ORDINARY MATCH 8621270 | {t:.1f}s',29)
 txt(18,47,'Both are live matches from the same seed; situations have diverged before this phase.',20,MUTED)
 for j,r in enumerate(A):
  x=18+670*j;y=117;w=652;h=w*68/105
  X=lambda a:x+a*w/105;Y=lambda a:y+(68-a)*h/68
  txt(x,82,['MAINN: INDEPENDENT MATCH','BOUNTY 3: INDEPENDENT MATCH'][j],26,GOLD if j else WHITE)
  d.rectangle((x,y,x+w,y+h),fill='#193d32',outline='#8aa79b',width=2)
  for l,u,r0,v in ((0,13.85,16.5,54.15),(88.5,13.85,105,54.15),(0,24.84,5.5,43.16),(99.5,24.84,105,43.16)):d.rectangle((X(l),Y(v),X(r0),Y(u)),outline='#8aa79b',width=1)
  d.line((X(52.5),Y(0),X(52.5),Y(68)),fill='#8aa79b',width=1)
  d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline='#8aa79b',width=1)
  f=r['frames'][min(i,len(r['frames'])-1)]
  for k,(u,v) in enumerate(zip(f[5],f[6])):
   focus=j==1 and k in (11,13,16,21,9);color=GOLD if focus else BLUE if k<11 else ORANGE;rad=8 if focus or k in (0,11) else 5
   d.ellipse((X(u)-rad,Y(v)-rad,X(u)+rad,Y(v)+rad),fill=color,outline=BG)
   if focus:txt(X(u)+8,Y(v)-14,str(k),18,GOLD)
  d.ellipse((X(f[1])-4,Y(f[2])-4,X(f[1])+4,Y(f[2])+4),fill=WHITE)
  events=[e for e in r['events']if start<=e[0]<=t][-3:]
  yy=int(y+h)+8
  txt(x,yy,f'Actual ball holder: {f[4] if f[4]>=0 else "loose"}',20)
  for z,e in enumerate(events):
   label=EV.get(e[1],str(e[1]));label='Shot'if e[1]==1 and e[4]==5 else label
   txt(x,yy+27+z*27,f'{e[0]:.2f}s {label} | player {e[2]}',18,MUTED)
 if t>=85.7:
  txt(20,660,'Same-state diagnostic at 85.725 / 85.767:',22,GOLD)
  txt(20,690,'Players 21 and 16 both perceive a loose ball; actual carrier is player 9. Candidate pursues; old brain would move/cover.',18)
  txt(20,716,'They start 29m / 17m away and remain 24m / 14m away at shot time. Actual failed tackles: both brains chose the same.',18)
  txt(20,744,'The shot goes wide at 87.99s. This is a perception / collective cover limitation worth retaining, not proof of six extra bad tackles.',18,MUTED)
 else:
  txt(20,690,'Follow the entire passage: previous shot/transition, keeper advances to aerial ball, then opposing attack.',20,MUTED)
  txt(20,722,'Gold shows the focal attacker and defenders. The comparison uses actual native movement and events.',18,MUTED)
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
