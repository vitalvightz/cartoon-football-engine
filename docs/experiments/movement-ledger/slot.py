"""Prepare a temporary practice copy for the opening decision audit."""
from pathlib import Path
import shutil,sys
dest=Path(sys.argv[1])/'practice'
shutil.copytree('practice',dest)
p=dest/'mind/think.cpp'
s=p.read_text()
line='        q.worth = q.gain-q.price-q.effort; return q;'
assert s.count(line)==1
p.write_text('#include <cstdio>\n'+s.replace(line,Path(__file__).with_suffix('.inc').read_text()+line))
