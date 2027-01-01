"""Build a throwaway diagnostic copy. Never change the evaluated checkout."""
import shutil,sys
from pathlib import Path
dest=Path(sys.argv[1])/'practice'
shutil.copytree('practice',dest)
p=dest/'mind/think.cpp'
s='#include <cstdio>\n#include <cstdlib>\nstatic thread_local int arm;\n'+p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('if (!defence) return {now.x[i]', 'if (!defence || (arm==1 && i<SIDE) || (arm==2 && i>=SIDE)) return {now.x[i]')
edit('if (!coverage[h]) {','''if (arm==3) {
                open+=.5f*(1-outcome.held[h])*costs(way.x[h],way.y[h]);
                continue;
            }
            if (!coverage[h]) {''')
edit('add(run.worth > fast.worth','add(arm!=4 && run.worth > fast.worth')
edit('const Outcome duel{','Outcome duel{')
edit('Option get = weigh(Kind::win, bx','''if (arm==5) {
                    // Reconstruct only the leaked direct sprint delay, for attribution.
                    float h[2]{};
                    imagine(im,s,Way(s,clamp(last_x,1,104),clamp(last_y,1,67),1),p_without,nullptr,h,successor ? &*successor : nullptr,future_weight);
                    duel.held[0]=h[0]; duel.held[1]=h[1];
                }
                Option get = weigh(Kind::win, bx''')
edit('auto approach = [&](float x, float y, MoveSlot slot) {','float last_x=0,last_y=0; auto approach = [&](float x, float y, MoveSlot slot) { last_x=x;last_y=y;')
edit('if (holder == s.me) with_it', '''if (s.me && holder>=SIDE && !m.sees.restart && m.sees.in_hands==NOBODY && m.sees.ball_x>70) {
        float bx=m.sees.ball_x, by=m.sees.ball_y, gap=far(s.x,s.y,bx,by);
        bool closest=true;
        for(int j=1;j<SIDE;j++) if(j!=s.me && m.sees.playing[j] && far(n.x[j],n.y[j],bx,by)<gap) closest=false;
        if(closest) {
            FILE* f=std::fopen(std::getenv("PRESSURE_LOG"),"a");
            std::fprintf(f,"%u,%.6f,%d,%d,%.4f,%.4f,%.4f",m.seed,now,s.me,holder,gap,s.x,bx);
            for(arm=0;arm<=5;arm++){
                Mind copy=m; Now picture=n; Shout call=shout;
                without_it(copy,s,team,picture,now,call,nullptr,false);
                auto q=copy.doing;
                Way w(s,q.x,q.y,q.kind==Kind::win?1:q.pace);
                std::fprintf(f,",%d,%.4f,%.4f,%.4f,%.5f,%.7f,%.7f,%.7f",int(q.kind),q.x,q.y,q.pace,gap-far(w.x[1],w.y[1],bx,by),q.gain,q.price,q.effort);
            }
            arm=0;
            std::fprintf(f,"\\n"); std::fclose(f);
        }
    }
    if (holder == s.me) with_it''')
p.write_text(s)
