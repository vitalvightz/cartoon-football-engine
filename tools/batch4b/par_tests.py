import sys,os,unittest,time
sys.path.insert(0,os.getcwd())
from concurrent.futures import ProcessPoolExecutor
def ids():
    out=[]
    def walk(s):
        for t in s:
            if isinstance(t,unittest.TestSuite): walk(t)
            else: out.append(t.id())
    walk(unittest.defaultTestLoader.discover('tests',top_level_dir='.'))
    return out
def run(chunk):
    suite=unittest.defaultTestLoader.loadTestsFromNames(chunk)
    r=unittest.TextTestRunner(stream=open(os.devnull,'w'),verbosity=0).run(suite)
    return r.testsRun,[(str(t),e[-400:]) for t,e in r.failures+r.errors],len(r.expectedFailures),[str(t) for t in r.unexpectedSuccesses]
if __name__=='__main__':
    t0=time.time(); all_=ids(); n=int(sys.argv[1]) if len(sys.argv)>1 else 16
    chunks=[all_[i::n] for i in range(n)]
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(run,chunks))
    ran=sum(r[0] for r in res); bad=[b for r in res for b in r[1]]; xf=sum(r[2] for r in res); us=[u for r in res for u in r[3]]
    for name,err in bad: print('FAIL',name,'\n',err)
    print(f'ran {ran} failures/errors {len(bad)} expected_failures {xf} unexpected_successes {us} in {time.time()-t0:.0f}s')
