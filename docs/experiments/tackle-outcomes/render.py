"""Full-pitch synchronized native traces; no interpolation or invented actions."""
import bisect,json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
FONT={n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n) for n in (18,20,22,26,32)}
W,H=1560,650; BG='#111b25'; BLUE='#6de1f3'; ORANGE='#ffa76b'; GOLD='#ffdb71'; WHITE='#f1f6f7'
LABEL=['Move / hold','Win ball','Pass','Cross','Carry','Shoot']
def show(a,b,out):
    t0=a['c']; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','10','-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(-10,min(len(a['frames']),len(b['frames']))):
        t=max(i,0)/10; im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
        def tx(x,y,txt,n=20,col=WHITE):d.text((x,y),str(txt),font=FONT[n],fill=col)
        tx(20,13,f"TACKLE JUDGEMENT  |  German learning passage {t0['i']}  |  {t:.1f}s",32)
        tx(20,56,"Left goal is defended • same source start, momentum and seed • gold = focal defender",22)
        for j,run in enumerate((None,a,b)):
            x=20+j*516;y=145;w=488;h=316
            X=lambda q:x+q*w/105;Y=lambda q:y+(68-q)*h/68
            tx(x,107,['PROFESSIONAL TRACKING','MAINN — BEFORE','CORRECTED — AFTER'][j],26)
            d.rectangle((x,y,x+w,y+h),fill='#193d32',outline='#8aa79b',width=2)
            for l,u,r,v in ((0,13.85,16.5,54.15),(88.5,13.85,105,54.15),(0,24.84,5.5,43.16),(99.5,24.84,105,43.16)):
                d.rectangle((X(l),Y(v),X(r),Y(u)),outline='#8aa79b',width=1)
            d.line((X(52.5),Y(0),X(52.5),Y(68)),fill='#8aa79b',width=2);d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline='#8aa79b',width=1)
            if run:
                f=run['frames'][max(0,i)]; k=run['k']; thoughts=[z for z in run['thoughts'] if z['who']==k and z['t']<=t+1e-5]
                menu=[z for z in run['menus']if z['t']<=t+1e-5]
                chosen=thoughts[-1] if thoughts else None
            elif int(t*5)>=len(a['professional']):
                tx(x+30,y+130,"Recorded phase ended",26);continue
            else:
                f=a['professional'][int(t*5)];k=t0['who'];chosen=None;menu=[]
            if chosen:
                q=chosen['chose'];mx,my=f['xy'][k]
                # Options use the defending side's own orientation here.
                d.line((X(mx),Y(my),X(q[2]),Y(q[3])),fill=GOLD,width=2)
            for k0,(px,py) in enumerate(f['xy']):
                r=8 if k0==k else 5; col=GOLD if k0==k else BLUE if k0<11 else ORANGE
                d.ellipse((X(px)-r,Y(py)-r,X(px)+r,Y(py)+r),fill=col,outline=BG)
            px,py=f['ball'];d.ellipse((X(px)-4,Y(py)-4,X(px)+4,Y(py)+4),fill='white')
            if not run:tx(x,480,"Recorded players and ball; thoughts unknown.",18)
            elif chosen:
                q=chosen['chose'];tx(x,479,f"Thought {chosen['t']:.2f}s: {LABEL[q[0]]}",22,GOLD)
                tx(x,507,f"Gain {q[6]*1000:+.2f} | cost {q[7]*1000:+.2f} | effort {q[8]*1000:.2f}",18)
                if menu:
                    m=menu[-1];tackles=[o for o in m['options']if o[0]==1 and m['holder']>=11]
                    if tackles:
                        o=tackles[-1];tx(x,533,f"Tackle: {100*o[4]:.1f}% | raw {o[5]*1000:+.2f} | cost {o[7]*1000:+.2f}",18)
                    else:tx(x,533,"No opponent-held tackle in the current menu.",18)
                e=[e for e in run['events']if e['what'] in (4,5) and e['t']<=t]
                if e:tx(x,560,f"Last tackle: {('won' if e[-1]['what']==4 else 'beaten')} by player {e[-1]['who']} at {e[-1]['t']:.2f}s",18)
        tx(20,612,"Setup view (not live play)" if i<0 else "Actual live native outcomes; professional path is a reference, not a second simulated result. Values ×1000.",20)
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    a,b,out=sys.argv[1:];A=json.load(open(a));B=json.load(open(b))
    for i,(u,v) in enumerate(zip(A,B)):show(u,v,f'{out}-{u["c"]["i"]}.mp4')
