import os,csv,sys
from pathlib import Path
from matches import lab,sample
from fresh import pressure
import numpy as np
root=Path(__file__).parent
arms=['current','mates','marks','old_price','sprint','leak']
fields='brain t slot seen gap x bx'.split()+[a+'_'+b for a in arms for b in 'kind x y pace close gain price effort'.split()]
def run(seed):
    path=Path(sys.argv[1])/str(seed)
    path.write_text('')
    os.environ['PRESSURE_LOG']=str(path)
    match,held=sample(seed,pressure)
    rows=path.read_text().splitlines()
    path.unlink()
    return match,held,rows
if __name__=='__main__':
    lab.lib()
    refs=list(csv.DictReader(open(root/'fresh-carrier.csv')))[:105]
    results=lab.many([(run,int(r['seed'])) for r in refs])
    expected=np.loadtxt(root/'held-carrier.csv',delimiter=',',skiprows=1)
    print('seed,'+','.join(fields))
    for i,(ref,(match,held,rows)) in enumerate(zip(refs,results,strict=True)):
        assert all(float(ref[k])==v for k,v in match.items()),i
        assert np.array_equal(held,expected[i*3:i*3+3,2:]),i
        for r in rows:
            if float(r.split(',')[1])>15:print(ref['seed'],r,sep=',')
