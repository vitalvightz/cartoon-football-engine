"""Offline complete-passage cause analysis for preselected positive/adverse ordinary seeds."""
import json,gzip,sys,math,glob
from pathlib import Path
D=Path('bounty3-ordinary-traces')
def pairs(seed,kind):
    name=D/f'{seed}-{kind}-menus.jsonl.gz'
    a=None
    with gzip.open(name,'rt') as f:
        for line in f:
            q=json.loads(line)
            if q['brain']==1:a=q
            elif a and (q['t'],q['who'])==(a['t'],a['who']):yield a,q; a=None
def load(seed,kind):
    return json.load(gzip.open(D/f'{seed}-{kind}.json.gz'))
def action(o):return tuple(o[:5])
def opts(q,k):return next((x for x in q['options']if x[0]==k),None)
def bestalt(q,k):return max((x for x in q['options']if x[0]!=k),key=lambda o:o[6],default=None)
def shotrow(q,alt):
    p=q['who']//11
    keeper=q['actual'][(1-p)*11][:2]
    if p:keeper=[105-keeper[0],68-keeper[1]]
    return dict(t=q['t'],who=q['who'],holder=q['holder'],actual_keeper=keeper,seen=q['seen'][11],forecast=q['forecast'][11],age=q['age'][11],sd=q['unsure'][11],range=math.dist(q['ball'],[105,34]),live=q['chosen'],alternative=alt['chosen'],live_shot=opts(q,5),alt_shot=opts(alt,5),live_bestother=bestalt(q,5),alt_bestother=bestalt(alt,5))
def analyse(seed):
    b=load(seed,'base');c=load(seed,'candidate');out=dict(seed=seed,first_difference=None,first_semantic_difference=None,traces={})
    for x,y in zip(b['thoughts'],c['thoughts']):
        if (x['t'],x['who'],x['holder'],action(x['chosen']))!=(y['t'],y['who'],y['holder'],action(y['chosen'])):
            out['first_difference']=[x,y];break
    for x,y in zip(b['thoughts'],c['thoughts']):
        if (x['t'],x['who'],x['holder'],x['chosen'][:2])!=(y['t'],y['who'],y['holder'],y['chosen'][:2]):
            out['first_semantic_difference']=[x,y];break
    for kind,r in [('base',b),('candidate',c)]:
        changed=[];beats=[];events=r['events'];actual_pairs=[]
        interesting=[]
        for i,e in enumerate(events):
            if e[1]!=5:continue
            shot=next((x for x in events[i+1:] if x[0]<=e[0]+5 and x[1]==1 and x[4]==5 and x[2]//11!=e[2]//11),None)
            if shot:
                # Most recent opposite-side (defender's team) possession, then
                # all subsequent thoughts through the shot and next phase.
                fr=[f for f in r['frames']if f[0]<=e[0] and f[4]>=0 and f[4]//11==e[2]//11]
                start=fr[-1][0] if fr else 0
                interesting.append(dict(beat=e,shot=shot,start=start,thought=None,choices_before=[]))
        for q,alt in pairs(seed,kind):
            if (q['chosen'][0]==5)!=(alt['chosen'][0]==5) and q['holder']==q['who']:
                changed.append(shotrow(q,alt))
            for z in interesting:
                e=z['beat'];shot=z['shot'];t=q['t']
                if q['who']==e[2] and t<=e[0] and q['chosen'][0]==1:
                    z['thought']=dict(t=t,who=q['who'],sd=q['unsure'][0],chosen=q['chosen'],alternate=alt['chosen'],tackle=opts(q,1),alt_tackle=opts(alt,1),actual=q['actual'][q['who']],ball=q['actual_ball'],options=q['options'],altoptions=alt['options'])
                if z['start']<=t<=shot[0] and action(q['chosen'])!=action(alt['chosen']) and q['chosen'][0]!=alt['chosen'][0]:
                    z['choices_before'].append(dict(t=t,who=q['who'],holder=q['holder'],chosen=q['chosen'],alternate=alt['chosen'],ball=q['actual_ball']))
        out['traces'][kind]=dict(changed_shots=changed,beats_followed_shot=interesting,shot_events=[x for x in events if x[1]==1 and x[4]==5])
    print(seed,'first numeric action difference',out['first_difference'],'first semantic difference',out['first_semantic_difference'],flush=True)
    for k,j in out['traces'].items():
        print(k,'changed same-state shot thoughts',len(j['changed_shots']), 'actual shots',[(round(x[0],2),x[2],round(x[5],1),round(x[6],1))for x in j['shot_events']],'beat->shot',len(j['beats_followed_shot']),flush=True)
        for q in j['beats_followed_shot']:
            x=q['thought'];print('beat',round(q['beat'][0],3),'actor',q['beat'][2],'shot',round(q['shot'][0],3),'phase start',round(q['start'],2),'last thought',None if not x else (round(x['t'],3),x['chosen'][0],x['alternate'][0],x['tackle'][6] if x['tackle'] else None,x['alt_tackle'][6] if x['alt_tackle']else None),'other changed decisions',len(q['choices_before']),flush=True)
        print('shot change snippets',[(round(q['t'],3),q['who'],round(q['range'],1),round(q['sd'],2),q['live'][0],q['alternative'][0],q['live_shot'][6] if q['live_shot']else None,q['alt_shot'][6]if q['alt_shot']else None)for q in j['changed_shots'][:14]],flush=True)
    return out
if __name__=='__main__':
 out=[analyse(int(s))for s in sys.argv[1:]];Path('bounty3-ordinary-analysis.json').write_text(json.dumps(out,indent=1))
