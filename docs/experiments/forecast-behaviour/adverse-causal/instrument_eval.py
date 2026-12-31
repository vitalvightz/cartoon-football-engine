from pathlib import Path
import sys
p=Path(sys.argv[1])/'mind/think.cpp';s=p.read_text()
s=s.replace('#include <functional>','#include <functional>\n#include <array>\n#include <vector>\n#include <limits>')
i=s.index('// One epoch per look')
s=s[:i]+'''// Disposable frozen-thought diagnostics. Never part of the candidate build.
struct AuditChoice {
    int purpose, n, current, liked, chosen;
    float natural, used, skill, heat, before, accumulated, sure;
    bool overridden;
    Option o[64]; uint32_t slots[64]; float draw[64], felt[64];
};
static int audit_mode=0; // 0 old, 1 corrected, 2 corrected/old spread, 3 old/corrected spread
static bool covariance_on=true;
static float audit_scales[2][6];
static std::vector<AuditChoice> audit_choices;
'''+s[i:]
s=s.replace('s.unsure[i] = n.doubt[i]+2*on*n.both[i]+on*on*n.doubt_v[i]+blur;', 's.unsure[i] = covariance_on ? n.doubt[i]+2*on*n.both[i]+on*on*n.doubt_v[i]+blur : n.doubt[i]+blur;')
old='''    std::sort(v, v+n); float spread = .5f*(v[n-1]-v[n/2]);        // how much there is between a good choice and a middling one'''
new=old+'''
    AuditChoice ac{}; ac.purpose=uint32_t(purpose);ac.n=n;ac.current=current<0?-1:int(slots[current]);ac.natural=spread;ac.skill=skill;ac.heat=heat;ac.before=m.doubt;
    if(audit_mode<2) audit_scales[audit_mode][ac.purpose]=spread;
    else if(audit_scales[audit_mode==2?0:1][ac.purpose]>=0){spread=audit_scales[audit_mode==2?0:1][ac.purpose];ac.overridden=true;}
    ac.used=spread;std::copy(o,o+n,ac.o);std::copy(slots,slots+n,ac.slots);
'''
assert old in s;s=s.replace(old,new)
old='''        float draw = luck(m, purpose, slots[i]), v = o[i].worth+heat*(1.5f-skill)*spread*draw;'''
new=old+'\n        ac.draw[i]=draw;ac.felt[i]=v;'
assert old in s;s=s.replace(old,new)
old='''        const float sure = W.sure*std::exp((m.chosen_at-now)/URGENT);'''
new=old+' ac.sure=sure;'
assert old in s;s=s.replace(old,new)
old='''    if (best != current) m.doubt = 0;'''
new='''    ac.accumulated=m.doubt;ac.liked=slots[liked];ac.chosen=slots[best];audit_choices.push_back(ac);
'''+old
assert old in s;s=s.replace(old,new)
p.write_text(s)
