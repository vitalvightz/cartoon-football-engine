from pathlib import Path
import sys
for root in map(Path,sys.argv[1:]):
 p=root/'practice'
 (p/'audit_capture.hpp').write_text('''#pragma once
#include <cstdio>
#include <cstdint>
#include "mind/mind.hpp"
namespace pitch {
extern FILE* audit_snap;
extern FILE* audit_log;
struct AuditSnapshot {
 int player, holder; float now; bool explains;
 uint64_t pitch_rng;
 mind::Mind before, after; mind::Self self; mind::TeamPlan team;
 double ball[6], actual[22][4];
};
}
''')
 f=p/'world.cpp';s=f.read_text()
 s=s.replace('#include "world.hpp"','#include "world.hpp"\n#include "audit_capture.hpp"')
 s=s.replace('namespace pitch {\nusing namespace mind;','namespace pitch {\nusing namespace mind;\nFILE* audit_snap=nullptr; FILE* audit_log=nullptr;',1)
 old='Self s = feels(i); Mind& m = minds[i]; Shout shout; auto from'
 new='Self s = feels(i); Mind& m = minds[i]; Shout shout; AuditSnapshot cap{}; if(audit_snap) { cap.player=i; cap.holder=holder; cap.now=now; cap.explains=keeps; cap.pitch_rng=luck.s; cap.before=m; cap.self=s; cap.team=sides[i/SIDE].plan; cap.ball[0]=ball.x;cap.ball[1]=ball.y;cap.ball[2]=ball.z;cap.ball[3]=ball.vx;cap.ball[4]=ball.vy;cap.ball[5]=ball.vz;for(int j=0;j<ALL;j++){cap.actual[j][0]=men[j].x;cap.actual[j][1]=men[j].y;cap.actual[j][2]=men[j].vx;cap.actual[j][3]=men[j].vy;}} auto from'
 assert old in s;s=s.replace(old,new)
 old='    if (!thought) return;\n    if (noting)'
 new='    if (!thought) return;\n    if (audit_snap) { cap.after=m; std::fwrite(&cap,sizeof cap,1,audit_snap); }\n    if (noting)'
 assert old in s;s=s.replace(old,new)
 old='bool World::kick(int i, const Ball* coming) {\n    Man& m'
 new='bool World::kick(int i, const Ball* coming) {\n    const uint64_t before_rng=luck.s;\n    Man& m'
 assert old in s;s=s.replace(old,new)
 old='    tell(KICKED, i, meant_for, int(o.kind), tx, ty);'
 new='''    if(audit_log) std::fprintf(audit_log,"K %.9g %d %d %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %llu %llu %.9g %.9g %.9g\\n",now,i,meant_for,int(o.kind),tx,ty,ball.x,ball.y,ball.vx,ball.vy,ball.vz,(unsigned long long)before_rng,(unsigned long long)luck.s,crowd,m.vx,m.vy);
    tell(KICKED, i, meant_for, int(o.kind), tx, ty);'''
 assert old in s;s=s.replace(old,new)
 old='    if ((keeper || ball.z <= KNEE) && luck.unit() > holds) {'
 new='''    if(audit_log) { Luck probe=luck; double u=(keeper || ball.z <= KNEE)?probe.unit():-1; std::fprintf(audit_log,"T %.9g %d %.9g %.9g %.9g %.9g %.9g %.9g %llu\\n",now,near,ball.x,ball.y,fast,seen,holds,u,(unsigned long long)luck.s); }
    if ((keeper || ball.z <= KNEE) && luck.unit() > holds) {'''
 assert old in s;s=s.replace(old,new)
 old='if (d >= .5 || d < 1e-9) continue;'
 new=old+' if (audit_log && (i==5 || j==5)) std::fprintf(audit_log,"C %.9g %d %d %.9g\\n",now,i,j,d);'
 assert old in s;s=s.replace(old,new)
 old='extern "C" {        // for lab.py\nusing namespace pitch;'
 new=old+'''\nvoid audit_capture(const char* snap,const char* log) { if(audit_snap)std::fclose(audit_snap); if(audit_log)std::fclose(audit_log);audit_snap=snap?std::fopen(snap,"wb"):nullptr;audit_log=log?std::fopen(log,"w"):nullptr; }'''
 assert old in s;s=s.replace(old,new)
 f.write_text(s)
 f=p/'look.cpp';s=f.read_text().replace('#include "world.hpp"','#include "world.hpp"\n#include "audit_capture.hpp"')
 s=s.replace('void World::look(int i) {','void World::look(int i) {\n    const uint64_t audit_before=luck.s; unsigned audit_mask=0;')
 old='if (wrong > 20*w.doubt) continue;'
 assert old in s;s=s.replace(old,old+' audit_mask |= 1u<<j;')
 old='    if (last.in_hands == i) p.in_hands = k;'
 new=old+'''\n    if(audit_log) std::fprintf(audit_log,"L %.9g %d %llu %llu %u\\n",now,i,(unsigned long long)audit_before,(unsigned long long)luck.s,audit_mask);'''
 assert old in s;s=s.replace(old,new)
 f.write_text(s)
