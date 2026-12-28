import sys,pickle; F=sys.argv[1]; sys.path.insert(0,F)
from practice import real,lab
lab.lib(); A=dict(level=75,formation='4-3-3'); pickle.dump(lab.many([(real._run,120001+s,120,A,A,{}) for s in range(48)]),open(sys.argv[2],'wb'))
