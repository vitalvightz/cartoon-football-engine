import csv,sys,math,collections,statistics
from pathlib import Path
flags=list(csv.DictReader(open(Path(__file__).with_name('line-support.csv'))))
groups=collections.defaultdict(list)
for row in csv.DictReader(open(sys.argv[1])):
    n={k:float(v) for k,v in row.items()}
    groups[n['seed'],n['t'],n['who']].append(n)
def nearflag(g):
    seed,t,i=g
    return any(int(r['seed'])==seed and int(r['team'])!=i//11 and 0<float(r['t'])-t<=5 and int(r['shot']) and float(r['ahead_m'])>0 and (int(r['holder']) or int(r['next_touch'])) for r in flags)
def main():
    for crit in ('all','before'):
        eligible=[v for k,v in groups.items() if crit=='all' or nearflag(k)]
        print(crit,len(eligible),'seeds',len(set(v[0]['seed'] for v in eligible)))
        for kind,offers in [('engage',(1,2)),('tackle',(3,))]:
            found=[]
            for rows in eligible:
                options=[o for o in rows if o['offer'] in offers]
                if not options:continue
                n=max(options,key=lambda x:x['alt_raw'])
                if n['chosen_kind']==1 or any(abs(n['chosen_x']-o['alt_x'])<.001 and abs(n['chosen_y']-o['alt_y'])<.001 for o in options):continue
                found.append(n)
            print(kind,'declined',len(found),'commit',sum(o['current'] for o in found))
            for bucket,rows in [('all',found),('gain+', [o for o in found if o['alt_gain']>o['chosen_gain']])]:
                if not rows:continue
                diffs=[[o['alt_'+x]-o['chosen_'+x] for x in ('gain','price','effort','raw')] for o in rows]
                print(bucket,len(rows),'median diff',*[round(statistics.median(a),5) for a in zip(*diffs)],'price flips',sum(d[3]<0<d[3]+d[1] for d in diffs),'effort flips',sum(d[3]<0<d[3]+d[2] for d in diffs),'better raw',sum(d[3]>0 for d in diffs))
            if crit=='before':
                for o in sorted(found,key=lambda n:n['alt_gain']-n['chosen_gain'],reverse=True)[:3]:
                    print(*(round(o[k],5) for k in 'seed t who actual_gap x y bx by alt_x alt_y alt_gain alt_price alt_effort chosen_x chosen_y chosen_gain chosen_price chosen_effort'.split()))
if __name__=='__main__':main()
