from pathlib import Path
import sys
d=Path(sys.argv[1])/'practice/mind'
p=d/'worth.hpp';s=p.read_text()
s=s.replace('float px[STEPS][ROLLS], py[STEPS][ROLLS], when[STEPS][ROLLS];','float preparation[SIDE], preparation_drift[SIDE], preparation_fade[SIDE];\n    float px[STEPS][ROLLS], py[STEPS][ROLLS], when[STEPS][ROLLS];',1)
p.write_text(s)
p=d/'worth.cpp';s=p.read_text()
s=s.replace('#include "worth.hpp"','#include "worth.hpp"\n#include "sight.hpp"',1)
needle='''    float bx = s.ball_x, by = s.ball_y; bool can = onside[j] = s.x[j] <= line; can = can && j != s.holder && s.x[j] > -50;'''
rep=needle+'''
    // Before the holder is turned towards this possible receiver, another
    // player has not necessarily begun the route-specific response. Keep
    // the motion already observed (including actual preparation) instead.
    if(undo){undo->keep(preparation+j,1);undo->keep(preparation_drift+j,1);undo->keep(preparation_fade+j,1);}
    preparation[j]=round_to(s.x[j],s.y[j]);
    preparation_fade[j]=std::exp(-preparation[j]/KEEPS);
    preparation_drift[j]=KEEPS*(1-preparation_fade[j]);
'''
assert needle in s;s=s.replace(needle,rep,1)
s=s.replace('const float first = round_to(s.x[j], s.y[j]), t =','const float first = preparation[j], t =',1)
needle='''    for (int w = from; w < to; w++) ro[w] = soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);'''
rep='''    float rx[SIDE],ry[SIDE],rvx[SIDE],rvy[SIDE];
    for(int j=from/EACH;j<std::min(to,CARRY)/EACH;j++){
        const float c=preparation_drift[j],f=preparation_fade[j];
        rx[j]=x>-50?clamp(x+vx*c,0,LONG):x;
        ry[j]=clamp(y+vy*c,0,WIDE);rvx[j]=vx*f;rvy[j]=vy*f;
    }
    auto arrival=[&](int j,float px,float py){
        return preparation[j]+soon(rx[j],ry[j],rvx[j],rvy[j],px,py,ORDINARY.top,ORDINARY.accel);
    };
    for (int w = from; w < to; w++) ro[w] = w<CARRY?arrival(w/EACH,tx[w],ty[w]):soon(x,y,vx,vy,tx[w],ty[w],ORDINARY.top,ORDINARY.accel);'''
assert needle in s;s=s.replace(needle,rep,1)
needle='''when[q][g]-NOTICE-soon(x, y, vx, vy, px[q][g], py[q][g], ORDINARY.top, ORDINARY.accel)'''
assert needle in s;s=s.replace(needle,'''when[q][g]-NOTICE-arrival(g/2,px[q][g],py[q][g])''',1)
needle='''        for (int w = from; w < to; w++) be[w] = spare(x, y, tx[w], ty[w], LONG, 1), ho[w] = in_front(x, y, vx, vy, tx[w], ty[w], LONG, there[w], sure);'''
rep='''        for (int w=from;w<to;w++){
            if(w<CARRY&&preparation[w/EACH]>0){
                const int j=w/EACH;const float left=there[w]-preparation[j];
                be[w]=spare(rx[j],ry[j],tx[w],ty[w],LONG,1)+gets_back(left)-gets_back(there[w]);
                ho[w]=in_front(rx[j],ry[j],rvx[j],rvy[j],tx[w],ty[w],LONG,left,sure);
            }else be[w]=spare(x,y,tx[w],ty[w],LONG,1),ho[w]=in_front(x,y,vx,vy,tx[w],ty[w],LONG,there[w],sure);
        }'''
assert needle in s;s=s.replace(needle,rep,1)
p.write_text(s)
