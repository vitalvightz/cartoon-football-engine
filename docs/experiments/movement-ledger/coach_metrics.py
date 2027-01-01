"""Count events and watch for both CBs being passed in autonomous coaching runs."""
import json,sys,csv
def measures(r):
    events=r['events']
    # Before any reset, how often is an opposing ball carrier closer to goal than both CBs?
    end=min((e[0] for e in events if e[1] in [8,9,10,11]),default=8.)
    danger=[f for f in r['frames'] if f['t']<end and f['holder'] in (20,21)]
    exposed=[f for f in danger if f['x'][f['holder']]<min(f['x'][2:4])]
    return [r['case'],r['mirror'],r['cue'],len(danger),len(exposed),sum(e[1]==1 and e[4]==5 and e[2]>=11 for e in events),sum(e[1]==8 for e in events)]
if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['file','case','mirror','cue','carrier_frames','past_both','shots','goals'])
    for file in sys.argv[1:]:
        for q in json.load(open(file)):
            w.writerow([file.split('/')[-1].split('-')[0],*measures(q)])
