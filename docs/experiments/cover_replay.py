"""Re-use #139's exact 96 learning windows and seed; no new sample or reserved match."""
import sys,json
import numpy as np
from practice import lab, real, runner_cover as rc
from practice.movement_replay import _full_tracking

rows=list(rc.sequences(real.real(_full_tracking(sys.argv[1]))))
rng=np.random.default_rng(53033); rng.shuffle(rows)
rows=rows[:96]
results=lab.many([(rc.play,r,53034+i,False) for i,r in enumerate(rows)])
print(json.dumps([dict(identity=list(map(int,row[0])),quiet=rc.group(row)[2],real=rc.coverage(*row[1:7]).tolist(),practice=val.tolist()) for row,val in zip(rows,results)]))
