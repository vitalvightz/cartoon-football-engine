"""Score all seeds including zero-event matches. Retain example indices."""
import csv
import sys
from pathlib import Path
import numpy as np
from practice import real

def read(path):
    data = np.load(path)
    f = data['frames'][::2]
    p = np.stack([f['x'], f['y']], -1).reshape(-1,2,11,2)
    b = np.stack([f['bx'], f['by'], f['bz']], -1)
    has = f['side'].astype(int)
    speed = np.linalg.norm(np.diff(b[:,:2],axis=0,append=np.nan),axis=1)*5
    live = (has>=0) & ~(speed<.05) & (f['t']>15)
    return data, p, b, has, live

def measure(path, examples):
    data,p,b,has,live = read(path)
    ev = data['events']
    r = dict(seed=int(path.stem), seconds=live.sum()/5, shots=((ev['what']==1)&(ev['kind']==5)).sum(),
             distance=data['ran'][[1,4,12,15]].mean(), turnover=0, exposed=0, third=0,
             width=0., windows=0, episodes=0, net=0, central=0, pull=0., pressed=0, press_net=0)
    for side in (0,1):
        q,ball = real.mine(p,b,side)
        us,them = q[:,0],q[:,1]
        on = live & (has==side)
        r['width'] += np.ptp(us[on,1:,1],axis=1).sum()/live.sum()
        r['third'] += (on & (ball[:,0]>=70)).sum()/5
        for i in np.where(on[:-15] & (has[1:-14]==1-side))[0]:
            r['turnover'] += 1
            r['exposed'] += int(((ball[i+1:i+16,0]<35)&(has[i+1:i+16]==1-side)).any())
        c = real.carrier(p,b,has,side)
        episodes(us,them,ball,c,on,side,r,examples)
    return r

def episodes(us,them,ball,c,on,side,r,examples):
    for i in range(0,len(c)-8,8):
        k = [i,i+8]
        if c[i]<=0 or not on[i:i+9].all() or not (c[i:i+9]==c[i]).all():
            continue
        r['windows'] += 1
        for fb,sign in [(1,1),(4,-1)]:
            if c[i]==fb or sign*(us[i,fb,1]-34)<=0 or sign*np.diff(us[k,fb,1])[0]<1:
                continue
            d = np.linalg.norm(them[i,1:]-us[i,fb],axis=1)
            if d.min()>=14:
                continue
            m = 1+d.argmin()
            pressed = int(np.linalg.norm(them[i,m]-us[i,c[i]])<=4)
            clear = real.offers(us[k],them[k],ball[k,:2],c[k])[1]
            clear[:,fb] = False
            net = int(np.diff(clear.sum(1))[0])
            central = int(np.diff((clear & (abs(us[k,:,1]-34)<=10)).sum(1))[0])
            pull = float(sign*np.diff(them[k,m,1])[0])
            r['episodes'] += 1
            r['net'] += net
            r['central'] += central
            r['pull'] += pull
            r['pressed'] += pressed
            r['press_net'] += pressed*net
            examples.writerow([r['seed'],side,i,c[i],fb,m,net,central,round(pull,3),pressed])

if __name__ == '__main__':
    tables = []
    for folder in sys.argv[1:]:
        root = Path(folder)
        with open(root/'episodes.csv','w') as file:
            out = csv.writer(file)
            out.writerow('seed side frame carrier fb marker net central pull pressed'.split())
            rows = [measure(path,out) for path in sorted(root.glob('*.npz'))]
        with open(root/'scores.csv','w') as file:
            writer = csv.DictWriter(file,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        tables.append(np.array([list(row.values()) for row in rows],float))
    a,b = tables
    assert np.array_equal(a[:,0],b[:,0]) and np.array_equal(a[:,0],np.arange(8960001,8960321))
    for name,x,y in zip(rows[0],a.T,b.T):
        print(name, *np.round([x.sum(),y.sum(),x.mean(),y.mean(),(y-x).mean(),2*(y-x).std(ddof=1)/len(x)**.5],5))
