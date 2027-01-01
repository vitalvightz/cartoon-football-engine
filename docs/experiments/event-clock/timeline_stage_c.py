from pathlib import Path
import sys
p=Path(sys.argv[1])/'practice/mind/think.cpp';s=p.read_text()
s=s.replace('bool ours, Point mine) : mine_x','bool ours, Point mine, float horizon=1) : mine_x',1)
s=s.replace('const float on = carries(1), ball','const float on = carries(horizon), ball',1)
needle='''    auto costs = [&](float x, float y) { const float c = places.costs(!s.me, x, y); return if_lost ? c+back*(if_lost->costs(!s.me, x, y)-c) : c; };'''
rep=needle+'''
    // The same two conditional outcomes already used in tactical valuation
    // can change a role only once that scene could be reached. Until then
    // the old responsibility still exists. No role is released merely
    // because the race will probably be won at some later time.
    std::optional<Places> role[2][2];
    const bool was_ours=m.side_on_ball>0;
    if(loose) for(int h=0;h<2;h++) for(int own=0;own<2;own++) {
        const Point p=bool(own)==was_ours?Point{m.place_x,m.place_y}:belongs(m,s,team,n,own);
        role[h][own].emplace(m,s,team,n,own,p,AHEAD[h]);
    }
    float role_p=p_without, role_meet=n.t_mates, self_win=0;
'''
assert needle in s;s=s.replace(needle,rep,1)
needle='''        for (int h = 0; h < 2; h++) open += .5f*(1-held[h])*costs(way.x[h], way.y[h]);'''
rep='''        for (int h = 0; h < 2; h++) {
            if(!loose) open += .5f*(1-held[h])*costs(way.x[h],way.y[h]);
            else {
                const bool ours_by=role_meet<=AHEAD[h], theirs_by=n.t_them<=AHEAD[h];
                const float old_own=was_ours*(role_p*!ours_by+(1-role_p)*!theirs_by);
                const float own=role_p*ours_by+old_own*(1-back), opp=1-own;
                // Hold is a conditional defensive contribution, not a release
                // of all positional costs before the opponent has the ball.
                const float relief=theirs_by?std::min(opp,held[h]):0;
                const float collecting=kind==Kind::win&&n.t_me<=AHEAD[h]?std::min(own,self_win):0;
                const float own_cost=role[h][1]->costs(!s.me,way.x[h],way.y[h]), opp_cost=role[h][0]->costs(!s.me,way.x[h],way.y[h]);
                open += .5f*((own-collecting)*own_cost+(opp-relief)*opp_cost);
                if(notes && (s.me==2||s.me==3)) std::fprintf(stderr,"CLOCK_ROLE,%.5f,%d,%d,%d,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\\n",now,s.me,int(kind),h,x,y,own,opp,collecting,relief,own_cost,opp_cost);
            }
        }'''
assert needle in s;s=s.replace(needle,rep,1)
needle='''                Option get = weigh(Kind::win, n.mine.x, n.mine.y, 1, q); const float lose_out = 1-likely(leads(n.first_me, n.first_them, n.them_at_mine, n.me_at_him)+n.start, n.out)*likely(n.first_mates-n.first_me);
                get.worth += get.price*(1-lose_out); get.price *= lose_out; add(get, meet);       // being out of his place costs him nothing if he gets it himself, before them and before his mates: once he has it he isn't charged for it either'''
rep='''                role_p=p_with; role_meet=n.first_me<n.first_mates?n.t_me:n.t_mates;
                self_win=likely(leads(n.first_me,n.first_them,n.them_at_mine,n.me_at_him)+n.start,n.out)*likely(n.first_mates-n.first_me);
                Option get=weigh(Kind::win,n.mine.x,n.mine.y,1,q);
                role_p=p_without; role_meet=n.t_mates; self_win=0;
                add(get,meet); // once conditional self control could occur, not during the approach'''
assert needle in s;s=s.replace(needle,rep,1)
p.write_text(s)
