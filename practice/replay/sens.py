"""Both sides changed the same way: how far does the football move? 40 runs of 2 minutes, same seeds."""
import sys,json,importlib.util as u,collections; R='/home/user/cartoon-football-engine'; sys.path.insert(0,R)
for n,f in (('yard','real.py'),('compare','compare.py')):
    s=u.spec_from_file_location(n,R+'/practice/'+f); m=u.module_from_spec(s); sys.modules[n]=m; s.loader.exec_module(m)
import compare,yard; from practice import lab; side0,play0=lab.side,lab.play
def job(a):
    seed,more,sw=a; lab.side=lambda **k: side0(**{**k,**more}); lab.play=lambda *p,**k: play0(*p,**{**k,**sw}); return compare.one(seed)
V={'now':({},{}),'sees everything':({},{'sees_all':True}),'vision 40':({'vision':40},{}),'anticipation 40':({'anticipation':40},{}),'anticipation 95':({'anticipation':95},{}),'decision+places 40':({'decision':40,'positioning':40,'off_the_ball':40},{}),'decision+places 99':({'decision':99,'positioning':99,'off_the_ball':99},{}),
 'acceleration 50':({'acceleration':50},{}),'acceleration 95':({'acceleration':95},{}),'agility 95':({'agility':95,'balance':95},{}),'passing 99':({'passing':99},{}),'first touch 99':({'first_touch':99},{})}
if __name__=='__main__':
    lab.lib(); names=sys.argv[1:] or list(V); out={}
    for n in names:
        Z=lab.many([(job,(200001+s,*V[n])) for s in range(40)]); C=sum((c for _,c in Z),collections.Counter()); g=2*sum(d[3].sum() for d,_ in Z)/300/90
        m={**yard.measure([d for d,_ in Z]),'passes':C['pass']/g,'passes that come off':C['ok']/max(1,C['pass']),'shots':C['shot']/g,'goals':C[8]/g,'tackles won':C[4]/g,'beaten':C[5]/g,'out of play':C[10]/g,'offside':C[11]/g,'got it behind the defence':C['behind']/g}
        P=yard.phases([d for d,_ in Z]); import numpy as np; m['phases']={k:float(np.nanmean(v)) for k,v in P.items()}; out[n]=m; json.dump(out,open(f'/tmp/claude-0/s/052460852869/scratchpad/sens-{names[0].replace(" ","")}.json','w')); print(n,'done',flush=True)
