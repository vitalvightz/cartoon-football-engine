// Exercise the real chooser and random addressing, without exporting a test-only API.
#include "mind/think.cpp"
#include <cassert>
#include <iostream>
using namespace mind;

struct Choices {
    Option o[64]; uint32_t slots[64]; int n = 0;
    int add(Option q, uint32_t slot) { return offer(o, slots, n, q, slot); }
    int index(uint32_t slot) const { for (int i=0; i<n; i++) if (slots[i]==slot) return i; return -1; }
    Notes pick(Mind& m, float skill, Draw purpose, int current=-1) {
        Notes notes{}; choose(m,o,slots,n,purpose,skill,.22f,current,1,&notes); return notes;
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
int main() {
    forecast_covariance();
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
        const Notes q=more.pick(extra,.5f,Draw::possession), p=a.pick(original,.5f,Draw::possession);
        // Median changes from .006 to .005. Only the scale may change, not the underlying draw.
        for(int i=0;i<a.n;i++) assert(std::fabs((p.felt[i]-a.o[i].worth)/.002f-(q.felt[i]-a.o[i].worth)/.0025f)<.00001f);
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
