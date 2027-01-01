"""Build a standalone replay from #179 direct Notes traces. Pass named trace roots."""
import gzip,json,sys
from pathlib import Path
runs={}
for folder in map(Path,sys.argv[1:]):
    group=runs[folder.parent.name]={}
    for f in sorted(folder.glob('*.json.gz')):
        q=json.load(gzip.open(f))
        for s in q['shadows']:
            s['pro']=[row[s['who']] for row in q['real']['us']]
            s['notes']=[{k:n[k] for k in ('t','chosen','choice','options','felt','doubt','sure','kept','ball','perceived_holder','ball_age','place')} for n in s['notes']]
            group[str(int(f.name[:4]))+' · CB '+str(s['who'])]=s
html=Path(__file__).with_name('viewer.html').read_text()
print(html.replace('/*DATA*/',json.dumps(runs,separators=(',',':'),allow_nan=False)))
