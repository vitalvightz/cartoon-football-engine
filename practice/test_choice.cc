// Exercise the real chooser and random addressing, without exporting a test-only API.
#include "mind/think.cpp"
#include "world.hpp"
#include <memory>
#include <cassert>
#include <iostream>
#include <cstdio>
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
    Now n{}; float now=1.1f;
    // Without a known possession side there is no keeper-role prior; retain
    // the original covariance-only arithmetic and its exact tolerances.
    m.side_on_ball=0; place_everyone(m,self,team,now,n); m.side_on_ball=1;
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
// Goalkeeper memory: compare role evidence against the actual retained visual
// estimate, not an artificially teleported future Scene.
static void keeper_role_memory() {
    for (int side : {-1,1}) for (int who : {0,SIDE}) {
        Mind m; begin(m,1); m.started=true; m.side_on_ball=side;
        m.sees.ball_x=who?80:25; m.sees.ball_y=24; m.sees.ball_seen=60; m.sees.ball_at=60;
        m.sees.ball_doubt=.01f;
        m.sees.playing[who]=true; m.sees.playing[5]=true;
        Self self{}; self.me=5; self.x=52; self.y=34; TeamPlan team{};
        const Point role=keeps_goal(25,24,(who==0)==(side>0));
        const float supposed=who?LONG-role.x:role.x, old=who?72:33;
        const auto estimate=[&](float variance,float at,float clear) {
            m.sees.who[who]={old,35,0,0,at,variance,0,0};
            m.sees.clear[who]=clear;
            Now n{}; place_everyone(m,self,team,60,n);
            assert(m.sees.who[who].x==old && m.sees.who[who].doubt==variance);
            assert(n.doubt[who]>=0 && n.doubt_v[who]>=0 && n.doubt[who]*n.doubt_v[who]+1e-5f>=n.both[who]*n.both[who]);
            return n;
        };
        const Now stale=estimate(.01f,0,0), recent=estimate(.01f,60,60), peripheral=estimate(.01f,60,0);
        assert(std::fabs(stale.x[who]-supposed)<1 && stale.doubt[who]>0);
        assert(std::fabs(recent.x[who]-old)<.1f && std::fabs(peripheral.x[who]-old)<.1f);
        assert(recent.x[who]==peripheral.x[who] && recent.doubt[who]==peripheral.doubt[who]);
        const Now reachable=estimate(100,60,60); assert(std::fabs(reachable.x[who]-old)<=10.0001f);
        m.sees.in_hands=who; const Now held=estimate(100,60,0); assert(held.x[who]==old && held.doubt[who]==100); m.sees.in_hands=NOBODY;
        m.sees.restart=1; m.sees.taker=who; const Now restart=estimate(100,60,0); assert(restart.x[who]==old); m.sees.restart=0;
        std::printf("Keeper memory %d %d: recent %.2f, stale %.2f, role %.2f, peripheral %.2f\n",side,who,recent.x[who],stale.x[who],supposed,peripheral.x[who]);
    }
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
// Step 7 goalkeeper D: risk changes only on losing possession, not successful support.
static Scene loss_scene(float kx, float ky, float x, float y) {
    Scene s{}; float pos[ALL][2]={{5,33},{17,15},{25,25},{14,30.5},{20,53},{29,21},{30,34},{32,47},{48,14},{47,34},{48,53},
       {100,34},{65,12},{65,27},{65,42},{65,56},{36,18},{31,36},{37,52},{29,24},{15,29.5},{19,45}};
    for(int i=0;i<ALL;i++) s.x[i]=pos[i][0],s.y[i]=pos[i][1];
    s.x[0]=kx;s.y[0]=ky;s.x[3]=x;s.y[3]=y;s.holder=2;s.ball_x=s.x[2];s.ball_y=s.y[2];return s;
}
static float loss_harm(const Scene& s,bool keeper, float *chance=nullptr,float* gain=nullptr) {
    Moment m;m.imagine(s,Taste{1,0,keeper});float c[Moment::WAYS],g[Moment::WAYS],h[Moment::WAYS];
    m.weigh(c,g,h);assert(m.on[12]);if(chance)*chance=c[12];if(gain)*gain=g[12];return h[12];
}
static void keeper_loss_judgement(){
    for (bool mirror:{false,true}) {
        const float y=mirror?37.5f:30.5f, x=14;auto b=loss_scene(5,33,x,y);if(mirror){for(int i=0;i<ALL;i++) if(i!=3)b.y[i]=68-b.y[i];b.ball_y=b.y[b.holder];}
        const Point ref=keeps_goal(x,y,false);b.x[0]=ref.x;b.y[0]=ref.y;
        const float old=loss_harm(b,false),same=loss_harm(b,true);assert(std::abs(old-same)<1e-6);
        auto good=b,bad=b; good.x[0]=13;good.y[0]=mirror?38:30;bad.x[0]=20;bad.y[0]=mirror?38:30;
        // Fixed endpoint; reference neutral, within-goal coverage and exposed beyond shooter distinguished.
        float c1,g1,c2,g2; const float hg=loss_harm(good,true,&c1,&g1), hb=loss_harm(bad,true);
        const float baseg=loss_harm(good,false,&c2,&g2);
        assert(std::abs(c1-c2)<1e-7 && std::abs(g1-g2)<1e-7);
        assert(hg<hb && hb>loss_harm(bad,false));
        // Compare two actual movements using previous reference only, not a movement reward.
        auto behind=b; behind.x[0]=5;behind.y[0]=mirror?35:33;
        printf("mirror %d baseline %.8f reference %.8f behind %.8f advanced %.8f exposed %.8f ordinary %.8f chance %.8f gain %.8f\n",mirror,old,same,loss_harm(behind,true),hg,hb,baseg,c1,g1);
        assert(hg<loss_harm(behind,true));
        auto far=b;far.x[3]=45;far.y[3]=34;assert(std::abs(loss_harm(far,false)-loss_harm(far,true))<1e-7);
        // A safe outlet keeps full success value; weighting only matters on loss.
        auto safe=b;safe.x[0]=9;safe.y[0]=mirror?35:33;
        for(int i=SIDE+1;i<ALL;i++) safe.x[i]=65+(i%3)*3;
        Moment plain, adjusted;plain.imagine(safe,Taste{1,0});adjusted.imagine(safe,Taste{1,0,true});
        float pc[Moment::WAYS],pg[Moment::WAYS],ph[Moment::WAYS],ac[Moment::WAYS],ag[Moment::WAYS],ah[Moment::WAYS];
        plain.weigh(pc,pg,ph);adjusted.weigh(ac,ag,ah);
        assert(plain.on[0] && adjusted.on[0]);
        assert(pc[0]==ac[0] && pg[0]==ag[0] && ac[0]*ag[0]-(1-ac[0])*ah[0]>0);
        printf("safe outlet chance %.8f gain %.8f net before %.8f after %.8f\n", ac[0],ag[0],pc[0]*pg[0]-(1-pc[0])*ph[0],ac[0]*ag[0]-(1-ac[0])*ah[0]);
        // Existing cached costs must reflect own keeper movement and restore on undo.
        Moment m;m.imagine(b,Taste{1,0,true});float c[Moment::WAYS],g[Moment::WAYS],h[Moment::WAYS];m.weigh(c,g,h);float was=h[12];
        Undo undo;m.move(0,bad.x[0],bad.y[0],0,0,&undo);m.weigh(c,g,h);assert(h[12]>was);
        m.put_back(undo);m.weigh(c,g,h);assert(std::abs(h[12]-was)<1e-6);
    }
}

// Keeper C: the existing scene blend replaces only the late defensive value.
static void keeper_next_shooter_judgement() {
    assert(!pass_can_reach_shot(80,34,AHEAD[1]));
    assert(pass_can_reach_shot(40,34,AHEAD[1]));
    Scene a=other_side(loss_scene(5,32,14,30.5f)), b=a;
    a.holder=9; a.ball_x=a.x[9]; a.ball_y=a.y[9];
    b.holder=10; b.ball_x=b.x[10]; b.ball_y=b.y[10];
    for (int observer : {0,2}) {
        Imagined im{}; im.worth_it[1]=true; im.taste[1]={1,0};
        im.at[1][0].imagine(a,im.taste[1]); im.at[1][1].imagine(a,im.taste[1]);
        Moment next; next.imagine(b,im.taste[1]);
        Self keeper{}; keeper.me=observer;keeper.x=observer ? 25 : 5;keeper.y=observer ? 25 : 32;keeper.legs=ORDINARY;
        Way way(keeper,keeper.x,keeper.y+5,.6f); float held[2], other_held[2];
        const float present=imagine(im,keeper,way,0,nullptr,held);
        const float zero=imagine(im,keeper,way,0,nullptr,other_held,&next,0);
        assert(present==zero && held[0]==other_held[0] && held[1]==other_held[1]);
        const float partial=imagine(im,keeper,way,0,nullptr,other_held,&next,.2f);
        const float full=imagine(im,keeper,way,0,nullptr,other_held,&next,1);
        assert(std::abs(partial-(present+.2f*(full-present)))<1e-6f && std::abs(full-present)>1e-5f);
        assert(held[0]==other_held[0] && held[1]==other_held[1]);
        for(int h=0;h<2;h++) im.at[1][h].move(SIDE+observer,LONG-way.x[h],WIDE-way.y[h],-way.ux*way.v[h],-way.uy*way.v[h]);
        next.move(SIDE+observer,LONG-way.x[1],WIDE-way.y[1],-way.ux*way.v[1],-way.uy*way.v[1]);
        assert(std::abs(full+.5f*(im.at[1][0].worth()+next.worth()))<1e-6f);
    }
}
// Step 7 CB B: the defending keeper belongs to the same perceived world.
static void keeper_recovery_forecast() {
    for (bool mirror : {false,true}) {
        Mind m; begin(m,1); m.holder=20; m.sees.ball_x=16; m.sees.ball_y=34;
        Now n{}; for (int i=0;i<ALL;i++) { m.sees.playing[i]=true; n.x[i]=i<SIDE ? 20 : 45; n.y[i]=5+2*i; }
        n.x[20]=16; n.y[20]=34;
        const Point target=keeps_goal(16,34,false); const float sign=mirror?-1.f:1.f;
        n.x[0]=target.x; n.y[0]=target.y+10*sign;
        n.doubt[0]=2; n.both[0]=-.3f; n.doubt_v[0]=1.5f;
        auto forecast=[&](int observer,float t,int who=20) { return other_side(moment(m,n,observer,t,who,{16,34})); };
        float previous=10;
        for (float t:{.15f,AHEAD[0],AHEAD[1]}) {
            n.vy[0]=0; auto standing=forecast(2,t);
            float remaining=(standing.y[0]-target.y)*sign;
            assert(remaining>0 && remaining<previous);
            assert(10-remaining<=.5f*ORDINARY.accel*t*t+1e-5f);
            previous=remaining;
            n.vy[0]=-4*sign; auto returning=forecast(2,t);
            assert((returning.y[0]-target.y)*sign>=-1e-5f && (returning.y[0]-target.y)*sign<remaining);
            assert(std::abs(returning.vy[0]-n.vy[0]*std::exp(-t/KEEPS))<1e-5f);
            const float c=carries(t);
            assert(std::abs(returning.unsure[0]-(n.doubt[0]+2*c*n.both[0]+c*c*n.doubt_v[0]+strays_by(t)))<1e-5f);
            for (int observer:{1,3,6,9}) { auto other=forecast(observer,t); assert(other.x[0]==returning.x[0] && other.y[0]==returning.y[0] && other.unsure[0]==returning.unsure[0]); }
            n.vy[0]=4*sign; auto away=forecast(2,t);
            assert((away.y[0]-target.y)*sign>remaining);
            printf("keeper recovery mirror %d time %.2f remaining standing %.5f returning %.5f away %.5f\n",mirror,t,remaining,(returning.y[0]-target.y)*sign,(away.y[0]-target.y)*sign);
        }
        n.vy[0]=0; n.y[0]=target.y;
        auto set=forecast(2,.9f); assert(std::abs(set.x[0]-target.x)<1e-5f && set.y[0]==target.y);
        n.x[0]=8.8f; auto advanced=forecast(2,.9f); assert(advanced.x[0]>target.x && advanced.x[0]<n.x[0]);
        // Self keeper and restart retain their previous rules; live forecasts share recovery.
        auto own=forecast(0,.9f); assert(std::abs(own.x[0]-n.x[0])<1e-5f);
        auto next=forecast(2,.9f,21); assert(next.x[0]==advanced.x[0]);
        auto credible=other_side(moment(m,n,2,.9f,21,{16,34},.7f));
        assert(credible.x[0]>target.x && credible.x[0]<n.x[0]);
        m.holder=NOBODY; auto loose=forecast(2,.9f); assert(loose.x[0]==advanced.x[0]);
        m.holder=20;m.sees.restart=2;auto restart=forecast(2,.9f);assert(std::abs(restart.x[0]-target.x)<1e-5f);
        m.sees.restart=0;m.holder=2;n.x[SIDE]=90; n.y[SIDE]=44;
        auto attack=moment(m,n,3,.9f,2,{90,34});const auto opp=keeps_goal(15,34,false);
        assert(attack.x[SIDE]>n.x[SIDE] && attack.x[SIDE]<LONG-opp.x && attack.y[SIDE]<n.y[SIDE] && attack.y[SIDE]>opp.y);
    }
}

// The intended run is continuous through late contact. A single conditional
// defender position must account for both his pressure and the slot he vacates.
static void movement_consequences() {
    Self observer{};
    observer.me=2; observer.x=32; observer.y=41; observer.legs=ORDINARY;
    Way run(observer,55,41,.6f);
    float x,y,v,late_x,late_y,late_v;
    run.at(observer,0,2.5f,x,y,v);
    run.at(observer,1,2.5f,late_x,late_y,late_v);
    assert(x==late_x && y==late_y && v==late_v && x>run.x[1] && x<=55);
    Way stay(observer,32,41,.35f);
    stay.at(observer,0,2.5f,x,y,v);
    assert(x==32 && y==41 && v==0);
    Mind m; begin(m,1); m.sees.playing[3]=true;
    Now n{}; TeamPlan team{}; Scene scene{};
    scene.holder=7; scene.ball_x=70; scene.ball_y=23;
    team.without.dy[3]=-11;
    auto jobs=[&](float mate_y) {
        scene.x[SIDE+3]=LONG-32; scene.y[SIDE+3]=WIDE-mate_y;
        return Places(m,observer,team,n,false,{32,41},&scene);
    };
    auto central=jobs(30), shifted=jobs(41);
    assert(central.near[3]==0 && shifted.near[2]==0);
    // The other role is eleven metres away. Clipping this to one
    // nominal gap would hide the cost of leaving it even further away.
    assert(shifted.near[3]==121);
    assert(shifted.left_open(32,30)<shifted.left_open(32,41));
    // One compatible screen can protect both. No exclusive task assignment.
    auto between=jobs(35);
    assert(between.near[3]==25 && between.near[2]==36);
    // A future claim is different from the observed geometry above.
    // Both the keeper recovery integrator and the route arrival estimate
    // put the distant role out of reach in this early picture.
    scene.since=AHEAD[1]; scene.late=AHEAD[1]-AHEAD[0];
    float speed=0, progress=0;
    for(int i=0;i<3;++i) run_on(scene.since/3,observer.legs,observer.legs.top,speed,progress);
    const float arrival=soon(32,41,0,0,32,30,observer.legs.top,observer.legs.accel);
    assert(progress<11 && arrival>scene.since);
    auto early=jobs(41);
    assert(early.near[3]==121 && early.unavoidable[3]==121);
    Point start{32,41}, partial{32,39};
    // Compare the same sample-aware calculation exactly. The cached origin
    // was computed by the no-sample path, which can differ by compiler rounding.
    const float origin=early.left_open(32,41,&start);
    assert(early.left_open(32,41-progress,&start)==origin);
    assert(std::abs(origin-early.kept)<1e-6f);
    printf("partial %.10f vs %.10f, progress %.6f\n",early.left_open(32,41-progress,&partial),shifted.left_open(32,39),progress);
    assert(std::abs(early.left_open(32,41-progress,&partial)-shifted.left_open(32,39))<1e-6f);
    assert(early.left_open(32,41-progress)==shifted.left_open(32,41-progress));
    assert(early.costs(false,32,48)==shifted.costs(false,32,48));
    // Existing cover and actual marking remain shared, including when
    // a defender covers two jobs. Nothing is added to a teammate's gap.
    auto shared=jobs(35);
    assert(shared.near[3]==25 && shared.near[2]==36);
    assert(jobs(30).unavoidable[3]==0);
    scene.since=arrival; scene.late=arrival-AHEAD[0];
    auto reachable=jobs(41);
    assert(reachable.unavoidable[3]==0);
    assert(reachable.left_open(32,30)==shifted.left_open(32,30));
    assert(reachable.left_open(32,30)<reachable.kept);
    m.sees.playing[3]=false;
    auto alone=jobs(30);
    assert(alone.near[3]==1e6f);
    // No phantom teammate at ten metres when everyone is beaten.
    assert(alone.left_open(32,55)<alone.left_open(32,60));
}

// The actual off-ball chooser must use one conditional tackle outcome, not
// the successful approach for positional debt and the failed approach for danger.
static void tackle_outcomes() {
    const float old_duel=W.duel;
    int common_horizons=0, failed_horizons=0;
    for(bool cover:{false,true}) for(float duel:{0.f,old_duel}) for(float start:{16.5f,15.0f}) {
        Mind m; begin(m,31); m.holder=SIDE+9; m.side_on_ball=-1;
        m.sees.ball_x=17.7f; m.sees.ball_y=34;
        Self s{}; s.me=2; s.x=start; s.y=34; s.legs=ORDINARY; s.knows=1;
        s.rated={.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f};
        TeamPlan team{}; team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};
        Now n{};
        for(int i=0;i<ALL;i++) {
            m.sees.playing[i]=true; n.doubt[i]=.3f;
            n.x[i]=i<SIDE?25+3*(i%SIDE):42+2*(i%SIDE); n.y[i]=10+5*(i%SIDE);
        }
        n.x[0]=4; n.y[0]=34; n.x[SIDE]=100; n.y[SIDE]=34;
        n.x[s.me]=s.x; n.y[s.me]=s.y;
        n.x[m.holder]=18.6f; n.y[m.holder]=34; n.vx[m.holder]=-3;
        n.x[3]=cover?18:40; n.y[3]=cover?32:50;
        for(int i=1;i<SIDE;i++) {team.without.dx[i]=float((i-1)/4)*12; team.without.dy[i]=float((i-1)%4)*11;}
        m.place_x=14; m.place_y=34;
        float failed=0, beaten=0, reward=0, won_open=0;
        Taste attack{}, defence{};
        attack.waits=defence.waits=.1f*team.plan.tempo;
        attack.loss=1.7f-1.4f*team.plan.risk;
        defence.loss=.4f+1.2f*team.plan.press;
        const float bx=m.sees.ball_x, by=m.sees.ball_y;
        const float arrival=soon(s.x,s.y,s.vx,s.vy,bx,by,s.legs.top,s.legs.accel);
        const float contact=arrival+SWING;
        assert(arrival<1.2f);
        const Way approach(s,bx,by,1);
        const Self at_contact=reachable_pose(s,s,Way(s,bx,by,1,contact,contact).state(s,0,contact),contact);
        for(int h=0;h<2;h++) {
            // The carrier is inside 20m, so the existing extra acceleration is zero.
            Point at{n.x[m.holder]+n.vx[m.holder]*carries(AHEAD[h]),n.y[m.holder]};
            Moment a,b;
            a.imagine(moment(m,n,s.me,AHEAD[h],m.holder,at),defence);
            Places jobs(m,s,team,n,false,{m.place_x,m.place_y},&a.s);
            Self pose=reachable_pose(s,s,approach.state(s,h,AHEAD[h]),AHEAD[h]);
            const bool before=AHEAD[h]<=contact;
            if(!before) {
                const float remaining=AHEAD[h]-contact;
                const Point target{LONG-a.s.ball_x+LEFT_BEHIND,WIDE-a.s.ball_y};
                const Self tries=Way(at_contact,target.x,target.y,1,remaining,remaining).state(at_contact,0,remaining);
                pose=reachable_pose(s,at_contact,reachable_pose(at_contact,at_contact,tries,remaining),AHEAD[h]);
                assert(soon(at_contact.x,at_contact.y,at_contact.vx,at_contact.vy,pose.x,pose.y,s.legs.top,s.legs.accel)<=remaining+1e-5f);
                // The old failure position can be beyond the distance of even
                // a full-speed direct run after reaching the challenge.
                assert(far(at_contact.x,at_contact.y,pose.x,pose.y)<=s.legs.top*remaining+1e-5f);
                ++failed_horizons;
            } else ++common_horizons;
            assert(soon(s.x,s.y,s.vx,s.vy,pose.x,pose.y,s.legs.top,s.legs.accel)<=AHEAD[h]+1e-5f);
            a.move(SIDE+s.me,LONG-pose.x,WIDE-pose.y,-pose.vx,-pose.vy);
            const float harm=a.worth();
            const float debt=.5f*jobs.costs(false,pose.x,pose.y)*(before?1-a.holds[s.me][Moment::HERE]:1);
            failed+=debt;
            beaten+=.5f*harm;
            if(before) {reward-=.5f*harm;won_open+=debt;}
            else {
                b.imagine(moment(m,n,s.me,AHEAD[h],s.me,{bx,by},contact),attack);
                reward+=.5f*b.worth()*defence.loss;
            }
        }
        const float scale=W.leaving*ORDINARY_ATTACK*team.plan.strict*(.5f+s.rated.teamwork);
        const float cost=scale*failed, success_cost=scale*won_open;
        W.duel=duel;
        Notes notes{}; Shout shout{}; without_it(m,s,team,n,1,shout,&notes,false);
        int tackle=-1; float stays=-1;
        for(int i=0;i<notes.n;i++) {
            if(notes.options[i].kind==Kind::win) tackle=i;
            else stays=std::max(stays,notes.options[i].worth);
        }
        assert(tackle>=0);
        const auto q=notes.options[tackle];
        const float p=q.pace;
        std::cout<<"Tackle cover="<<cover<<" p="<<p<<" contact="<<contact
                 <<" failed price="<<cost<<" success price="<<success_cost<<" actual price="<<q.price
                 <<" needs="<<m.needs<<std::endl;
        assert(std::fabs(q.gain-(p*reward-(1-p)*beaten))<2e-6f);
        assert(std::fabs(q.price-(p*success_cost+(1-p)*cost))<2e-6f);
        assert(std::fabs(q.worth-(p*(reward-success_cost)-(1-p)*(beaten+cost)-q.effort))<2e-6f);
        const float break_even=clamp((stays+beaten+cost+q.effort)/std::max(reward-success_cost+beaten+cost,1e-4f),.1f,.9f);
        assert(std::fabs(m.needs-break_even)<2e-5f);
    }
    // Moving defender cannot stop instantly at the ball and reverse towards
    // the nominal loser position. Replay the near-goal geometry of 8600171.
    Self running{}; running.x=11.642056f; running.y=31.240349f;
    running.vx=-4.331645f; running.vy=3.087541f; running.legs=ORDINARY;
    const float contact=.2f, horizon=.9f, remaining=horizon-contact;
    const Self met=reachable_pose(running,running,Way(running,10.843489f,31.633266f,1,contact,contact).state(running,0,contact),contact);
    assert(std::hypot(met.vx-running.vx,met.vy-running.vy)<=std::max(running.legs.accel,running.legs.brake)*contact+1e-5f);
    const Self old=Way(met,12.868279f,32.399132f,1,remaining,remaining).state(met,0,remaining);
    const Self result=reachable_pose(running,met,reachable_pose(met,met,old,remaining),horizon);
    assert(soon(running.x,running.y,running.vx,running.vy,result.x,result.y,running.legs.top,running.legs.accel)<=horizon);
    assert(soon(met.x,met.y,met.vx,met.vy,result.x,result.y,running.legs.top,running.legs.accel)<=remaining);
    Self sprinting=running; sprinting.x=40; sprinting.y=30; sprinting.vx=8; sprinting.vy=0;
    Self behind=sprinting; behind.x=35;
    const Self bounded=reachable_pose(sprinting,sprinting,behind,.2f);
    assert(soon(sprinting.x,sprinting.y,sprinting.vx,sprinting.vy,bounded.x,bounded.y,sprinting.legs.top,sprinting.legs.accel)<=.2f);
    assert(common_horizons>0 && failed_horizons>0);
    W.duel=old_duel;
}

// Same perceived positions, only the existing position variance changes.
// Compare both kinds of football opportunity, not only exposed goals.
static void goalkeeper_shot_uncertainty() {
    Scene s{}; for(int i=0;i<ALL;i++) s.x[i]=-999;
    s.x[SIDE]=100; s.y[SIDE]=34;
    const float central=shot(s,80,34,.75f,0);
    s.unsure[SIDE]=16; const float uncertain_central=shot(s,80,34,.75f,0);
    s.y[SIDE]=39; s.unsure[SIDE]=0; const float exposed=shot(s,80,34,.75f,0);
    s.unsure[SIDE]=16; const float uncertain_exposed=shot(s,80,34,.75f,0);
    // Existing native zero-variance values, and independent two-axis quadrature
    // reference values; tolerance is numerical, not a football threshold.
    assert(std::fabs(central-.039386757f)<1e-7f && std::fabs(exposed-.094270192f)<1e-7f);
    assert(uncertain_central>central && uncertain_exposed<exposed);
    assert(std::fabs(uncertain_central-.062021f)<.0005f && std::fabs(uncertain_exposed-.081630f)<.0005f);
    s.y[SIDE]=29; assert(std::fabs(shot(s,80,34,.75f,0)-uncertain_exposed)<1e-7f);
    s.y[SIDE]=39;s.unsure[SIDE]=.000001f;assert(std::fabs(shot(s,80,34,.75f,0)-exposed)<1e-5f);
    s.x[SIDE]=-999; s.unsure[SIDE]=36; const float empty=shot(s,80,34,.75f,0);
    s.unsure[SIDE]=0; assert(empty==shot(s,80,34,.75f,0));
    std::printf("Keeper uncertainty: central %.9f -> %.9f, exposed %.9f -> %.9f; absence and mirror preserved\n",central,uncertain_central,exposed,uncertain_exposed);
}

static void paired_passes() {
    Scene s = loss_scene(5,33,14,30.5f);
    s.vx[9] = 3;
    Moment m;
    m.imagine(s, Taste{1,0});
    auto check = [&] {
        float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS];
        m.weigh(chance, good, harm);
        assert(m.weighed_worth(chance, good, harm) == m.worth());
        auto arrival = [&](int i, int w) {
            return soon(m.s.x[i], m.s.y[i], m.s.vx[i], m.s.vy[i], m.tx[w], m.ty[w], ORDINARY.top, ORDINARY.accel);
        };
        for (int i = 0; i < SIDE; ++i)
            assert(std::abs(m.room[i][Moment::HERE]-arrival(SIDE+i, Moment::HERE)) < 1e-5f);
        constexpr int target = 9*Moment::EACH;
        for (int w : {target,target+1}) {
            assert(m.tx[w] == m.tx[w+2] && m.ty[w] == m.ty[w+2]);
            assert(m.comes[w] == m.comes[w+2] && m.takes[w] != m.takes[w+2]);
            for (int i = 0; i < SIDE; ++i) {
                assert(std::abs(m.room[i][w]-arrival(SIDE+i, w)) < 1e-5f);
                assert(m.room[i][w] == m.room[i][w+2]);
                assert(m.back[i][w] == m.back[i][w+2]);
                assert(m.held_back[i][w] == m.held_back[i][w+2]);
            }
        }
    };
    check();
    const float original = m.worth();
    for (int player : {9, SIDE+2}) {
        Undo undo;
        m.move(player,53,31,-2,1,&undo);
        check();
        m.put_back(undo);
        check();
        assert(original == m.worth());
    }
}

static void keeper_shot_cache_exact() {
    Scene s=loss_scene(5,33,14,30.5f);
    for (int i=0;i<SIDE;i++) s.x[i]+=48;
    for (int i=SIDE+1;i<ALL;i++) s.x[i]=72+(i%4)*5;
    s.holder=2; s.ball_x=s.x[2]=80; s.ball_y=s.y[2]=34;
    s.x[SIDE]=100; s.y[SIDE]=38; s.unsure[SIDE]=4;
    Moment m;m.imagine(s,Taste{1,0});
    auto identical=[&] { float memo=m.worth();assert(m.keeper_shot.valid);m.keeper_shot.valid=false;assert(memo==m.worth()); };
    identical();
    Undo u; m.move(SIDE+3,88,40,0,0,&u);identical();m.put_back(u);identical();
    Undo keeper; m.move(SIDE,97,33,0,0,&keeper);identical();m.put_back(keeper);identical();
    s.unsure[SIDE]=.25f;m.imagine(s,Taste{1,0});identical();
    s.x[s.holder]=s.ball_x=82;s.y[s.holder]=s.ball_y=31;
    m.imagine(s,Taste{1,0});identical();
    std::puts("Keeper lane memo: exact with fresh evaluation after outfield/keeper moves, undo, variance and ball-location changes");
}

// Compare the same sprint as ordinary movement and loose-ball pursuit.
// The teammate wins our race. Vary only the team lead through both
// scene-pruning bands and the middle where both outcomes are evaluated.
static void shared_recovery_value() {
    for (float start : {-.23f, 0.f, .23f}) {
        Mind m; begin(m,31); m.started=true; m.side_on_ball=-1;
        m.sees.ball_x=32; m.sees.ball_y=34;
        m.doing={Kind::go,NOBODY,32,34,1};
        Self s{}; s.me=2; s.x=14; s.y=33; s.legs=ORDINARY; s.knows=1;
        s.rated={.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f};
        TeamPlan team{}; team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};
        Now n{};
        for (int i=0;i<ALL;i++) {
            m.sees.playing[i]=true; n.doubt[i]=.3f;
            n.x[i]=i<SIDE?20+3*i:42+2*(i%SIDE); n.y[i]=10+5*(i%SIDE);
        }
        n.x[s.me]=s.x; n.y[s.me]=s.y;
        n.mate=5; n.theirs=SIDE+5;
        n.x[n.mate]=29; n.x[n.theirs]=35;
        n.mine=n.his=n.him={32,34};
        n.first_me=n.t_me=n.me_at_him=3;
        n.first_mates=n.first_them=n.t_mates=n.t_them=n.mates_at_him=n.them_at_his=1;
        n.start=start; n.out=.1f;
        Notes notes{}; Shout shout{};
        without_it(m,s,team,n,1,shout,&notes,false);
        const Option *run=nullptr, *chase=nullptr;
        for (int i=0;i<notes.n;i++) {
            const Option& q=notes.options[i];
            if (q.kind==Kind::go && q.x==32 && q.y==34 && q.pace==1) run=&q;
            if (q.kind==Kind::win) chase=&q;
        }
        assert(run && chase);
        assert(std::fabs(run->gain-chase->gain)<1e-6f);
        assert(std::fabs(run->effort-chase->effort)<1e-6f);
    }
}

// Bounty 4: pressing and continuing possession keep the original .9/1.6s
// pictures. A later attacking reception uses its arrival clock, but only
// influences movement in proportion to its existing confidence.
static void attacking_arrival_forecast() {
    for (bool mirror : {false,true}) {
        Mind m; begin(m,17); m.holder=6; m.side_on_ball=1;
        Now n{}; float xy[ALL][2]={{5,34},{55,57},{55,43},{55,23},{55,11},{49,56},{25,34},{49,12},{42,53},{48,34},{62,17},
          {100,34},{85,9},{85,23},{85,43},{85,60},{68,10},{75,28},{75,42},{68,58},{90,32},{90,48}};
        for(int i=0;i<ALL;i++){m.sees.playing[i]=true;n.x[i]=xy[i][0];n.y[i]=mirror?WIDE-xy[i][1]:xy[i][1];}
        m.sees.ball_x=n.x[6];m.sees.ball_y=n.y[6];
        Self s{};s.me=8;s.x=n.x[8];s.y=n.y[8];s.legs=ORDINARY;s.rated.off_the_ball=.75f;s.rated.teamwork=.75f;s.rated.work_rate=.75f;
        TeamPlan team{};team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};m.place_x=42;m.place_y=s.y;
        for(int i=1;i<SIDE;i++){team.with.dx[i]=n.x[i]-s.x;team.with.dy[i]=n.y[i]-s.y;team.without.dx[i]=team.with.dx[i];team.without.dy[i]=team.with.dy[i];}
        const Taste taste{1,.05f,false};Moment launch;pass_scene(launch,m,n,s.me,m.holder,taste);
        float chance[Moment::WAYS],good[Moment::WAYS],harm[Moment::WAYS];launch.weigh(chance,good,harm);
        int best=NOBODY;float value=0,early=0;
        for(int i=0;i<Moment::CARRY;i++)if(launch.on[i] && i/Moment::EACH!=s.me && launch.loft[i]==0){float q=chance[i]*is_there(n.doubt[i/Moment::EACH])*good[i]-(1-chance[i]*is_there(n.doubt[i/Moment::EACH]))*harm[i];if(q>value)value=q,best=i;if(launch.event_time(launch.there[i])<=AHEAD[1])early=std::max(early,q);}
        assert(best!=NOBODY);float arrival=launch.event_time(launch.there[best]);
        std::printf("Arrival support mirror %d target %d time %.6f gain %.7f timely %.7f\n",mirror,best/Moment::EACH,arrival,value,early);
        assert(arrival>AHEAD[1] && value>early);
        Notes notes{};Shout shout{};without_it(m,s,team,n,0,shout,&notes,true);
        assert(notes.future_holder==best/Moment::EACH && notes.future_weight>0 && notes.future_weight<=trust(arrival));
        assert(notes.when[0]==AHEAD[0] && notes.when[1]==arrival && notes.next_holder[1]==best/Moment::EACH);
        auto hold=moment(m,n,s.me,AHEAD[1],6,{n.x[6],n.y[6]});auto receive=moment(m,n,s.me,AHEAD[1],best/Moment::EACH,{launch.tx[best],launch.ty[best]},arrival);
        assert(hold.since==AHEAD[1] && receive.since==arrival && receive.late>0);
        Imagined im{}; im.worth_it[0]=true; im.taste[0]=taste;
        im.at[0][0].imagine(moment(m,n,s.me,AHEAD[0],6,{n.x[6],n.y[6]}),taste);im.at[0][1].imagine(hold,taste);
        Moment w,b;b.imagine(receive,taste);w.imagine(hold,taste);
        Way way(s,s.x+15,s.y,.6f);float base=imagine(im,s,way,1);float no=imagine(im,s,way,1,nullptr,nullptr,&w,1),yes=imagine(im,s,way,1,nullptr,nullptr,&b,1);
        float blend=imagine(im,s,way,1,nullptr,nullptr,&b,.2f);assert(std::abs(blend-(base+.2f*(yes-no)))<1e-6f);
        assert(imagine(im,s,way,1,nullptr,nullptr,&w,1)==base);
        assert(imagine(im,s,way,1,nullptr,nullptr,&b,0)==base);
        // At a known role point the closest teammate is read from each
        // unmirrored attacking scene, never from the fixed one-second picture.
        const Point home{s.x,s.y};Places jobs(m,s,team,n,true,home,&receive);float d=1e6f;
        for(int i=1;i<SIDE;i++)if(i!=s.me && m.sees.playing[i]){float dx=receive.x[i]-jobs.x[9],dy=receive.y[i]-jobs.y[9];d=std::min(d,dx*dx+dy*dy);}
        assert(jobs.near[9]==d && jobs.unavoidable[9]==0);
        // An opponent with longer options still uses the original pressing horizon.
        Mind dm; begin(dm,17);dm.holder=SIDE+6;dm.side_on_ball=-1;dm.sees.ball_x=n.x[dm.holder];dm.sees.ball_y=n.y[dm.holder];dm.place_x=s.x;dm.place_y=s.y;
        for(bool& playing:dm.sees.playing)playing=true;
        Notes def{};Shout ds{};without_it(dm,s,team,n,0,ds,&def,true);
        assert(def.when[0]==AHEAD[0] && def.when[1]==AHEAD[1]);
    }
}
// Bounty 6: preparation belongs to the initial preview, not the route twice.
// Compare identical scene geometry so the independent arrival estimate cannot
// be mistaken for ball travel. Check ordinary, led and lofted passes.
static void shared_pass_clock() {
    for (bool mirrored : {false, true}) for (float speed : {0.f, 3.f, 6.f}) {
        Mind m; begin(m, 1); m.holder=6; m.sees.ball_x=35; m.sees.ball_y=34;
        Now n{};
        for(int i=0;i<ALL;i++) {
            m.sees.playing[i]=true;
            n.x[i]=i<SIDE ? 18+3*i : 68+(i-SIDE)*2;
            n.y[i]=mirrored ? WIDE-(6+5*(i%SIDE)) : 6+5*(i%SIDE);
        }
        n.x[6]=35; n.y[6]=34; n.vx[6]=speed;
        n.x[9]=55; n.vx[9]=speed; n.vy[9]=mirrored ? -1 : 1;
        n.x[SIDE+3]=46; n.y[SIDE+3]=34;
        Moment launch, fresh; const Taste taste{1,0};
        pass_scene(launch,m,n,6,6,taste);
        fresh.imagine(launch.s,taste);
        const auto equal=[](float a,float b){return std::abs(a-b)<1e-5f;};
        assert(launch.s.since==Moment::PREPARE && launch.prepare==0);
        assert(fresh.prepare==Moment::PREPARE);
        for(int w=0;w<Moment::CARRY;w++) {
            assert(launch.tx[w]==fresh.tx[w] && launch.ty[w]==fresh.ty[w]);
            assert(equal(launch.event_time(launch.takes[w]),fresh.takes[w]));
            assert(launch.comes[w]==fresh.comes[w]);
            assert(equal(launch.event_time(launch.there[w]), std::max(fresh.takes[w],launch.event_time(launch.comes[w]))));
            if(w%Moment::EACH<2) {
                int g=w/Moment::EACH*2+w%Moment::EACH;
                for(int q=0;q<Moment::STEPS;q++) assert(equal(launch.event_time(launch.when[q][g]),fresh.when[q][g]));
            }
            Point at; float when; launch.meets(3,w,at,when);
            assert(when>=0 && equal(launch.event_time(when)-when,Moment::PREPARE));
        }
        assert(launch.takes[Moment::GROUND]==fresh.takes[Moment::GROUND]); // unrelated clearance convention
        // Exercise the actual passer's chosen continuation, not just the route table.
        // A restart makes a named delivery available without prescribing its target.
        m.sees.restart=1; m.sees.taker=6;
        Self self{}; self.me=6; self.x=35; self.y=34; self.vx=speed; self.legs=ORDINARY;
        self.rated={.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f};
        TeamPlan team{}; team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};
        pass_scene(launch,m,n,6,6,taste,self.rated.passing);
        Notes notes{}; with_it(m,self,team,n,0,&notes);
        const Option chosen=m.doing;
        assert((chosen.kind==Kind::pass || chosen.kind==Kind::cross) && chosen.who>=0);
        bool found=false;
        for(int w=chosen.who*Moment::EACH;w<(chosen.who+1)*Moment::EACH;w++)
            if(launch.tx[w]==chosen.x && launch.ty[w]==chosen.y &&
                (launch.loft[w]>0)==(chosen.kind==Kind::cross)) {
                assert(equal(notes.when[1],launch.event_time(launch.there[w])));
                found=true;
            }
        assert(found && notes.next_holder[1]==chosen.who);
        launch.move(6,36,34,speed,0);
        assert(launch.prepare==0); // rebuilt scene must retain its origin
    }
    std::cout<<"Named pass clock: one preparation; unchanged aims, separate receiver arrivals and relative interception times\n";
}
// A missed collection is new evidence, not a restriction on physical ability.
static void collection_expectations(){
 Mind m; begin(m,19); m.holder=NOBODY; m.sees.ball_x=50;m.sees.ball_y=34;m.sees.ball_z=.11f;
 Self s{};s.me=3;s.x=38;s.y=34;s.legs=ORDINARY;s.rated.anticipation=.75;
 Now n{};n.x[3]=38;n.y[3]=34;n.x[2]=44;n.y[2]=34;n.x[12]=65;n.y[12]=34;
 for(int i:{2,3,12})m.sees.playing[i]=true;
 auto sample=[&](float now,bool newball,bool see_ball,bool see_mate){if(see_ball)m.sees.ball_seen=now;if(see_mate)m.sees.clear[2]=now;race(m,s,n,now,newball);};
 sample(1,true,true,true);const float initial=n.first_mates,self=n.first_me,due=m.collecting[2].due;assert(initial<self);
 sample(due+.5f,false,false,false);assert(n.first_mates==initial);
 sample(due+2,false,true,false);assert(m.collecting[2].delay>0 && n.first_mates>initial && n.first_me==self);
 float before=m.collecting[2].delay;
 n.x[2]=48;n.vx[2]=5;sample(due+2.2f,false,true,true);assert(m.collecting[2].delay<before);
 m.sees.calls=2;sample(due+2.4f,false,true,false);assert(m.collecting[2].delay==0);
 sample(due+2.6f,true,true,true);assert(m.collecting[2].delay==0);

 // A moving-ball expectation is not an old intercept with a later timestamp.
 begin(m,19);m.holder=NOBODY;m.sees.ball_x=50;m.sees.ball_y=34;m.sees.ball_z=.11f;
 m.sees.ball_vx=4;n=Now{};n.x[3]=38;n.y[3]=34;n.x[2]=53;n.y[2]=39;n.x[12]=80;n.y[12]=34;
 for(int i:{2,3,12})m.sees.playing[i]=true;
 sample(10,true,true,true);
 const float moving_due=m.collecting[2].due;
 // The player didn't touch the ball when expected. A fresh observation
 // of its continued travel changes both the expected meeting time and spot.
 m.sees.ball_x=53;
 Mind physical=m;
 for(auto& p:physical.collecting)p={};
 Now raw=n;race(physical,s,raw,moving_due+2,false);
 sample(moving_due+2,false,true,false);
 assert(n.t_me==raw.t_me);
 assert(n.t_mates>raw.t_mates && n.his.x!=raw.his.x);
}

int main() {
    collection_expectations();
    shared_pass_clock();
    shared_recovery_value();
    attacking_arrival_forecast();
    paired_passes();
    keeper_shot_cache_exact();
    goalkeeper_shot_uncertainty();
    tackle_outcomes();
    movement_consequences();
    keeper_recovery_forecast();
    keeper_loss_judgement();
    keeper_next_shooter_judgement();
    clearance_contact();
    reference_extensions();
    world_random_sources();
    forecast_covariance();
    keeper_role_memory();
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
