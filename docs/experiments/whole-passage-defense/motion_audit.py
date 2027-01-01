import ctypes as C,json,math
from pathlib import Path
from motion_diagnostic import *
from practice import lab
def audit(case,k,roles):
    L=lab.lib();L.pitch_forecast_body.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_double,C.c_double,C.c_double,C.c_void_p,C.c_double,C.c_int]
    for mask in (0,1):
        r=mixed(case,k,False,mask,roles,True);tag=f'motion-{case}-{k}-0-{mask}-{roles}'
        R=json.load(open(H/(tag+'.json')))
        for i in (2,3):
            z=next(q for q in R if q['who']==i);q=z['chosen'];s=z['actual'][i];lim=lab.Limits(*z['physical'])
            watch=(C.c_double*2)(*z['ball']);face=C.c_double(z['facing'])
            for h,t in enumerate((.9,1.6)):
                expected=z['forecast'][22*h+i]
                # Preview only self with same action, current perceived watch fixed.
                for N in (3,6,round(t*120)):
                    pos=(C.c_double*4)(*s);face=C.c_double(z['facing'])
                    L.pitch_forecast_body(pos,C.byref(face),C.byref(lim),q[2],q[3],lim.top*q[4],watch,t/N,N)
                    actual=min((a for a in R if a['who']==i),key=lambda a:abs(a['t']-z['t']-t))
                    print(case,k,roles,mask,i,q[4],round(t,2),N,'Way',*[round(v,4) for v in expected],'preview',*[round(v,4) for v in pos[:2]],'actual',round(actual['t']-z['t'],4),*[round(v,4) for v in actual['actual'][i][:2]],'face',round(z['facing'],4),flush=True)
        # strict actual passage parity
        old=json.load(open(H/('mixed-'+case+f'-{k}-0-{roles}.json')))[mask];print('PARITY',case,k,mask,equivalent(r,old),flush=True)
if __name__=='__main__':
    lab.lib();audit('runner_moves',0,0);audit('runner_moves',1,3);audit('wide',0,0)
