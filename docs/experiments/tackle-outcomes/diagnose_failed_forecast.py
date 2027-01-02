"""Make an isolated diagnostic build that prints the existing failed picture.
Run on a temporary copy of candidate, not a production checkout. Then
run ordinary seed 8600320 to 31.04s and 8600171 to 59.51s.
Remove temporary diagnostic build after recording the evidence.
"""
from pathlib import Path
p=Path('practice/mind/think.cpp')
s=p.read_text()
needle='const float x = LONG-a.s.x[SIDE+s.me], y = WIDE-a.s.y[SIDE+s.me];'
assert s.count(needle)==1
p.write_text('#include <cstdio>\n'+s.replace(needle,needle+'''
                    if ((s.me==9 && std::fabs(now-30.633333f)<.001f) ||
                        (s.me==9 && std::fabs(now-31.033333f)<.001f) ||
                        (s.me==2 && std::fabs(now-59.491667f)<.001f)) {
                        const Way approach(s,bx,by,1);
                        const float c=coverage[h] ? coverage[h]->costs(!s.me,x,y) : costs(x,y);
                        std::fprintf(stderr,"FAILED_FORECAST %.5f who %d horizon %.2f p %.6f mine %.6f self %.6f %.6f v %.6f %.6f target %.6f %.6f approach %.6f %.6f failed %.6f %.6f direct_arrival %.6f debt %.6f\\n",now,s.me,AHEAD[h],win,mine,s.x,s.y,s.vx,s.vy,bx,by,approach.x[h],approach.y[h],x,y,soon(s.x,s.y,s.vx,s.vy,x,y,s.legs.top,s.legs.accel),price_of(c));
                    }
'''))
