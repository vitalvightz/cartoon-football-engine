// Standalone diagnostic, links the existing unmodified practice native implementation.
#include "world.hpp"
#include <cassert>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <memory>
using namespace pitch;
using namespace mind;
constexpr int passer=6, receiver=9, observer=14;
constexpr uint64_t step=0x9e3779b97f4a7c15ull;
static int consumed(uint64_t before, uint64_t after) {
    for(int n=0;n<=256;n++,before+=step) if(before==after)return n;
    return -1;
}
static void setup(World& w, uint64_t seed, double skill, bool receiving, bool stale) {
    Side sides[2]{}; Start start{};
    const double xy[ALL][2]={{5,34},{20,10},{20,26},{20,42},{20,58},{35,10},{52.5,34},{35,58},{70,15},{64,34},{70,55},
      {100,34},{88,10},{88,26},{88,42},{88,54},{75,8},{76,34},{75,60},{57,19},{58,34},{57,49}};
    for(int i=0;i<ALL;i++) {
        start.x[i]=xy[i][0]; start.y[i]=xy[i][1];
        sides[i/SIDE].who[i%SIDE]={.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75,.75};
        sides[i/SIDE].knows[i%SIDE]=.75;
    }
    sides[0].who[passer].passing=skill; sides[0].who[receiver].first_touch=skill;
    start.ball_x=start.x[receiving?receiver:passer];start.ball_y=34;
    start.holder=receiving?-1:passer; start.kick_off=false;
    w.events.clear();w.begin(sides,start,{false,false},seed);
    if(stale){ w.now=.3;w.now_tick=36;w.remember(); }
    w.now=.5; w.now_tick=60; if(stale)w.remember();
    w.minds[passer].doing={Kind::pass,receiver,64,34,1,0,0,0,0};
    w.minds[passer].chosen_at=0;
    // Keep the observer unrelated to physical execution and facing toward play.
    w.men[observer].gaze=w.men[observer].facing=M_PI;
    w.minds[observer].look_x=LONG-start.ball_x; w.minds[observer].look_y=WIDE-start.ball_y;
    if(receiving) {
        w.ball.vx=20;w.ball.vy=w.ball.vz=0;w.kicker=w.last_touch=passer;
        w.kicked_at=-.5;w.meant_for=receiver;
    }
}
static bool same_inputs(const State& a,const State& b,int actor) {
    if(a.now!=b.now || a.holder!=b.holder || a.kicker!=b.kicker ||
       a.kicked_at!=b.kicked_at || a.ready_at!=b.ready_at ||
       std::memcmp(&a.ball,&b.ball,sizeof(Ball)) ||
       std::memcmp(&a.minds[actor],&b.minds[actor],sizeof(Mind)) ||
       std::memcmp(a.sides,b.sides,sizeof(a.sides)))return false;
    for(int i=0;i<ALL;i++){
      const Man& p=a.men[i],&q=b.men[i];
      if(p.x!=q.x||p.y!=q.y||p.vx!=q.vx||p.vy!=q.vy||p.facing!=q.facing)return false;
    }
    return true;
}
struct Result { double vx,vy,vz; int holder,event; };
static Result execute(World& w,bool receiving) {
    if(receiving){ Ball before=w.ball;before.x-=.1;w.touches(before); }
    else if(!w.kick(passer)){std::cerr<<"kick not feasible\n";std::exit(1);}
    if(w.events.empty()){std::cerr<<"no event\n";std::exit(1);}
    return {w.ball.vx,w.ball.vy,w.ball.vz,w.holder,w.events.back().what};
}
static bool equal(Result a,Result b){return a.vx==b.vx&&a.vy==b.vy&&a.vz==b.vz&&a.holder==b.holder&&a.event==b.event;}
int main(int argc,char**) {
    const bool stale=argc>1;
    auto a=std::make_unique<World>(), b=std::make_unique<World>(), restored=std::make_unique<World>();
    std::cout<<std::setprecision(17)<<"seed,skill,receiving,look_draws,base_vx,base_vy,base_vz,base_holder,base_event,look_vx,look_vy,look_vz,look_holder,look_event,restored_equal\n";
    for(double skill:{.4,.95})for(bool receiving:{false,true})for(uint64_t seed=1;seed<=4096;seed++){
        setup(*a,seed,skill,receiving,stale);
        static_cast<State&>(*b)=*a;b->events.clear();
        const uint64_t old=b->luck.s; b->look(observer);
        if(!same_inputs(*a,*b,receiving?receiver:passer)){std::cerr<<"physical/actor inputs changed\n";return 2;}
        int draws=consumed(old,b->luck.s);if(draws<=0){std::cerr<<"no draws\n";return 3;}
        static_cast<State&>(*restored)=*b;restored->events.clear();restored->luck=a->luck;
        Result one=execute(*a,receiving),two=execute(*b,receiving),three=execute(*restored,receiving);
        if(!equal(one,three)){std::cerr<<"restoring RNG changed execution!\n";return 4;}
        std::cout<<seed<<','<<skill<<','<<receiving<<','<<draws<<','<<one.vx<<','<<one.vy<<','<<one.vz<<','<<one.holder<<','<<one.event<<','<<two.vx<<','<<two.vy<<','<<two.vz<<','<<two.holder<<','<<two.event<<','<<equal(one,three)<<'\n';
    }
    // Exact vision: no noisy measurement, yet the unused ball Gaussian pair advances the stream.
    setup(*a,74101,.75,false,stale); static_cast<State&>(*b)=*a;b->events.clear();
    const auto old=b->luck.s; b->on.sees_all=true;b->look(observer);b->on.sees_all=false;
    if(!same_inputs(*a,*b,passer))return 5;
    const int draws=consumed(old,b->luck.s);Result one=execute(*a,false),two=execute(*b,false);
    std::cerr<<std::setprecision(9)<<"exact sight consumed "<<draws<<" uniforms; actual kick velocity ("<<one.vx<<","<<one.vy<<") vs ("<<two.vx<<","<<two.vy<<")\n";
}
