"""Run on temporary copy of refined candidate only; no runtime diagnostics committed."""
from pathlib import Path
import sys
p=Path('practice/mind/think.cpp');s=p.read_text()
needle='a.move(SIDE+s.me, LONG-pose.x, WIDE-pose.y, -pose.vx, -pose.vy);'
assert s.count(needle)==1
logging='''
                    if ((s.me==9 && std::fabs(now-30.633333f)<.001f) ||
                        (s.me==9 && std::fabs(now-31.033333f)<.001f) ||
                        (s.me==2 && std::fabs(now-59.491667f)<.001f)) {
                        std::fprintf(stderr,"REACHABLE_FORECAST %.5f who %d horizon %.2f p %.6f mine %.6f contact %.6f before %d self %.6f %.6f at_contact %.6f %.6f pose %.6f %.6f direct_arrival %.6f after_arrival %.6f\\n",now,s.me,AHEAD[h],win,mine,contact,before,s.x,s.y,at_contact.x,at_contact.y,pose.x,pose.y,soon(s.x,s.y,s.vx,s.vy,pose.x,pose.y,s.legs.top,s.legs.accel),soon(at_contact.x,at_contact.y,at_contact.vx,at_contact.vy,pose.x,pose.y,s.legs.top,s.legs.accel));
                    }
'''
if '--all' in sys.argv:
    start=logging.index('if ((')
    end=logging.index(' {',start)
    logging=logging[:start]+'if (true)'+logging[end:]
p.write_text('#include <cstdio>\n'+s.replace(needle,needle+logging))
