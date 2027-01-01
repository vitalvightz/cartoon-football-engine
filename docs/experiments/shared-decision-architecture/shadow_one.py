import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cb-depth-coaching/evidence'))
from shadow import one,SOURCES
from practice import lab
lab.lib();rows=lab.many([(one,spec,0,only,True) for spec in SOURCES[:3] for only in (True,False)])
Path(sys.argv[1]).write_text(json.dumps(rows,separators=(',',':')))
