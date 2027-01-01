from pathlib import Path
import sys
d=Path(sys.argv[1])/'practice/mind'
p=d/'worth.hpp';s=p.read_text()
s=s.replace('struct Undo;','''struct Undo;
// Candidate's reachable position when the next information can be acted on.
// All route times remain relative to the observed scene.
struct Response { float x,y,vx,vy,t; };''')
s=s.replace('Undo* undo = nullptr);     // undo:', 'Undo* undo = nullptr, const Response* response = nullptr);     // undo:')
s=s.replace('void opponent(int i, int from, int to);','void opponent(int i, int from, int to, const Response* response=nullptr);')
s=s.replace('void open_ground(int i, int from, int to);','void open_ground(int i, int from, int to, float notice=NOTICE);')
p.write_text(s)
p=d/'worth.cpp';s=p.read_text()
s=s.replace('void Moment::open_ground(int i, int from, int to) {','void Moment::open_ground(int i, int from, int to, float notice) {')
s=s.replace('likely(there[w]-NOTICE-room[i][w]);','likely(there[w]-notice-room[i][w]);')
s=s.replace('void Moment::opponent(int i, int from, int to) {','void Moment::opponent(int i, int from, int to, const Response* response) {')
needle='''    const float sure = call(s.unsure[SIDE+i]), place = s.unsure[SIDE+i]/(RUNS*RUNS);'''
rep='''    const float ax=response?response->x:x, ay=response?response->y:y, avx=response?response->vx:vx, avy=response?response->vy:vy;
    const float elapsed=response?response->t:0, notice=response?0:NOTICE;
    auto arrival = [&](float px,float py) { return elapsed+soon(ax,ay,avx,avy,px,py,ORDINARY.top,ORDINARY.accel); };
    const float sure = call(s.unsure[SIDE+i]), place = s.unsure[SIDE+i]/(RUNS*RUNS);'''
assert needle in s;s=s.replace(needle,rep,1)
s=s.replace('ro[w] = soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);','ro[w] = arrival(tx[w],ty[w]);',1)
s=s.replace('-NOTICE-ro[g/2*EACH+g%2]', '-notice-ro[g/2*EACH+g%2]',1)
s=s.replace('when[q][g]-NOTICE-soon(x, y, vx, vy, px[q][g], py[q][g], ORDINARY.top, ORDINARY.accel)','when[q][g]-notice-arrival(px[q][g],py[q][g])',1)
s=s.replace('takes[w] : comes[w]-NOTICE','takes[w] : comes[w]-notice',1)
s=s.replace('(there[w]-NOTICE-ro[w])*sure','(there[w]-notice-ro[w])*sure',1)
s=s.replace('if (to == WAYS) open_ground(i, GROUND, WAYS);','if (to == WAYS) open_ground(i, GROUND, WAYS,notice);',1)
s=s.replace('''        for (int w = from; w < to; w++) be[w] = spare(x, y, tx[w], ty[w], LONG, 1), ho[w] = in_front(x, y, vx, vy, tx[w], ty[w], LONG, there[w], sure);
        if (to > HERE && s.holder >= 0) ho[HERE] = in_front(x, y, vx, vy, s.ball_x+s.vx[s.holder]*MEETS, s.ball_y+s.vy[s.holder]*MEETS, LONG, IN_TIME-STEP_IN, sure);''','''        for (int w = from; w < to; w++) {
            const float left=std::max(0.f,there[w]-elapsed);
            be[w] = w==HERE ? spare(x,y,tx[w],ty[w],LONG,1) : spare(ax,ay,tx[w],ty[w],LONG,1)+gets_back(left)-gets_back(there[w]);
            ho[w] = in_front(ax,ay,avx,avy,tx[w],ty[w],LONG,left,sure);
        }
        if (to > HERE && s.holder >= 0) ho[HERE] = in_front(ax,ay,avx,avy,s.ball_x+s.vx[s.holder]*MEETS,s.ball_y+s.vy[s.holder]*MEETS,LONG,std::max(0.f,IN_TIME-STEP_IN-elapsed),sure);''',1)
# preserving exact arithmetic without response, no cancellation when elapsed 0
s=s.replace('spare(ax,ay,tx[w],ty[w],LONG,1)+gets_back(left)-gets_back(there[w])','spare(ax,ay,tx[w],ty[w],LONG,1)+(response ? gets_back(left)-gets_back(there[w]) : 0)',1)
s=s.replace('void Moment::move(int i, float x, float y, float vx, float vy, Undo* undo) {','void Moment::move(int i, float x, float y, float vx, float vy, Undo* undo, const Response* response) {')
s=s.replace('opponent(i, 0, WAYS); presses(i); }','opponent(i, 0, WAYS,response); presses(i); }',1)
p.write_text(s)
p=d/'think.cpp';s=p.read_text()
s=s.replace('struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; };','struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; bool present=false; };')
needle='''                b.move(SIDE+s.me, LONG-mx, WIDE-my, -ux*mv, -uy*mv, &undo);'''
rep='''                if (current && h==0 && im.present) {
                    float speed=s.vx*ux+s.vy*uy, distance=0;
                    run_on(NOTICE,s.legs,way.top_speed,speed,distance);
                    if(distance>=way.d) distance=way.d,speed=0;
                    const Response r{LONG-s.x-ux*distance,WIDE-s.y-uy*distance,-ux*speed,-uy*speed,NOTICE};
                    b.move(SIDE+s.me,LONG-s.x,WIDE-s.y,-s.vx,-s.vy,&undo,&r);
                } else b.move(SIDE+s.me, LONG-mx, WIDE-my, -ux*mv, -uy*mv, &undo);'''
assert needle in s;s=s.replace(needle,rep,1)
# separate name avoids speed name clash
s=s.replace('ux, uy, d, speed;', 'ux, uy, d, speed, top_speed;')
if 'float x[2], y[2], v[2], ux, uy, d;' in s:s=s.replace('float x[2], y[2], v[2], ux, uy, d;','float x[2], y[2], v[2], ux, uy, d, top_speed;')
s=s.replace('const float top = speed = s.legs.top*pace;', 'const float top = top_speed = speed = s.legs.top*pace;')
s=s.replace('const float top = s.legs.top*pace;', 'const float top = top_speed = s.legs.top*pace;')
needle='''    for (int h = 0; h < 2; h++) {
        auto spot ='''
rep='''    im.present=has>=SIDE && !m.sees.restart && m.sees.in_hands==NOBODY;
    for (int h = 0; h < 2; h++) {
        auto spot ='''
assert needle in s;s=s.replace(needle,rep,1)
needle='''if (im.worth_it[1]) im.at[1][h].imagine(moment(m, n, s.me, AHEAD[h], theirs, spot(theirs, n.him), loose ? n.t_them : 0), im.taste[1]);'''
rep='''if (im.worth_it[1]) {
            const bool present=im.present && h==0;
            im.at[1][h].imagine(moment(m,n,s.me,present?0:AHEAD[h],theirs,present?Point{m.sees.ball_x,m.sees.ball_y}:spot(theirs,n.him),loose?n.t_them:0),im.taste[1]);
        }'''
assert needle in s;s=s.replace(needle,rep,1)
p.write_text(s)
