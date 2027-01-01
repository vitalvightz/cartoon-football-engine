"""Only in an offline case replay. Remove selected generic role terms, including their reference."""
from pathlib import Path
import shutil,sys
dest=Path(sys.argv[1])/'practice'
shutil.copytree('practice',dest)
p=dest/'mind/think.cpp'
s=p.read_text()
key='            coverage[h].emplace(m, s, team, n, false, home, &scene);'
assert s.count(key)==1
s=s.replace(key,key+'''
            const int mask=std::atoi(std::getenv("OMIT"));
            if(s.me==2 && (now<.1f || (mask&1))) {
                auto& j=*coverage[h];
                for(int i=1;i<SIDE;i++) if(mask&(1<<i)) j.counts[i]=0;
                j.kept=j.left_open(j.mine_x,j.mine_y);
            }''')
p.write_text('#include <cstdlib>\n'+s)
