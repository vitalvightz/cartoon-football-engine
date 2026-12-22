import numpy as np,glob,os
W=os.path.join(os.environ.get('BODY_AUDIT_CACHE') or os.path.join(os.path.expanduser('~'),'.cache','body_audit'),'human','')  # filled by fetch_runners.py
def load():
    acc={}
    for f in sorted(glob.glob(W+'RBDS*processed.txt')):
        h=open(f).readline().rstrip('\n\r').split('\t'); d=np.genfromtxt(f,skip_header=1,delimiter='\t')
        if d.shape[0]!=101: continue
        for i,n in enumerate(h[:d.shape[1]]): acc.setdefault(n,[]).append(d[:,i])
    return {k:np.array(v) for k,v in acc.items()}
H=load()
def curve(j,v,ax='Z'):
    a=np.concatenate([H.get(s+j+'Ang'+ax+v,np.zeros((0,101))) for s in 'RL']); a=a[~np.isnan(a).any(1)]
    return a.mean(0),a.std(0),len(a)
if __name__=='__main__':
    for v in('25','35','45'):
        for j in('hip','knee','ankle'):
            for ax in 'XYZ':
                m,s,n=curve(j,v,ax); print(v,j,ax,n,'range %.1f..%.1f at %d%%/%d%%  IC %.1f'%(m.min(),m.max(),m.argmin(),m.argmax(),m[0]))
        g=np.nanmean(np.concatenate([H['RgrfY'+v],H['LgrfY'+v]]),0); print('GRF peak BW %.2f, stance ends %d%%'%(g.max()/9.81,np.argmax(g[5:]<.3)+5))
    a=np.genfromtxt(W+'ansur.csv',delimiter=',',names=True,dtype=None,encoding='latin1'); st=a['stature'].astype(float)
    m=(abs(st-1800)<25); print('ANSUR II men 1.775-1.825 m:',m.sum())
    for k in ('biacromialbreadth','bideltoidbreadth','chestbreadth','chestdepth','waistbreadth','waistdepth','hipbreadth','thighcircumference','lowerthighcircumference','calfcircumference','anklecircumference','bicepscircumferenceflexed','forearmcircumferenceflexed','headbreadth','headlength','headcircumference','handlength','handbreadth','handcircumference','neckcircumference','acromialheight','tibialheight','trochanterionheight','kneeheightmidpatella','lateralmalleolusheight','footlength'):
        x=a[k][m].astype(float); print('%-28s %.0f ± %.0f mm'%(k,x.mean(),x.std()))
