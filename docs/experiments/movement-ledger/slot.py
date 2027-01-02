"""Prepare a temporary practice copy for the opening decision audit."""
from pathlib import Path
import shutil,sys
dest=Path(sys.argv[1])/'practice'
shutil.copytree('practice',dest)
p=dest/'mind/think.cpp'
s=p.read_text()
line='        q.worth = q.gain-q.price-q.effort; return q;'
assert s.count(line)==1
probe=Path(__file__).with_suffix('.inc').read_text()
if 'unavoidable[SIDE]' in s:
    probe=probe.replace('                done[x<35]=true;', '                done[x<35]=true;\n'+Path(__file__).with_name('recovery.inc').read_text())
    probe=probe.replace('if(k)d=std::min(d,j.near[k]);','if(k)d=std::min(d,j.near[k]); if(k && k<SIDE) {float ax=way.x[h]-a,ay=way.y[h]-b; d=std::max(d,std::min(j.unavoidable[k],ax*ax+ay*ay));}')
p.write_text('#include <cstdio>\n'+s.replace(line,probe+line))
