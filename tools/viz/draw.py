"""Solid drawings of the engine's own collision bodies, for checking movement by eye.

draw.py strip SCENE OUT.png [step s] [frames] [offset s]   frames of one movement
draw.py solid SCENE OUT.png                                five moments round contact, side and top view, with pushes
draw.py overlap SCENE                                      deepest overlap between the two bodies, in cm

Scenes are in scenes.py. Needs numpy and Pillow (not engine dependencies)."""
import sys,math; ARGV=sys.argv[:]      # the scene helpers overwrite argv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scenes import SCN,pc,P,BALL_RADIUS
mode,name,*rest=ARGV[1:]; out=rest.pop(0) if rest else None
title,na,nb,make,yaw,_=SCN[name]; zs=pc.body_zones
def joints(zs):
    by={}
    for z in zs: by.setdefault(z.zone,[]).append((z.centre,z.radius))
    J={'zones':by}
    ext=lambda a,b,fa,fb: (tuple(x-(y-x)*fa/(fb-fa) for x,y in zip(a,b)),tuple(x+(y-x)*(1-fa)/(fb-fa) for x,y in zip(a,b)))
    for s in('left','right'):
        a,b=[c for c,_ in by[s+'_shin']]; J[s,'ankle'],J[s,'knee']=ext(a,b,.35,.78)
        a,b=[c for c,_ in by[s+'_thigh']]; k,J[s,'hip']=ext(a,b,.18,.61); J[s,'gap']=math.dist(k,J[s,'knee'])
        arm=[c for c,_ in by[s+'_arm']]; w=by[s+'_hand'][0][0]
        J[s,'wrist']=w; J[s,'elbow']=tuple(2*p-q for p,q in zip(arm[2],w)); J[s,'shoulder']=tuple(2*p-q for p,q in zip(arm[1],J[s,'elbow']))
    m=lambda *P: tuple(sum(c)/len(P) for c in zip(*P))
    J['pelvis']=m(J['left','hip'],J['right','hip']); J['neck']=m(J['left','shoulder'],J['right','shoulder']); J['head']=by['head'][0][0]
    # Winter's segment masses (hand with forearm); trunk mass taken midway hip-shoulder.
    tot=[(.497,m(J['pelvis'],J['neck'])),(.081,J['head'])]
    for s in('left','right'):
        f=m(*[c for c,_ in by[s+'_foot']]); mix=lambda a,b,w: tuple(x+w*(y-x) for x,y in zip(a,b))
        tot+=[(.0145,f),(.0465,mix(J[s,'knee'],J[s,'ankle'],.433)),(.1,mix(J[s,'hip'],J[s,'knee'],.433)),(.028,mix(J[s,'shoulder'],J[s,'elbow'],.436)),(.022,mix(J[s,'elbow'],J[s,'wrist'],.68))]
    M=sum(w for w,_ in tot); J['com']=tuple(sum(w*c[i] for w,c in tot)/M for i in range(3))
    return J
# colours: shirt, shorts, socks (left limbs a shade lighter)
KIT=dict(a=((38,104,205),(245,246,250),(38,104,205)),b=((214,62,44),(40,42,52),(214,62,44))); SKIN=(226,178,142); BOOT=(28,28,32); HAIR=dict(a=(70,45,30),b=(25,22,22))
def caps(k,p,t):
    J=joints(zs(k,p,t)); Zb=J['zones']; f=J['com']; s1,s2,s3=KIT[k]; out=[]
    def c(a,b,ra,rb,col): out.append((a,b,ra,rb,col))
    mid=lambda a,b,w:tuple(x+(y-x)*w for x,y in zip(a,b))
    for s in('left','right'):
        lt=(lambda q:tuple(min(255,int(v+(255-v)*.28)) for v in q)) if s=='left' else (lambda q:q)
        h,kn,an=J[s,'hip'],J[s,'knee'],J[s,'ankle']; m=mid(h,kn,.55)
        c(h,m,.105,.09,lt(s2) if k=='b' else (s2 if s=='left' else (214,218,228))); c(m,kn,.075,.058,SKIN); c(kn,mid(kn,an,.18),.058,.056,SKIN); c(mid(kn,an,.18),an,.06,.042,lt(s3))
        F=Zb[s+'_foot']; tip=max(F,key=lambda q:math.dist(q[0],F[-1][0])); c(F[-1][0],tip[0],.04,.034,BOOT); c(an,F[-1][0],.042,.04,BOOT);
        for q,r in F[:-1]: c(F[-2][0],q,.036,max(r,.026),BOOT)
        sh,el,w=J[s,'shoulder'],J[s,'elbow'],J[s,'wrist']; c(sh,mid(sh,el,.6),.062,.054,lt(s1)); c(mid(sh,el,.6),el,.044,.04,SKIN); c(el,w,.04,.03,SKIN); c(w,w,.045,.045,SKIN)
    T_=[q for q in Zb['torso']]; Ch=[q for q in Zb['chest']]; n=len(T_)//2; L_,R_=T_[:n],T_[n:]
    for side in (L_+[Ch[0]],R_+[Ch[1]]):
        for (a,ra),(b,rb) in zip(side,side[1:]): c(a,b,ra*.86,rb*.86,s1)
    c(L_[0][0],R_[0][0],.128,.128,s2 if k=='b' else (232,235,242)); c(Ch[0][0],Ch[1][0],.138,.138,s1)
    c(J['left','shoulder'],J['right','shoulder'],.068,.068,s1); hd,hr=Zb['head'][0]; c(J['neck'],hd,.052,.052,SKIN); c(hd,hd,hr,hr,SKIN)
    fw=(math.cos(p.facing),math.sin(p.facing));
    up=[a-b for a,b in zip(hd,J['neck'])]; n_=math.hypot(*up) or 1; up=[v/n_ for v in up]; f3=(*fw,0.); dt_=sum(a*b for a,b in zip(f3,up)); f3=[a-dt_*b for a,b in zip(f3,up)]
    q=tuple(h_-.025*a+.025*b for h_,a,b in zip(hd,f3,up)); c(q,q,hr*.99,hr*.99,HAIR[k]); q=tuple(h_+hr*a-.01*b for h_,a,b in zip(hd,f3,up)); c(q,q,.02,.02,SKIN)
    return out,J
K=2
def view(cx,cy,yaw,pitch,W,H,sc,base):
    y,p=math.radians(yaw),math.radians(pitch); d=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)])   # towards the eye
    r=np.array([-math.sin(y),math.cos(y),0.]); u=np.cross(d,r); o=np.array([cx,cy,0.])
    def pr(q): v=np.array(q)-o; return (W*K/2+v@r*sc*K,(H-base)*K-v@u*sc*K,v@d)
    return pr,d,r,u
def render(i,yaw,pitch,W,H,sc,base,centre):
    t,pl,ball=rows[i]; cx,cy=centre; pr,d,r,u=view(cx,cy,yaw,pitch,W,H,sc,base); w,h=W*K,H*K
    img=np.zeros((h,w,3)); Y,X=np.mgrid[0:h,0:w]
    # turf: where each pixel meets the ground
    a=(X-w/2)/(sc*K); b=((H-base)*K-Y)/(sc*K); gu=u[:2]; k_=np.linalg.inv(np.array([[r[0],r[1]],[u[0],u[1]]])); gx=cx+k_[0,0]*a+k_[0,1]*b; gy=cy+k_[1,0]*a+k_[1,1]*b
    img[:]=np.where((np.floor(gx)%2==0)[...,None],(150,196,128),(140,187,118))
    line=(np.minimum(abs(gx-np.round(gx)),abs(gy-np.round(gy)))<.008); img[line]=(172,212,152)
    sky=b>2.6/ (sc/sc) if pitch<60 else np.zeros_like(X,bool)
    fade=np.clip((b-.45)/1.0,0,1)[...,None] if pitch<60 else 0.; img=img*(1-fade)+np.array((236,243,247))*fade
    Z=np.full((h,w),-1e9); ID=np.zeros((h,w),int); Js={}; allc=[]
    for j,(k,p) in enumerate(pl.items()):
        cs,Js[k]=caps(k,p,t); allc+=[(*c,j+1) for c in cs]
    allc.append((ball.position,ball.position,BALL_RADIUS,BALL_RADIUS,(250,250,250),3))
    shade=np.zeros((h,w))
    for a_,b_,ra,rb,col,_ in allc:       # soft shadow straight down
        for f in np.linspace(0,1,max(1,int(math.dist(a_[:2],b_[:2])/.03)+1)):
            q=[x+(y-x)*f for x,y in zip(a_,b_)]; R=ra+(rb-ra)*f; m=(gx-q[0])**2+(gy-q[1])**2<R*R; shade[m]=np.maximum(shade[m],max(.12,.42-.17*q[2]))
    img*=(1-shade*(1-(fade[...,0] if pitch<60 else 0)))[...,None]
    light=(d*.55+u*.7-r*.35); light/=np.linalg.norm(light)
    for a_,b_,ra,rb,col,j in allc:
        n=max(1,int(math.dist(a_,b_)/.006)+1) if a_!=b_ else 1
        for f in np.linspace(0,1,n):
            q=[x+(y-x)*f for x,y in zip(a_,b_)]; R=(ra+(rb-ra)*f)*sc*K; x,y,z=pr(q); x0,x1,y0,y1=max(0,int(x-R)),min(w,int(x+R)+2),max(0,int(y-R)),min(h,int(y+R)+2)
            if x0>=x1 or y0>=y1: continue
            dx=(X[y0:y1,x0:x1]-x)/R; dy=(y-Y[y0:y1,x0:x1])/R; q2=1-dx*dx-dy*dy; m=q2>0; dz=np.sqrt(np.where(m,q2,0)); zz=z+dz*R/(sc*K); m&=zz>Z[y0:y1,x0:x1]
            l=np.clip(dx*(light@r)+dy*(light@u)+dz*(light@d),0,1); c=np.array(col)*(.52+.55*l)[...,None]
            if j==3:
                pat=np.sin(dx*7)*np.sin(dy*7)*dz>.35; c=np.where(pat[...,None],c*.2,c)
            img[y0:y1,x0:x1][m]=np.clip(c,0,255)[m]; Z[y0:y1,x0:x1][m]=zz[m]; ID[y0:y1,x0:x1][m]=j
    e=np.zeros((h,w),bool)                # outline where the player changes or the surface jumps back
    for ax in(0,1):
        for s_ in (1,-1,2,-2):
            zr,ir=np.roll(Z,s_,ax),np.roll(ID,s_,ax); e|=(ID>0)&((ir!=ID)&(zr<Z)|(Z-zr>.07))
    img[e]=img[e]*.25
    return Image.fromarray(img.astype('uint8')),pr,Js,pl,t

FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
FB=lambda s:ImageFont.truetype(FONT%'-Bold',s*K); FR=lambda s:ImageFont.truetype(FONT%'',s*K)

if mode=='strip':
    step=float(rest[0]) if rest else .1; COUNT=int(rest[1]) if len(rest)>1 else 12; OFF=float(rest[2]) if len(rest)>2 else -.1
    rows=make(); lone=name.startswith('lone')
    if lone: rows=[(t,{'a':p['a']},b) for t,p,b in rows]
    down=next((n for n,(t,p,b) in enumerate(rows) if any(q.dive for q in p.values())),None)
    print(name,'falls at',down and rows[down][0],{k:p.dive and (round(p.dive.landing_at-p.dive.launched_at,2),round(p.dive.recovery,2)) for k,p in rows[down or 0][1].items()})
    K=1; W,H=230,210; cols=6; t0=rows[down or 0][0]; sheet=Image.new('RGB',((W+4)*cols*K,(H+4)*math.ceil(COUNT/cols)*K+24*K),'white'); D=ImageDraw.Draw(sheet); D.text((6*K,4*K),title,fill=(20,20,30),font=FB(13))
    for n in range(COUNT):
        i=min(range(len(rows)),key=lambda q:abs(rows[q][0]-(t0+OFF+n*step))); t,pl,b=rows[i]
        c=list(pl['b'].position) if name.startswith('sprint') and t-t0>.3 else [sum(p.position[q] for p in pl.values())/len(pl) for q in (0,1)]
        im,*_=render(i,yaw,16,W,H,88 if lone else 72,42,c); d=ImageDraw.Draw(im); d.text((5*K,4*K),f"{t-t0:+.2f}s",fill=(20,20,30),font=FB(12))
        sheet.paste(im,((n%cols)*(W+4)*K,24*K+(n//cols)*(H+4)*K))
    sheet.save(out)
else:
    before,after=_ or (-.1,.85)
    got=[]; orig=P.pushed
    def spy(self,pushes,time,dt,c=None):
        if pushes: got.append((time+dt,self.position,sum(i[0] for i,*_ in pushes)/dt,sum(i[1] for i,*_ in pushes)/dt))
        return orig(self,pushes,time,dt,c)
    P.pushed=spy; rows=make(); P.pushed=orig
    PART=dict(torso='trunk',chest='trunk',thigh='thigh',shin='shin',foot='foot',head='head',arm='arm',hand='hand')
    def word(z): return 'hip' if z.zone=='torso' and z.centre[2]<1.1 else PART[z.zone.split('_')[-1]]
    def touching(pl,t):
        Z={k:zs(k,p,t) for k,p in pl.items()}; best=None
        for x in Z['a']:
            for y in Z['b']:
                d=x.radius+y.radius-math.dist(x.centre,y.centre)
                if best is None or d>best[0]: best=(d,x,y)
        return best
    def pairs(pl,t):
        Z={k:zs(k,p,t) for k,p in pl.items()}; best={}
        for x in Z['a']:
            for y in Z['b']:
                d=x.radius+y.radius-math.dist(x.centre,y.centre); w=(word(x),word(y))
                if d>-.004: best[w]=max(best.get(w,-1),d)
        return [w for w,_ in sorted(best.items(),key=lambda q:-q[1])]
    hit=next((i for i,r in enumerate(rows) if touching(r[1],r[0])[0]>0),None)
    tb=lambda r:min(math.dist(z.centre,r[2].position)-z.radius for z in zs('a',r[1]['a'],r[0]) if z.zone.endswith('_foot'))-BALL_RADIUS
    ballhit=next((i for i in range(1,len(rows)) if tb(rows[i])<.012 and math.dist(rows[i][2].velocity,rows[i-1][2].velocity)>.3),None) if 'ackl' in na else None
    legs=('thigh','shin','foot')
    if name=='leg_to_leg': hit=next(i for i,r in enumerate(rows) if any(a in legs and b in legs for a,b in pairs(r[1],r[0])))
    start=min(x for x in (hit,ballhit,len(rows)-1) if x is not None); N=5; t0=rows[start][0]
    at=lambda t:min(range(len(rows)),key=lambda i:abs(rows[i][0]-t))
    idx=[at(t0+x) for x in (before,.012,.012+(after-.012)*.25,.012+(after-.012)*.55,after)]
    if ballhit is not None and hit is not None and abs(ballhit-hit)>12: idx[2 if ballhit>hit and rows[ballhit][0]-t0<after*.45 else 3 if ballhit>hit else 2]=max(ballhit,hit)+2; idx.sort()

    if mode=='overlap':
        best={}
        for t,pl,_ in rows[::4]:
            Z={k:zs(k,p,t) for k,p in pl.items()}; st='someone down' if any(p.dive for p in pl.values()) else 'both up'
            for x in Z['a']:
                for y in Z['b']:
                    d=x.radius+y.radius-math.dist(x.centre,y.centre); w=(st,word(x),word(y))
                    if d>best.get(w,(0,))[0]: best[w]=(d,t)
        print(name);
        for st in ('both up','someone down'): print('   ',st,', '.join(f"{a} in {b} {100*d:.0f} cm" for (q,a,b),(d,t) in sorted(best.items(),key=lambda q:-q[1][0]) if q==st and d>.02) if 0 else ', '.join(f"{w[1]} in {w[2]} {100*v[0]:.0f} cm" for w,v in sorted(best.items(),key=lambda q:-q[1][0]) if w[0]==st)[:150])
        sys.exit()
    W,H,HT,HEAD,CAP=300,330,190,74,64; INK=(30,34,42); PINK=(200,0,140); COL=dict(a=(38,104,205),b=(214,62,44)); NM=dict(a=na,b=nb)
    sheet=Image.new('RGB',((W+6)*N*K+6*K,(HEAD+H+HT+CAP+34)*K),'white'); D=ImageDraw.Draw(sheet)
    D.text((12*K,8*K),title,fill=INK,font=FB(19)); x=12
    for k in 'ab': D.ellipse([x*K,44*K,(x+13)*K,57*K],fill=COL[k]); D.text(((x+18)*K,42*K),NM[k],fill=INK,font=FB(12)); x+=40+8.6*len(NM[k])
    def arrow(d,a,b,col,wd=5):
        L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; hd=min(L*.6,13*K)
        for c,g in(((255,255,255),2*K),(col,0)):
            e=(b[0]-ux*hd,b[1]-uy*hd); d.line([a,e],fill=c,width=wd*K+2*g); q=hd*.62+g; d.polygon([(b[0]+ux*g*1.5,b[1]+uy*g*1.5),(e[0]-uy*q-ux*g,e[1]+ux*q-uy*g),(e[0]+uy*q-ux*g,e[1]-ux*q-uy*g)],fill=c)
    D.line([(x*K,50.5*K),((x+26)*K,50.5*K)],fill=PINK,width=4*K); D.text(((x+32)*K,42*K),'push on a player (N)',fill=INK,font=FR(12)); x+=190
    D.ellipse([x*K,45*K,(x+11)*K,56*K],fill='white',outline=INK,width=2*K); D.text(((x+17)*K,42*K),'centre of mass, dropped to the ground',fill=INK,font=FR(12)); x+=275
    D.ellipse([x*K,46*K,(x+20)*K,55*K],outline=(255,196,0),width=3*K); D.text(((x+26)*K,42*K),'planted foot',fill=INK,font=FR(12)); x+=125; D.text((x*K,42*K),'grid = 1 m',fill=INK,font=FR(12))
    def fit(i):
        t,pl,ball=rows[i]; pl={'a':pl['a']} if name=='slide_hook' else pl; q=[z.centre for k,p in pl.items() for z in zs(k,p,t)]; m=[sum(p.position[c] for p in pl.values())/len(pl) for c in(0,1)]
        if math.dist(m,ball.position[:2])<1.6: q.append(ball.position)
        r=(-math.sin(math.radians(yaw)),math.cos(math.radians(yaw))); A_=[a[0]*r[0]+a[1]*r[1] for a in q]; lo,hi=min(A_),max(A_); X=[a[0] for a in q]; Y=[a[1] for a in q]
        w=(m[0]*r[0]+m[1]*r[1]); sh=(lo+hi)/2-w
        return (m[0]+r[0]*sh,m[1]+r[1]*sh),hi-lo+.3,((min(X)+max(X))/2,(min(Y)+max(Y))/2),max((max(X)-min(X)+.3)/W,(max(Y)-min(Y)+.3)/HT)
    FIT=[fit(i) for i in idx]; SC1=min(128,W/max(f[1] for f in FIT)); SC2=min(88,1/max(f[3] for f in FIT))
    mids_=[tuple(sum(p.position[c] for p in rows[i][1].values())/2 for c in(0,1)) for i in idx]; seen=[]
    for n,i in enumerate(idx):
        x0=6+n*(W+6); t=rows[i][0]
        for (yw,pt,h,sc,base,y0,kind) in((yaw,14,H,SC1,48+max(0,(128-SC1)*.95),HEAD,'main'),(-90,89.9,HT,SC2,HT/2,HEAD+H+4,'top')):
            im,pr,Js,pl,t=render(i,yw,pt,W,h,sc,base,FIT[n][0 if kind=='main' else 2]); d=ImageDraw.Draw(im)
            for k,p in pl.items():
                if p.dive is None:
                    for s in('left','right'):
                        ft=getattr(p.gait,s)
                        if ft.lift is None:
                            cz=[q for q,_ in Js[k]['zones'][s+'_foot']]; u,v,_=pr((sum(q[0] for q in cz)/len(cz),sum(q[1] for q in cz)/len(cz),0.)); rx,ry=(21*K,8*K) if kind=='main' else (15*K,15*K); d.ellipse([u-rx,v-ry,u+rx,v+ry],outline=(255,196,0),width=2*K+1)
                c=Js[k]['com']; u,v,_=pr(c); r=5*K
                if kind=='main': g=pr((c[0],c[1],0.)); d.line([(u,v),g[:2]],fill=COL[k],width=K+1); d.line([(g[0]-6*K,g[1]),(g[0]+6*K,g[1])],fill=COL[k],width=3*K)
                d.ellipse([u-r,v-r,u+r,v+r],fill='white',outline=COL[k],width=2*K+1)
            # strongest push within +-2 ticks of this moment, on each player
            near=[g for g in got if abs(g[0]-t)<=(6.1 if name.startswith('slide') else 2.6)/240]; con=touching(pl,t); lab=None
            for k,p in pl.items():
                mine=[g for g in near if math.dist(g[1],p.position)<(.2 if name.startswith('slide') else .12)]
                if not mine: continue
                g=max(mine,key=lambda g:math.hypot(g[2],g[3])) if not name.startswith('slide') else (t,p.position,sum(g[2] for g in mine)/12,sum(g[3] for g in mine)/12); m=math.hypot(g[2],g[3])
                if m<60: continue
                q=tuple((a*con[2].radius+b*con[1].radius)/(con[1].radius+con[2].radius) for a,b in zip(con[1].centre,con[2].centre)); ux,uy=g[2]/m,g[3]/m; L_=.22+min(.5,m/3000)
                A_=pr((q[0]+ux*.04,q[1]+uy*.04,q[2]))[:2]; B_=pr((q[0]+ux*(.04+L_),q[1]+uy*(.04+L_),q[2]))[:2]; arrow(d,A_,B_,PINK,4 if kind=='main' else 3); lab=max(lab or 0,m)
            if n==0: d.text((8*K,6*K),'From the side' if kind=='main' else 'From above',fill=INK,font=FB(11))
            sheet.paste(im,(x0*K,y0*K))
        y=HEAD+H+HT+10; rel=t-rows[start][0]
        W_=pairs(pl,t); low_={'thigh','shin','foot'}
        if W_:
            one=W_[0]; two=next((w for w in W_[1:] if (set(w)<=low_)!=(set(one)<=low_)),None) or next((w for w in W_[1:] if w[0]!=one[0] and w[1]!=one[1]),None)
            txt='Touching ('+na.lower()+' on '+nb.lower()+'): '; txt='Touching: '+', '.join(f"{a} on {b}" for a,b in (one,two) if 1) if two else f"Touching: {one[0]} on {one[1]}"
        else: txt='No leg contact' if False else 'No contact'+(' yet' if hit is None or i<hit else ' now')
        if tb(rows[i])<.03 and 'ackl' in na: txt=('' if txt.startswith('No') else txt+'; ')+"tackler's foot on the ball"; txt=txt[0].upper()+txt[1:]
        D.text(((x0+4)*K,y*K),f"{rel:+.2f} s",fill=INK,font=FB(14)); D.text(((x0+74)*K,(y+3)*K),f"push {round(lab,-1):.0f} N" if lab else '',fill=PINK,font=FB(12))
        D.text(((x0+4)*K,(y+21)*K),txt,fill=INK,font=FR(10))
        for j,k in enumerate('ab'):
            yy=y+39+j*15; p=pl[k]; v=(0. if getattr(p.dive,'fall',True) in (None,False) else 1.) if p.dive else min(1.,p.imbalance); D.text(((x0+4)*K,yy*K),NM[k],fill=COL[k],font=FB(9)); X0=x0+100; D.rounded_rectangle([X0*K,(yy+1)*K,(X0+110)*K,(yy+11)*K],4*K,fill=(230,232,236))
            if v>.03: D.rounded_rectangle([X0*K,(yy+1)*K,(X0+max(6,110*v))*K,(yy+11)*K],4*K,fill=COL[k])
            st=('sliding' if getattr(p.dive,'fall',True) in (None,False) else 'down') if p.dive else ('steady' if v<.35 else 'off balance' if v<.7 else 'nearly falling'); D.text(((X0+116)*K,yy*K),st,fill=INK,font=FR(9))
    D.text((8*K,(HEAD+H+HT+CAP+18)*K),f'Times are from first {'leg contact' if name=='leg_to_leg' else 'contact'}. Touching: {na.lower()}\'s part first, then {nb.lower()}\'s. Bars fill as a player loses balance; full means a fall. Bodies are drawn from the engine\'s own collision shapes; '+('the push is the average over 0.05 s.' if name.startswith('slide') else 'the push is the largest within 0.01 s.'),fill=(95,100,110),font=FR(9.5) if 0 else FR(10))
    sheet.save(out); print(name,'hit',hit and rows[hit][0],'ball',ballhit and rows[ballhit][0],'frames',[round(rows[i][0],2) for i in idx],{k:(p.dive is not None) for k,p in rows[-1][1].items()})
