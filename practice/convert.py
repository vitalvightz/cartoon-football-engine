"""Turns the seven real matches (figshare, doi 10.6084/m9.figshare.28196177, 2.6 GB, CC BY 4.0) into the small files `real.py FOLDER` reads: python3 -I practice/convert.py RAW_FOLDER OUT_FOLDER

   python3 -I practice/convert.py skillcorner OUT_FOLDER [learn] [reserved] [spare]     # downloads the matches in matches.json itself, 90 MB each, and keeps only the small files

five moments a second of each real match: x, y of up to 20 a team, ball x y z, who has it (0 home 1 away), in play. Metres, corner at 0,0; home attacks +x in BOTH halves."""
import csv,hashlib,json,re,sys,urllib.request,numpy as np; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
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
def skillcorner(job):
    """One A-League match from github.com/SkillCorner/opendata into the same small file. Filmed from the broadcast: whoever is off screen is a guess (`seen` says who was on it), and nothing at all is known during replays, so those moments are not live."""
    m,out,commit=job; get=lambda host,name: urllib.request.urlopen(f'https://{host}/{commit}/data/matches/{m}/{m}_{name}',timeout=120).read(); raw='raw.githubusercontent.com/SkillCorner/opendata'
    track=get('media.githubusercontent.com/media/SkillCorner/opendata','tracking_extrapolated.jsonl'); want=re.search(r'sha256:(\w+)',get(raw,'tracking_extrapolated.jsonl').decode())[1]
    if hashlib.sha256(track).hexdigest()!=want: raise ValueError(f'{m}: the download is damaged')
    info=json.loads(get(raw,'match.json')); home,away=info['home_team']['id'],info['away_team']['id']; who={p['id']:(0 if p['team_id']==home else 1,'TW' if p['player_role']['acronym']=='GK' else p['player_role']['acronym']) for p in info['players']}
    play=[(int(r['frame_start']),int(r['frame_end'])) for r in csv.DictReader(get(raw,'phases_of_play.csv').decode('utf8').splitlines())]; rows=[json.loads(l) for l in track.splitlines() if l.strip()]; res={}
    for h in (0,1):
        R=[r for r in rows if r['period']==h+1 and r['frame']%2==0]; N=np.array([r['frame'] for r in R]); names=[[],[]]; P=np.full((len(R),2,20,2),np.nan,np.float32); seen=np.zeros((len(R),2,20),bool); has=np.full(len(R),-1,np.int8)
        b=[r['ball_data'] for r in R]; B=np.array([[np.nan if q[k] is None else q[k] for k in 'xyz'] for q in b],np.float32)
        for i,r in enumerate(R):
            g=r['possession']['group']; has[i]={'home team':0,'away team':1}.get(g,has[i-1] if i else -1)      # nobody has it between touches: still the side that had it last
            for p in r['player_data']:
                t,_=who[p['player_id']]
                if p['player_id'] not in names[t]: names[t].append(p['player_id'])
                k=names[t].index(p['player_id']); P[i,t,k]=p['x'],p['y']; seen[i,t,k]=p['is_detected']
        has[has<0]=has[has>=0][0]; live=np.zeros(len(R),bool)
        for a,z in play: live|=(N>=a)&(N<=z)
        inplay=live.copy(); live&=np.isfinite(B).all(1)&np.isfinite(P[...,0]).any(2).all(1)
        flip=-1 if np.nanmean(P[:,0,next(i for i,p in enumerate(names[0]) if who[p][1]=='TW'),0])>0 else 1; assert (flip==1)==(info['home_team_side'][h]=='left_to_right'),f'{m}: which way do they play?'
        P=P*flip+np.array([52.5,34],np.float32); B[:,:2]=B[:,:2]*flip+np.array([52.5,34],np.float32); pad=lambda n: n+['']*(20-len(n))
        res.update({f'P{h}':P,f'B{h}':B,f'has{h}':has,f'live{h}':live.astype(np.int8),f'seen{h}':seen,f'N{h}':N,f'names{h}':np.array([pad([str(p) for p in n]) for n in names]),f'pos{h}':np.array([pad([who[p][1] for p in n]) for n in names]),f'flip{h}':flip,f'inplay{h}':inplay})
    np.savez_compressed(f'{out}/{m}.npz',home=str(home),away=str(away),**res); on=[res[f'live{h}']==1 for h in (0,1)]
    return m,'moments',[len(x) for x in on],'live',[round(float(x.mean()),2) for x in on],'of play with a picture',[round(float(x.sum()/res[f'inplay{h}'].sum()),2) for h,x in enumerate(on)],'on screen',[round(float(res[f'seen{h}'][x].sum()/np.isfinite(res[f'P{h}'][x][...,0]).sum()),2) for h,x in enumerate(on)]
if __name__=='__main__' and R=='skillcorner':
    kept=json.loads((Path(__file__).parent/'matches.json').read_text(encoding='utf8')); jobs=[]
    for part in sys.argv[3:] or ('learn','reserved','spare'): Path(O,part).mkdir(parents=True,exist_ok=True); jobs+=[(m,f'{O}/{part}',kept['commit']) for m in kept[part]]
    with ProcessPoolExecutor(4) as p:
        for r in p.map(skillcorner,jobs): print(*r,flush=True)
elif __name__=='__main__':
    import glob,os
    with ProcessPoolExecutor(4) as p:
        for r in p.map(go,[os.path.basename(f)[3:-4] for f in sorted(glob.glob(R+'/03_*'))]): print(*r,flush=True)
