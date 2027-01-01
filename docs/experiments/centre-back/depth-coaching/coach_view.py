"""Small visual contact sheet of actual practice-pitch trajectories, not a simulator."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
def plot(a,b,path,title):
    W,H=1000,855; im=Image.new('RGB',(W,H),'#101d19');d=ImageDraw.Draw(im)
    font=ImageFont.load_default(); bold=font
    d.text((20,12),title,fill='white',font=bold);d.text((20,28),'Yellow ring = coached defender; red = opposition; ball = white. Goal defended to left.',fill='#dde2db',font=font)
    for row,t in enumerate((0,2,4)):
      for c,(label,r) in enumerate((('BASE',a),('EXPERIMENT',b))):
        x0=20+c*490;y0=60+row*260;scale=6.8; n=round(t/.5);f=r['frames'][n]
        # 0-60m own half plus context; all players in viewport are actual.
        def pt(x,y):return (x0+x*scale,y0+y*3.25)
        d.rectangle((x0,y0,x0+60*scale,y0+68*3.25),outline='#a6bbac')
        d.rectangle((*pt(0,13.85),*pt(16.5,54.15)),outline='#a6bbac')
        d.line([pt(0,30.34),pt(-1,30.34),pt(-1,37.66),pt(0,37.66)],fill='#eeeeee',width=2)
        d.text((x0,y0-17),f'{label} · {t:.1f}s | holder {f[-1]} | CB x={f[1][r["player"]]:.1f}m',fill='white',font=font)
        for i in range(22):
          x,y=f[1][i],f[2][i]
          if not 0<=x<=60:continue
          p=pt(x,y);color='#4ecce8' if i<11 else '#f47e78'
          prev=[pt(z[1][i],z[2][i]) for z in r['frames'][:n+1] if 0<=z[1][i]<=60]
          if len(prev)>1:d.line(prev,fill=('#ffdb58' if i==r['player'] else '#486b69' if i<11 else '#6e4646'),width=2)
          d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=color,outline='black')
          if i==r['player']:d.ellipse((p[0]-8,p[1]-8,p[0]+8,p[1]+8),outline='#ffdb58',width=2)
          d.text((p[0]+6,p[1]-5),str(i),fill=color,font=font)
        if 0<=f[3]<=60:
          x,y=pt(f[3],f[4]);d.ellipse((x-3,y-3,x+3,y+3),fill='white',outline='black')
    im.save(path)
if __name__=='__main__':
    A=json.loads((ROOT/'base.json').read_text());B=json.loads((ROOT/sys.argv[1]).read_text())
    family=sys.argv[2];k=int(sys.argv[3]);a=next(r for r in A if r['family']==family and r['k']==k);b=next(r for r in B if r['family']==family and r['k']==k)
    plot(a,b,ROOT/sys.argv[4],family+' / variation '+str(k))
