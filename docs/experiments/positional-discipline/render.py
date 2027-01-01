from PIL import Image,ImageDraw,ImageFont
import gzip,json,sys,subprocess,numpy as np
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
FONT={n:F(n)for n in [18,22,26,32]}; W,H=1920,820
BG='#111b25';TC='#65e3f6';RC='#ffaa67';GC='#ffd257'
for arg in sys.argv[1:]:
 case,k=map(int,arg.split(':')); q,b=[json.load(gzip.open(f'{d}/{case:04d}.json.gz'))for d in (['settled-base/traces','settled-cand/traces'] if case>=1000 else ['traces','candidate-run/traces'])];m=q['meta'];r=q['real'];s=[next(x for x in a['shadows']if x['who']==k) for a in (q,b)];pro=np.asarray(r['us'])[:,k];turn=m['turn_t'];out=f'Positional discipline {case}-{k}.mp4'
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','5','-i','-','-vf','fps=20','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
 for i in range(len(r['us'])):
  t=i/5;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);tx=lambda xy,x,n=22,col='white':d.text(xy,x,font=FONT[n],fill=col)
  tx((30,20),f'POSITIONAL DISCIPLINE  /  CASE {case}  /  {m["our_pos"][k]}',32);tx((30,64),f'Actual Bundesliga tracking {m["match"]} | {t:.1f}s / {m["seconds"]:.1f}s | source phase boundary {turn:.1f}s | '+('Own-side phase' if r['phase'][i]==0 else 'Opposition phase'),26)
  for j in range(3):
   x=31+j*632;y=175;w=594;h=w*68/105;X=lambda a:x+a*w/105;Y=lambda a:y+(68-a)*w/105
   tx((x,125),['PROFESSIONAL SOURCE','OUR BASELINE','OUR CANDIDATE'][j],26);d.rectangle((x,y,x+w,y+h),fill='#183d32',outline='#91b1a2',width=2)
   for a,b,c,e in [(0,13.85,16.5,54.15),(88.5,13.85,105,54.15)]:d.rectangle((X(a),Y(e),X(c),Y(b)),outline='#91b1a2',width=2)
   d.line((X(52.5),Y(0),X(52.5),Y(68)),fill='#91b1a2',width=2);d.ellipse((X(43.35),Y(43.15),X(61.65),Y(24.85)),outline='#91b1a2',width=2)
   u=[v[:]for v in r['us'][i]];a=None
   if j:
    a=s[j-1];z=min(i*2,len(a['t'])-1);u[k]=[a['x'][z][k],a['y'][z][k]];px,py=pro[i];d.ellipse((X(px)-11,Y(py)-11,X(px)+11,Y(py)+11),outline=TC,width=2)
   for z,v in enumerate(u+r['them'][i]):
    col=GC if j and z==k else TC if z<11 else RC;rr=9 if z==k else 5;xx,yy=X(v[0]),Y(v[1]);d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=col); 
    if z in m['cb_slots']:tx((xx+8,yy-23),m['our_pos'][z],18,col)
   ba=r['ball'][i];xx,yy=X(ba[0]),Y(ba[1]);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill='white')
   if a:
    notes=[n for n in a['notes']if n['t']<=t];n=notes[-1]if notes else None
    if n:tx((x,582),f'Latest thought {n["t"]:.2f}s | pace {n["chosen"][4]:.2f}',22);tx((x,614),f'Target x {n["chosen"][2]:.1f} | role reference x {n["place"][0]:.1f}',22);tx((x,645),f'Gain {n["chosen"][6]:+.4f} | price {n["chosen"][7]:+.4f} | effort {n["chosen"][8]:.4f}',18)
   else:tx((x,582),'Actual tracking. No human thoughts known.',22)
  tx((31,728),'Teal = actual defenders | Orange = actual opponents | Gold = our independent player | Teal outline = actual focal CB',22);tx((31,764),'Same 21 recorded players and ball in each shadow. Full source phases, 5Hz recorded frames, no interpolation or joint alternative outcome.',22)
  p.stdin.write(im.tobytes());
  if i in (round(turn*5),round(turn*5)+5,round(turn*5)-5):im.save(f'review-{case}-{k}-{i}.png')
 p.stdin.close();assert p.wait()==0
