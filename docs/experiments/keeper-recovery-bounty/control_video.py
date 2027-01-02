"""Exact live paired trajectories and actual scheduled thought captions; no smoothing or synthetic footage."""
import sys,json,subprocess,math,bisect
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
W,H=1080,960
F={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)for n in(18,20,24,28,32)}
B={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)for n in(20,24,28,32)}
data=[json.load(open('controls-'+v+'.json'))for v in ('base','candidate')];kinds=['MOVE','WIN','PASS','CROSS','CARRY','SHOOT'];events=['','KICKED','GOT','LOST','TACKLED','BEATEN','SAVED','CAUGHT','GOAL','WIDE','OUT','OFFSIDE','BLOCKED','SHOUT']
def draw(case,who,arg):
 rows=[q[case]for q in data];frames=[r['frames']for r in rows];thoughts=[[x for x in r['thoughts']if x[1]==who]for r in rows];times=[[x[0]for x in q]for q in thoughts]
 out=Path(f'Keeper recovery control {case} - player {who}.mp4')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
 for i in range(max(map(len,frames))):
  im=Image.new('RGB',(W,H),'#101b26');d=ImageDraw.Draw(im)
  def txt(x,y,s,n=24,col='#f6f8fc',bold=False):d.text((x,y),s,font=(B if bold else F)[n],fill=col)
  t=frames[0][min(i,len(frames[0])-1)][0]
  txt(18,12,f'CONTROL {case}: {arg} | {t:.2f}s',28,bold=True)
  txt(18,50,'Matched initial state and seed; actual live native simulation',20,'#adc4cb')
  for j,r in enumerate(rows):
   x=18+526*j;y=95;w=510;h=w*68/105;xx=lambda a:x+a*w/105; yy=lambda a:y+42+(68-a)*w/105
   txt(x,y,['MAINN BASELINE','PR #183 CANDIDATE'][j],24,'#ffdd7b',True)
   d.rectangle((x,y+42,x+w,y+42+h),fill='#17442e',outline='#9cc2a8',width=2)
   for u,v,a,b in [(0,13.85,16.5,54.15),(88.5,13.85,105,54.15)]:d.rectangle((xx(u),yy(b),xx(a),yy(v)),outline='#9cc2a8',width=2)
   d.line((xx(52.5),yy(0),xx(52.5),yy(68)),fill='#9cc2a8',width=2)
   f=frames[j][min(i,len(frames[j])-1)];X=f[-2];Y=f[-1]
   nidx=bisect.bisect_right(times[j],f[0]+.0001)-1;n=thoughts[j][nidx]if nidx>=0 else None
   if n:
    o=n[3];tx,ty=(105-o[2],68-o[3]) if who>=11 else (o[2],o[3]);d.line((xx(X[who]),yy(Y[who]),xx(tx),yy(ty)),fill='#ffff82',width=2)
   for k,(u,v) in enumerate(zip(X,Y)):
    color='#ffdd7b'if k==who else '#52def2'if k<11 else '#ffa463';radius=9 if k in (0,11,who)else 5
    d.ellipse((xx(u)-radius,yy(v)-radius,xx(u)+radius,yy(v)+radius),fill=color)
    if k%11==0:txt(xx(u)+8,yy(v)-20,'GK',18,color)
   d.ellipse((xx(f[1])-5,yy(f[2])-5,xx(f[1])+5,yy(f[2])+5),fill='white')
   z=int(y+42+h)+10
   if n:
    o=n[3];txt(x,z,f'Thought {n[0]:.3f}s | actor {who}',24,'#ffdd7b',True)
    txt(x,z+34,f'{kinds[o[0]]} to ({tx:.1f}, {ty:.1f})',24)
    txt(x,z+68,f'Value {o[5]*1000:+.2f} | Gain {o[6]*1000:+.2f}',20)
    txt(x,z+98,f'Price {o[7]*1000:+.2f} | Effort {o[8]*1000:.2f}',20)
   recent=[e for e in r['events'] if e[0]<=f[0]][-4:]
   txt(x,z+145,'Actual events',24,'#adc4cb',True)
   for a,e in enumerate(recent):txt(x,z+178+a*30,f'{e[0]:.2f}s {events[e[1]]} {e[2]} → {e[3]}',20)
  txt(18,868,'Values ×1000; model values are not calibrated intention probabilities.',20,'#adc4cb')
  txt(18,904,'Gold = observed actor. Both keepers are live autonomous players.',20,'#adc4cb')
  raw=im.tobytes()
  # 10Hz engine recorded frames; 2x slower for readable actual events.
  p.stdin.write(raw);p.stdin.write(raw)
 p.stdin.close();assert p.wait()==0;print(out)
if __name__=='__main__':draw(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
