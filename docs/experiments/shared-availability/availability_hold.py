from pathlib import Path
import sys
d=Path(sys.argv[1])/'practice/mind'
p=d/'worth.hpp';s=p.read_text()
s=s.replace('float px[STEPS][ROLLS], py[STEPS][ROLLS], when[STEPS][ROLLS];','float response_time[SIDE], response_drift[SIDE], response_fade[SIDE];\n    float px[STEPS][ROLLS], py[STEPS][ROLLS], when[STEPS][ROLLS];',1)
p.write_text(s)
p=d/'worth.cpp';s=p.read_text().replace('#include "worth.hpp"','#include "worth.hpp"\n#include "sight.hpp"',1)
needle='''    float bx = s.ball_x, by = s.ball_y; bool can = onside[j] = s.x[j] <= line; can = can && j != s.holder && s.x[j] > -50;'''
rep=needle+'''
    // A physical interception may be possible, but dependable goal-side
    // delay at reception must account for continuing observed movement
    // until this particular future action gives a player new information.
    if(undo){undo->keep(response_time+j,1);undo->keep(response_drift+j,1);undo->keep(response_fade+j,1);}
    const float preparation=round_to(s.x[j],s.y[j]);
    response_time[j]=s.safe?0:.15f+preparation+NOTICE;
    response_fade[j]=std::exp(-response_time[j]/KEEPS);
    response_drift[j]=KEEPS*(1-response_fade[j]);
'''
assert needle in s;s=s.replace(needle,rep,1)
s=s.replace('const float first = round_to(s.x[j], s.y[j]), t =','const float first = preparation, t =',1)
needle='''        for (int w = from; w < to; w++) be[w] = spare(x, y, tx[w], ty[w], LONG, 1), ho[w] = in_front(x, y, vx, vy, tx[w], ty[w], LONG, there[w], sure);'''
rep='''        float rx[SIDE],ry[SIDE],rvx[SIDE],rvy[SIDE];
        for(int j=from/EACH;j<std::min(to,CARRY)/EACH;j++){
            const float c=response_drift[j],f=response_fade[j];
            rx[j]=x>-50?clamp(x+vx*c,0,LONG):x;ry[j]=clamp(y+vy*c,0,WIDE);rvx[j]=vx*f;rvy[j]=vy*f;
        }
        for(int w=from;w<to;w++){
            if(w<CARRY&&!s.safe){
                const int j=w/EACH;const float left=std::max(0.f,there[w]-response_time[j]);
                be[w]=spare(rx[j],ry[j],tx[w],ty[w],LONG,1)+gets_back(left)-gets_back(there[w]);
                ho[w]=in_front(rx[j],ry[j],rvx[j],rvy[j],tx[w],ty[w],LONG,left,sure);
            }else be[w]=spare(x,y,tx[w],ty[w],LONG,1),ho[w]=in_front(x,y,vx,vy,tx[w],ty[w],LONG,there[w],sure);
        }'''
assert needle in s;s=s.replace(needle,rep,1)
p.write_text(s)
