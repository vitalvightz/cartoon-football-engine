"""Same geometric screen in the seven German matches. Fitted slots only."""
import csv
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from practice import replay
from score import episodes

folder = Path(sys.argv[1]).resolve()
assert folder.name == 'german' and not {'reserved','spare'}.intersection(folder.parts)
assert len(list(folder.glob('*.npz'))) == len(list(folder.glob('DFL-MAT-*.npz'))) == 7
spells = replay.spells(folder,least=2,most=14)
counts = Counter()
with open('learning.csv','w') as file:
    writer = csv.writer(file)
    for i,(us,them,ball,c,_) in enumerate(spells):
        counts['seed'] = i
        episodes(us,them,ball,c,np.ones(len(c),bool),0,counts,writer)
del counts['seed']
print(len(spells),sum(len(q[2]) for q in spells)/300,counts)
