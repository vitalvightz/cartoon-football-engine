"""D: swing target set at the ankle (relaxes to neutral on the shin, then meets the turf as the gait plans), limit enforced as a backstop."""
import variants as X; from variants import *
SW={}
LEG_D=make(A_OLD,"""        lean=-math.atan2(sum(a*b for a,b in zip(shin_axis,(foot_forward or forward)[:2])),shin_axis[2])
        if side in SW and not on_shin:
            s,lo=SW[side]; sm=lambda q:(lambda c:c*c*(3-2*c))(min(1.,max(0.,q)))
            rest=lo+sm(2*s)*(math.radians(3)-lo); w=sm((s-.6)/.4); given=(1-w)*(lean+rest)+w*given
        most=math.radians(35 if side not in SW else 20)
        given=max(lean-ANKLE_PLANTARFLEXION,min(lean+most,given))
"""+A_OLD); LEG_D.__globals__['SW']=SW
def series_D(rows,who='a',step=1,heel=True):
    out=[]; lo={}
    on=[swap(pc,connected_leg=LEG_D)]+([swap(B,stance_pitch=stance_heel(math.radians(30)))] if heel else [])
    for x in on: x.__enter__()
    try:
        for i,(t,pl,b) in enumerate(rows):
            p=pl[who]; g=p.gait
            if p.dive or p.jump: continue
            SW.clear()
            for s in('left','right'):
                f=getattr(g,s)
                if f.lift is not None: SW[s]=(min(1.,max(0.,(g.phase-f.lift)/(f.land-f.lift))),lo.get(s,math.radians(-18)))
            if i%step and not any(getattr(g,s).lift is None for s in('left','right')): continue
            zs=pc.body_zones(who,p,t,turned=False); J=skeleton(zs,p.height); a=angles(J,p.facing)
            for s in('left','right'):
                if getattr(g,s).lift is None: lo[s]=math.radians(a[s,'df'])
            if i%step: continue
            low={s:min(z.centre[2]-abs(z.axis[2] if z.axis else 0.)-z.radius for z in zs if z.zone==s+'_foot') for s in('left','right')}
            out.append(dict(t=t,ang=a,J=J,zs=zs,down=tuple(getattr(g,s).lift is None for s in('left','right')),lowf=low,swing=dict((s,v[0]) for s,v in SW.items()),facing=p.facing,pos=p.position,phase=g.phase))
    finally:
        for x in reversed(on): x.__exit__(None,None,None)
    return out
if __name__=='__main__':
    import cycles as K, human
    from multiprocessing import Pool
    def go(v):
        S=series_D(run(v,3.,1.)); orig=K.pose_series; K.pose_series=lambda *a,**k:S; c,d=K.cycles(v,'D'); K.pose_series=orig
        mid=[x['lowf'][s]*1000 for x in S for s,q in x['swing'].items() if .15<q<.85]; return v,c,d,min(mid),100*sum(m<2 for m in mid)/len(mid)
    with Pool(4) as p: R=p.map(go,(1.4,2.5,3.5,4.5,8.5),chunksize=1)
    base=pickle.load(open(CACHE+'/cycles.pkl','rb')); D_={}
    for v,c,d,m,sc in R:
        D_[v]=(c,d); n=round(100*d); y=c['df']; print('%.1f D ankle stance %.0f..%.0f swing %.0f..%.0f | lowest boot point mid-swing %.0f mm, scraping %.0f%%'%(v,y[:n].min(),y[:n].max(),y[n:].min(),y[n:].max(),m,sc),end=' ')
        if v in(2.5,3.5,4.5):
            mm,_,_=human.curve('ankle',str(int(v*10))); print('| ankle rmse now %.0f, with D %.0f'%tuple(np.sqrt(((q-mm)**2).mean()) for q in(base[v,''][0]['df'],y)),end=' ')
            for k,j in(('hip_flex','hip'),('knee','knee')):
                h,_,_=human.curve(j,str(int(v*10))); e=base[v,''][0][k]; print('| %s mean offset %.0f, rmse without it %.0f'%(j,(e-h).mean(),np.sqrt(((e-h-(e-h).mean())**2).mean())),end=' ')
        print()
    save(D_,CACHE+'/cyclesD.pkl')
