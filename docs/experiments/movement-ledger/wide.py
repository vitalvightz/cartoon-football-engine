"""Post hoc check for central drift when the recorded CB is in an outer pitch quarter."""
import gzip,json,sys,csv
import numpy as np
def read(path):
    return json.load(gzip.open(path))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('case cb frames accepted_gap candidate_gap accepted_inward candidate_inward'.split())
for a,b in zip(*map(read,sys.argv[1:]),strict=True):
    assert a['case']==b['case'] and a['pro']==b['pro'] and a['seed']==b['seed']
    for i in a['slots']:
        pro=np.array(a['pro'])[:,i]
        mask=np.abs(pro[:,1]-34)>=17
        if not mask.any():continue
        delta=np.array([np.array(r['model'])[:,i]-pro for r in [a,b]])[:,mask]
        gap=np.linalg.norm(delta,axis=2).mean(axis=1)
        inward=(delta[:,:,1]*np.sign(34-pro[mask,1])).mean(axis=1)
        w.writerow([a['case'],i,mask.sum(),*gap,*inward])
