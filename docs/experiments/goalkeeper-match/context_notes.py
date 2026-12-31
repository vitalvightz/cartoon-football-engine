"""Reuse exact tracked note capture for all 32 20–35m attacks, not just discrepancies."""
import json
from matches import ROOT
from replays import select
from tracked_notes import one
from practice import lab
if __name__=='__main__':
    rows=[r for r in json.loads((ROOT/'REPLAYS.json').read_text()) if r['mode']=='off' and r['lo']==20]
    original={ (r['spell'],r['cut']):r for r in json.loads((ROOT/'TRACKED_NOTES.json').read_text()) if r['mode']=='off' }
    jobs=select();lookup={(m,i,c):q for m,lo,hi,i,c,q,s in jobs}
    def label(r):
        d=r['ours'][-1][0]-r['real'][-1][0]
        return 'discrepant' if d>3 else 'near-match' if abs(d)<=1 else 'other'
    lab.lib()
    more=[(one,r,label(r),lookup[(r['mode'],r['spell'],r['cut'])]) for r in rows if (r['spell'],r['cut']) not in original]
    new=lab.many(more)
    done={ (r['spell'],r['cut']):r for r in new }
    out=[original.get((r['spell'],r['cut'])) or done[(r['spell'],r['cut'])] for r in rows]
    (ROOT/'CONTEXT_NOTES.json').write_text(json.dumps(out,separators=(',',':')))
    print('captured',len(out),'clips',sum(len(r['notes']) for r in out),'thoughts')
