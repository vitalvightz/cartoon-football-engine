"""Turns the seven real matches (figshare, doi 10.6084/m9.figshare.28196177, 2.6 GB, CC BY 4.0) into the small files `real.py FOLDER` reads: python3 -I practice/convert.py RAW_FOLDER OUT_FOLDER

five moments a second of each real match: x, y of up to 20 a team, ball x y z, who has it (0 home 1 away), in play. Metres, corner at 0,0; home attacks +x in BOTH halves."""
import re,sys,numpy as np; from concurrent.futures import ProcessPoolExecutor
R=sys.argv[1]; O=sys.argv[2]
def go(m):
    info=open(f'{R}/01_{m}.xml',encoding='utf8').read(); home=re.search('HomeTeamId="([^"]+)"',info)[1]; away=re.search('GuestTeamId="([^"]+)"',info)[1]
    pos={}
    for q in re.finditer(r'<Player [^>]*>',info): a=dict(re.findall(r'(\w+)="([^"]*)"',q[0])); pos[a['PersonId']]=a.get('PlayingPosition','')
    halves=[]
    data={}; cur=None
    for line in open(f'{R}/03_{m}.xml',encoding='utf8'):
        if line.startswith('<Frame '):
            if cur is None: continue
            q=line.split('"'); n=int(q[1])
            if n%5: continue
            cur.append((n,float(q[5]),float(q[7]),float(q[9]),float(q[19]),float(q[21])) if ball else (n,float(q[5]),float(q[7])))
        elif line.startswith('<FrameSet'):
            a=dict(re.findall(r'(\w+)="([^"]*)"',line)); ball=a['TeamId']=='BALL'; t=a['TeamId']; cur=[] if ball or t in (home,away) else None
            if cur is not None: data[a['GameSection'],'ball' if ball else (0 if t==home else 1),a['PersonId']]=cur
    out={}
    for h,sec in enumerate(('firstHalf','secondHalf')):
        b=np.array(next(v for k,v in data.items() if k[0]==sec and k[1]=='ball')); N=b[:,0].astype(int); ix={n:i for i,n in enumerate(N)}
        P=np.full((len(N),2,20,2),np.nan,np.float32); names=[[],[]]
        for (s,t,p),v in data.items():
            if s!=sec or t=='ball': continue
            v=np.array(v); k=len(names[t]); names[t].append(p); i=np.array([ix.get(int(n),-1) for n in v[:,0]]); P[i[i>=0],t,k]=v[i>=0,1:3]
        keep=[next(i for i,p in enumerate(names[t]) if pos[p]=='TW') for t in (0,1)]; flip=-1 if np.nanmean(P[:,0,keep[0],0])>0 else 1
        P*=flip; B=b[:,1:4].copy(); B[:,:2]*=flip; P+=np.array([52.5,34],np.float32); B[:,:2]+=[52.5,34]
        out.update({f'P{h}':P,f'B{h}':B.astype(np.float32),f'has{h}':(b[:,4]-1).astype(np.int8),f'live{h}':b[:,5].astype(np.int8),f'N{h}':N,f'names{h}':np.array([n+['']*(20-len(n)) for n in names]),f'pos{h}':np.array([[pos[p] for p in n]+['']*(20-len(n)) for n in names]),f'flip{h}':flip})
    np.savez_compressed(f'{O}/{m}.npz',home=home,away=away,**out); return m,[out[f'P{h}'].shape for h in (0,1)],[round(float((out[f'live{h}']==1).mean()),2) for h in (0,1)]
if __name__=='__main__':
    import glob,os
    with ProcessPoolExecutor(4) as p:
        for r in p.map(go,[os.path.basename(f)[3:-4] for f in sorted(glob.glob(R+'/03_*'))]): print(*r,flush=True)
