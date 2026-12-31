// Exercise the real chooser and random addressing, without exporting a test-only API.
#include "mind/think.cpp"
#include "world.hpp"
#include <memory>
#include <cassert>
#include <iostream>
using namespace mind;

struct Choices {
    Option o[64]; uint32_t slots[64]; int n = 0;
    int add(Option q, uint32_t slot) { return offer(o, slots, n, q, slot); }
    int index(uint32_t slot) const { for (int i=0; i<n; i++) if (slots[i]==slot) return i; return -1; }
    Notes pick(Mind& m, float skill, Draw purpose, int current=-1, float spread=-1) {
        Notes notes{}; choose(m,o,slots,n,spread<0?choice_spread(o,n):spread,purpose,skill,.22f,current,1,&notes); return notes;
    }
};
static Option option(int i, float worth) { return {Kind::pass,int8_t(i),float(25+i),34,.8f,worth,worth,0,0}; }
static Choices six(bool reversed=false) {
    Choices c; const float values[]={.01f,.0098f,.006f,.005f,.004f,.003f};
    for (int j=0;j<6;j++) { int i=reversed?5-j:j; c.add(option(i,values[i]), 10+i); }
    return c;
}
// Independent covariance arithmetic: same observed means, and the same marginal
// uncertainty at now, then one future propagation (including a negative cross term).
static void forecast_covariance() {
    Mind m; begin(m,1); m.sees.ball_x=42; m.sees.ball_y=34; m.holder=6; m.started=true;
    m.side_on_ball=1; m.place_x=41; m.place_y=31;
    Self self{}; self.me=5; self.x=41; self.y=31; self.knows=1; self.rated.teamwork=.75f;
    TeamPlan team{};
    for(int i=0;i<ALL;i++) { m.sees.playing[i]=i!=20; m.sees.who[i]={float(20+2*i),float(15+i),2,-1,.3f,2,(i%2 ? -.4f : .8f),1.5f}; }
    Now n{}; float now=1.1f; place_everyone(m,self,team,now,n);
    for(int i=0;i<ALL;i++) {
        if(i==self.me || i==20) { assert(n.both[i]==0 && n.doubt_v[i]==0); continue; }
        const Seen& w=m.sees.who[i]; const float t=now-w.at, c=carries(t), f=1-c/KEEPS;
        float old=doubt_after(w,t,wanders(far(w.x,w.y,m.sees.ball_x,m.sees.ball_y)));
        float leans=i && i<SIDE ? old/(old+IN_PLACE*IN_PLACE) : 0;
        assert(std::fabs(n.doubt[i]-old*(1-leans))<1e-5f);
        assert(std::fabs(n.vx[i]-w.vx*f)<1e-6f);
        Seen advanced=w; drift(advanced,t,wanders(far(w.x,w.y,m.sees.ball_x,m.sees.ball_y)));
        assert(std::fabs(n.both[i]-advanced.both*(1-leans))<1e-5f && std::fabs(n.doubt_v[i]-advanced.doubt_v)<1e-5f);
        assert(n.doubt[i]*n.doubt_v[i]+1e-5f>=n.both[i]*n.both[i]);
    }
    const Point ball{42,34};
    for(float t:{0.f,.15f,.9f,1.6f}) {
        Scene a=moment(m,n,self.me,t,6,ball,t);
        Now zero=n;
        for(int i=0;i<ALL;i++) zero.both[i]=zero.doubt_v[i]=0;
        Scene z=moment(m,zero,self.me,t,6,ball,t);
        const float c=carries(t);
        for(int i=0;i<ALL;i++) {
            assert(a.x[i]==z.x[i] && a.y[i]==z.y[i] && a.vx[i]==z.vx[i] && a.vy[i]==z.vy[i]);
            assert(std::fabs(z.unsure[i]-n.doubt[i]-strays_by(t))<1e-5f);
            assert(std::fabs(a.unsure[i]-z.unsure[i]-2*c*n.both[i]-c*c*n.doubt_v[i])<2e-5f);
            assert(a.unsure[i]>=0);
        }
    }
    const float t=.9f,u=1.6f; Scene a=moment(m,n,self.me,t,6,ball,t); Now there=n;
    std::copy(a.unsure,a.unsure+ALL,there.doubt); rebase_motion_uncertainty(there,t);
    Scene b=moment(m,there,self.me,u,6,ball,u);
    Scene direct=moment(m,n,self.me,t+u,6,ball,t+u);
    for(int i=0;i<ALL;i++) assert(std::fabs((b.unsure[i]-strays_by(t)-strays_by(u))-(direct.unsure[i]-strays_by(t+u)))<4e-5f);
    // With identical positions and risk, the old uncertainty mechanism regresses
    // extreme pressure beliefs toward its existing prior in both directions.
    Now lanes=n;
    lanes.x[SIDE+1]=42.5f; lanes.y[SIDE+1]=34; lanes.vx[SIDE+1]=lanes.vy[SIDE+1]=0;
    lanes.x[SIDE+2]=100; lanes.y[SIDE+2]=60; lanes.vx[SIDE+2]=lanes.vy[SIDE+2]=0;
    Now known=lanes; for(int i=0;i<ALL;i++) known.both[i]=known.doubt_v[i]=0;
    Moment precise, uncertain; precise.imagine(moment(m,known,self.me,.9f,6,ball,.9f),Taste{1,0}); uncertain.imagine(moment(m,lanes,self.me,.9f,6,ball,.9f),Taste{1,0});
    assert(precise.near[1]==uncertain.near[1] && precise.near[2]==uncertain.near[2]);
    assert(uncertain.rush[1]>precise.rush[1] && uncertain.rush[2]<precise.rush[2]);
    std::cout<<"Near pressure "<<1-precise.rush[1]<<" -> "<<1-uncertain.rush[1]<<", distant "<<1-precise.rush[2]<<" -> "<<1-uncertain.rush[2]<<" (same geometry)\n";
    std::cout << "Forecast covariance: unchanged present means; exact marginal and rebasing checks passed\n";
}
// An unrelated player's accepted or exact look cannot advance physical execution luck.
static void world_random_sources() {
    using namespace pitch;
    constexpr int passer=6, receiver=9, observer=14;
    const double xy[ALL][2]={{5,34},{20,10},{20,26},{20,42},{20,58},{35,10},{52.5,34},{35,58},{70,15},{64,34},{70,55},
        {100,34},{88,10},{88,26},{88,42},{88,54},{75,8},{76,34},{75,60},{57,19},{58,34},{57,49}};
    for(bool receiving:{false,true}) for(bool exact:{false,true}) {
        auto a=std::make_unique<World>(), b=std::make_unique<World>();
        Side sides[2]{}; Start start{};
        for(int i=0;i<ALL;i++) {
            start.x[i]=xy[i][0]; start.y[i]=xy[i][1];
            sides[i/SIDE].who[i%SIDE]={.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75};
            sides[i/SIDE].knows[i%SIDE]=.75f;
        }
        start.ball_x=start.x[receiving?receiver:passer]; start.ball_y=34; start.holder=receiving?NOBODY:passer;
        a->begin(sides,start,{false,false},74101);
        a->now=.3; a->now_tick=36; a->remember(); a->now=.5; a->now_tick=60; a->remember();
        a->men[observer].gaze=a->men[observer].facing=M_PI;
        a->minds[observer].look_x=LONG-start.ball_x; a->minds[observer].look_y=WIDE-start.ball_y;
        a->minds[passer].doing={Kind::pass,receiver,64,34,1,0,0,0,0}; a->minds[passer].chosen_at=0;
        if(receiving) { a->ball.vx=20; a->kicker=a->last_touch=passer; a->kicked_at=-.5; a->meant_for=receiver; }
        static_cast<State&>(*b)=*a;
        b->on.sees_all=exact; b->look(observer); b->on.sees_all=false;
        assert(a->luck.s==b->luck.s && a->sight_luck.s!=b->sight_luck.s);
        const uint64_t av=a->sight_luck.s,bv=b->sight_luck.s;
        if(receiving) { Ball before=a->ball; before.x-=.1; a->touches(before); b->touches(before); }
        else { assert(a->kick(passer)); assert(b->kick(passer)); }
        assert(a->sight_luck.s==av && b->sight_luck.s==bv && a->luck.s==b->luck.s);
        assert(a->holder==b->holder && a->ball.vx==b->ball.vx && a->ball.vy==b->ball.vy && a->ball.vz==b->ball.vz);
        assert(!a->events.empty() && !b->events.empty() && a->events.back().what==b->events.back().what);
    }
    std::cout<<"Sight/execution random sources: exact kick/touch isolation passed\n";
}
// If he had enough doubt to reconsider, and chose the same intention afresh,
// the old permission must not survive to the next unrelated thought.
static void reaffirmed_intention() {
    int observed=0, reconsidered=0, viable=0;
    for(uint32_t seed=1;seed<=1024;seed++) {
        Mind m; begin(m,seed); m.choices=17; m.chosen_at=m.doubted_at=1; m.doubt=W.sure;
        Choices a=six(); const int current=a.index(10);
        auto first=m; Notes q=a.pick(first,.5f,Draw::possession,current);
        if(q.chosen!=current || q.kept) continue;
        ++observed;
        assert(first.doubt==0);
        ++first.choices;
        first.chosen_at=first.doubted_at=1;
        auto fresh=first; fresh.doubt=W.sure;
        Notes reconsider=a.pick(fresh,.5f,Draw::possession,current);
        if(reconsider.chosen!=current) {
            ++reconsidered;
            assert(a.o[reconsider.chosen].worth<a.o[current].worth);
            const Notes follow=a.pick(first,.5f,Draw::possession,current);
            assert(follow.chosen==current); // same inferior alternative with no new permission
        }
        Choices better; better.add(a.o[current],a.slots[current]); better.add(option(8,.05f),91);
        auto changed=first; Notes real=better.pick(changed,.5f,Draw::possession,current);
        viable+=better.slots[real.chosen]==91;
    }
    assert(observed>0 && reconsidered>0 && viable==observed);
    // A close but repeatedly better alternative must still build evidence.
    // Suppress draws here solely to isolate the existing leaky accumulation law.
    Choices close=six(); Mind pending; begin(pending,1); pending.chosen_at=pending.doubted_at=1;
    const int current=close.index(11), preferred=close.index(10);
    float now=1;
    Notes first{}; choose(pending,close.o,close.slots,close.n,choice_spread(close.o,close.n),Draw::possession,.5f,0,current,now,&first);
    assert(first.chosen==current && first.doubt>0 && first.doubt<first.sure);
    bool moved=false;
    for(int look=0;look<16 && !moved;look++) {
        ++pending.choices; now+=.25f;
        Notes q{}; choose(pending,close.o,close.slots,close.n,choice_spread(close.o,close.n),Draw::possession,.5f,0,current,now,&q);
        moved=q.chosen==preferred;
    }
    assert(moved);

    std::cout<<"Reaffirmed intention: "<<observed<<" reconsiderations consumed; "<<reconsidered<<" later noise-only changes blocked; real stronger alternative "<<viable<<" retained\n";
}
static void reference_extensions() {
    int checks=0, stronger_wins=0, additional_wins=0;
    for(uint32_t seed=1;seed<=1024;seed++) for(Draw purpose:{Draw::movement,Draw::possession,Draw::reception})
        for(float skill:{.2f,.5f,.9f}) {
        Choices a=six(), more=six(true);
        // Freeze a current reference search, not the eventual selection list.
        const float ref=choice_spread(a.o,a.n);
        for(int j=0;j<8;j++) {
            auto q=option(j,-.02f-.001f*j); q.x=50+j; more.add(q,100+j);
        }
        assert(choice_spread(more.o,more.n)!=ref && more.n==a.n+8);
        Mind x; begin(x,seed);x.choices=17;x.chosen_at=x.doubted_at=1; x.doubt=.15f;auto y=x;
        auto p=a.pick(x,skill,purpose,a.index(11),ref), q=more.pick(y,skill,purpose,more.index(11),ref);
        for(int i=0;i<a.n;i++) assert(p.felt[i]==q.felt[more.index(a.slots[i])]);
        assert(a.slots[p.chosen]==more.slots[q.chosen]);
        assert(x.doubt==y.doubt&&p.doubt==q.doubt&&p.sure==q.sure&&p.kept==q.kept); ++checks;
        Choices extra=six(); extra.add(option(8,.05f),91);
        Mind strong;begin(strong,seed);strong.choices=17;strong.chosen_at=strong.doubted_at=1;
        auto chosen=extra.pick(strong,skill,purpose,extra.index(11),ref);
        stronger_wins+=extra.slots[chosen.chosen]==91;
        Choices viable=six(); viable.add(option(8,.0097f),91);
        Mind free;begin(free,seed);free.choices=17;
        auto pick=viable.pick(free,skill,purpose,-1,ref);
        additional_wins+=viable.slots[pick.chosen]==91;
    }
    assert(stronger_wins==checks && additional_wins>0);
    std::cout<<"Reference independent of extensions: "<<checks<<" exact shared value/doubt comparisons; "<<stronger_wins<<" stronger and "<<additional_wins<<" viable additional choices won\n";
}
// Reuse the execution contact arithmetic exactly; distinguish an actual
// early body crossing from a leg that cannot yet be extended. The latter
// uses the recorded 230042 release geometry, not a match-outcome target.
static void clearance_contact() {
    for (bool keeper : {false, true}) for (double stretch : {0., .1, .5, 1.}) {
        const double old = keeper ? .3+(1.6-.3)*stretch : .25+(.9-.25)*stretch;
        assert(contact_reach(stretch,keeper)==old);
    }
    for (bool keeper : {false,true}) for (bool ready : {false,true})
        for (double fast : {0., 6., 11., 20., 29.}) for (double keeps : {.4,.65,.95}) {
            const double old=std::clamp(1.25-(fast*(1.3-.6*keeps)-(keeper ? 14 : 9))/14-(!ready ? .7 : 0),.05,1.);
            assert(touch_control(fast,keeps,keeper,ready)==old);
        }
    Picture p{}; p.ball_x=26.21603f; p.ball_y=37.76661f; p.ball_z=.11f;
    p.ball_vx=13.55565f; p.ball_vy=-1.41872f; p.ball_rolls_at=std::hypot(p.ball_vx,p.ball_vy)*5/7;
    const Path way=path(p,.75f); Point before{}, corrected{}, through{};
    const float old=meets(p,way,27.75714f,37.08928f,0,0,ORDINARY,.75f,before);
    const float now=meets(p,way,27.75714f,37.08928f,0,0,ORDINARY,.75f,corrected,nullptr,NOTICE);
    const Point near=ball_ahead(p,.1f,.75f);
    const float hit=meets(p,way,near.x,near.y,0,0,ORDINARY,.75f,through,nullptr,NOTICE);
    assert(old < NOTICE && now > NOTICE && hit < NOTICE);
    assert(touch_control(20,.65,false,false)<touch_control(20,.65,false,true));
    std::cout<<"Clearance contact: recorded pre-reaction miss "<<old<<" -> "<<now<<", direct body contact "<<hit<<"; execution equations exact\n";
}
int main() {
    clearance_contact();
    reference_extensions();
    world_random_sources();
    forecast_covariance();
    reaffirmed_intention();
    int low_errors=0, high_errors=0, strong_wins=0, changed_epoch=0;
    for (uint32_t seed=1;seed<=1024;seed++) {
        Mind m; begin(m,seed); m.choices=17; m.chosen_at=m.doubted_at=1;
        Choices a=six(), b=six(true), c=six();
        c.add(a.o[0],a.slots[0]); c.add(a.o[0],80); // same action twice, including another description
        assert(c.n==a.n);
        Choices d; d.add(option(5,.9f),85); // even a flattering duplicate cannot gain a second ticket
        for(int i=5;i>=0;i--) d.add(a.o[i],a.slots[i]);
        assert(d.n==a.n && d.index(15)>=0 && d.index(85)<0 && d.o[d.index(15)].worth==a.o[a.index(15)].worth);
        auto x=m,y=m,z=m,w=m;
        Notes aa=a.pick(x,.5f,Draw::possession,a.index(10)), bb=b.pick(y,.5f,Draw::possession,b.index(10)), cc=c.pick(z,.5f,Draw::possession,c.index(10)), dd=d.pick(w,.5f,Draw::possession,d.index(10));
        assert(a.slots[aa.chosen]==b.slots[bb.chosen] && a.slots[aa.chosen]==c.slots[cc.chosen] && a.slots[aa.chosen]==d.slots[dd.chosen]);
        assert(x.doubt==y.doubt && x.doubt==z.doubt && x.doubt==w.doubt && aa.kept==bb.kept);
        for(int i=0;i<a.n;i++) { assert(aa.felt[i]==bb.felt[b.index(a.slots[i])] && aa.felt[i]==cc.felt[c.index(a.slots[i])] && aa.felt[i]==dd.felt[d.index(a.slots[i])]); }
        Choices more=six(); more.add(option(7,-.02f),90); auto extra=m, original=m;
        const float reference=choice_spread(a.o,a.n);
        const Notes q=more.pick(extra,.5f,Draw::possession,-1,reference), p=a.pick(original,.5f,Draw::possession);
        assert(choice_spread(more.o,more.n)!=reference); // old menu statistic would have changed
        for(int i=0;i<a.n;i++) assert(p.felt[i]==q.felt[more.index(a.slots[i])]);
        assert(a.slots[p.chosen]==more.slots[q.chosen]);
        assert(extra.choices==m.choices && original.choices==m.choices);
        for(Draw purpose:{Draw::lapse,Draw::search,Draw::cadence,Draw::reception}) assert(chance(extra,purpose)==chance(original,purpose));
        auto low=m,high=m,next=m; ++next.choices;
        low_errors+=a.slots[a.pick(low,0,Draw::possession).chosen]!=10;
        high_errors+=a.slots[a.pick(high,1,Draw::possession).chosen]!=10;
        changed_epoch+=a.slots[a.pick(next,.5f,Draw::possession).chosen]!=a.slots[p.chosen];
        Choices stronger=six(); stronger.add(option(8,.05f),91); auto strong=m;
        strong_wins+=stronger.slots[stronger.pick(strong,.5f,Draw::possession,0).chosen]==91;
        // Equal best raw values: stable tie resolution is still variable across looks/seeds.
        Choices tie; tie.add(option(1,.01f),16); tie.add(option(2,.01f),17); Choices tie_reverse; tie_reverse.add(tie.o[1],17); tie_reverse.add(tie.o[0],16); auto tm=m,tn=m;
        assert(tie.slots[tie.pick(tm,.5f,Draw::movement).chosen]==tie_reverse.slots[tie_reverse.pick(tn,.5f,Draw::movement).chosen]);
    }
    assert(low_errors>high_errors && high_errors>0 && changed_epoch>0 && strong_wins>1000);
    Choices distinct; Option move{Kind::go,NOBODY,20,20,.35f,.01f,.01f,0,0}; distinct.add(move,1); distinct.add(move,2); move.pace=.6f; distinct.add(move,3); move.x=std::nextafter(move.x,21.f); distinct.add(move,4); assert(distinct.n==3);
    auto ground=option(2,.01f); distinct.add(ground,5); auto air=ground; air.kind=Kind::cross; distinct.add(air,6); ground.who=3; distinct.add(ground,7); assert(distinct.n==6);
    std::cout << "1024 seeds: low/high rating non-best "<<low_errors<<"/"<<high_errors<<", new epoch changes "<<changed_epoch<<", stronger action wins "<<strong_wins<<"\n";
}
