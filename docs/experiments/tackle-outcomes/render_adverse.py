"""Synchronized full-pitch actual ordinary match passages from stored native traces."""
import json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
FONT={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n) for n in (18,20,22,26,32)}
W,H=1560,650; BG='#111b25'; BLUE='#6de1f3'; ORANGE='#ffa76b'; GOLD='#ffdb71'; WHITE='#f1f6f7'
LABEL=['Move / hold','Win ball','Pass','Cross','Carry','Shoot']
A,B,C=[json.load(open(p))for p in sys.argv[1:4]]
for seed,who,start,end in ((8600320,20,27.5,37.5),(8600171,13,56.5,64.5)):
    runs=[next(q for q in R if q['seed']==seed) for R in (A,B,C)]
    out=sys.argv[4]+f'-{seed}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(round(start*10)-10,round(end*10)):
        k=max(round(start*10),i); t=k/10
        im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
        def tx(x,y,txt,n=20,col=WHITE):d.text((x,y),str(txt),font=FONT[n],fill=col)
        tx(20,13,f"ACTUAL ARRIVAL TIMELINE  |  Ordinary match {seed}  |  {t:.1f}s",32)
        tx(20,56,"Identical seeds and teams. Gold = focal defender. All 22 paths and ball are actual simulation.",22)
        for j,r in enumerate(runs):
            x=20+j*516;y=145;w=488;h=316
            X=lambda q:x+q*w/105;Y=lambda q:y+(68-q)*h/68
            tx(x,107,['MAINN BEFORE','ARITHMETIC ONLY','REACHABLE TIMELINE'][j],26)
            d.rectangle((x,y,x+w,y+h),fill='#193d32',outline='#8aa79b',width=2)
            for l,u,rr,v in ((0,13.85,16.5,54.15),(88.5,13.85,105,54.15),(0,24.84,5.5,43.16),(99.5,24.84,105,43.16)):
                d.rectangle((X(l),Y(v),X(rr),Y(u)),outline='#8aa79b',width=1)
            d.line((X(52.5),Y(0),X(52.5),Y(68)),fill='#8aa79b',width=2);d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline='#8aa79b',width=1)
            f=r['frames'][k]; xx,yy=f[4],f[5]
            q=next((q for q in reversed(r['thoughts'])if q[1]==who and q[0]<=t),None)
            if q:
                target=(105-q[4],68-q[5]) if who>=11 else(q[4],q[5])
                d.line((X(xx[who]),Y(yy[who]),X(target[0]),Y(target[1])),fill=GOLD,width=2)
            for z,(ax,ay) in enumerate(zip(xx,yy)):
                rad=8 if z==who else 5; co=GOLD if z==who else BLUE if z<11 else ORANGE
                d.ellipse((X(ax)-rad,Y(ay)-rad,X(ax)+rad,Y(ay)+rad),fill=co,outline=BG)
            d.ellipse((X(f[2])-4,Y(f[3])-4,X(f[2])+4,Y(f[3])+4),fill='white')
            if q:
                tx(x,477,f"{q[0]:.3f}s  {LABEL[q[3]]}"+(f" ({q[6]*100:.1f}% win)"if q[3]==1 and q[2]>=11 else ''),22,GOLD)
                tx(x,505,f"Gain {q[7]*1000:+.2f} | Price {q[8]*1000:+.2f} | Effort {q[9]*1000:.2f}",18)
                tx(x,530,f"Raw {q[10]*1000:+.2f}",18)
            ev=[e for e in r['events']if start<=e[0]<=t and(e[1]in(4,5,8)or e[1]==1 and e[4]==5)]
            if ev:
                e=ev[-1];tx(x,557,f"Last: {('tackle won' if e[1]==4 else 'beaten' if e[1]==5 else 'goal' if e[1]==8 else 'shot')} at {e[0]:.2f}s by {e[2]}",18)
        tx(20,610,"Setup context" if i<round(start*10) else "Live passage from before changed decision through shot / next phase. Raw values ×1000; no scripted movement.",20)
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0
