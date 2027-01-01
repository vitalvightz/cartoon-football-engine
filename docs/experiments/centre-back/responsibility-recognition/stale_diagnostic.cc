// Direct actual without_it entry, with identical perceived screen means and
// separately altered age/uncertainty; no hidden world state or forced choices.
#include "mind/think.cpp"
#include <iostream>
#include <iomanip>
using namespace mind;
static void inspect(float age,float variance,float knows,int direction=0,bool swap=false) {
    Mind m;begin(m,9370100);m.holder=20;m.side_on_ball=-1;
    m.sees.ball_x=31;m.sees.ball_y=30;m.sees.ball_z=.11f;m.sees.ball_at=3;
    const float xy[ALL][2]={{4,34},{17,62},{28.2,30.5},{27.4,35.2},{39,7},{43,54},{39,34},{43,14},{60,54},{58,34},{60,14},
      {100,34},{83,55},{83,42},{83,25},{83,10},{62,54},{62,32},{62,17},{22.8,41.6},{31,30},{22,43}};
    for(int i=0;i<ALL;i++) {m.sees.playing[i]=true;m.sees.who[i]={xy[i][0],xy[i][1],0,0,3,.1f,0,0};}
    if (direction) {
        // Same perceived position and exactly equal projection/speed to runner 21.
        // One heading moves toward the passing lane, the mirror takes him away.
        Seen& w=m.sees.who[3];w.x+=.55f*13/std::hypot(9.f,13.f);w.y+=.55f*9/std::hypot(9.f,13.f);
        const float dx=xy[21][0]-w.x,dy=xy[21][1]-w.y,d=std::hypot(dx,dy);
        w.vx=direction*.85f*dy/d;w.vy=-direction*.85f*dx/d;
    }
    if(swap)std::swap(m.sees.who[1],m.sees.who[3]); // identity only; same physical observations, roles still manager-assigned

    Self s{};s.me=2;s.x=xy[2][0];s.y=xy[2][1];s.vx=1.2f;s.vy=-.2f;s.legs=ORDINARY;s.knows=knows;s.rated={.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f};
    TeamPlan team{};team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};
    const float dx[SIDE]={0,-11.268116f,-11.268116f,-11.268116f,-11.268116f,1.252013f,1.252013f,1.252013f,13.772141f,13.772141f,13.772141f};
    const float dy[SIDE]={0,16.5f,5.5f,-5.5f,-16.5f,11.5f,0,-11.5f,11.f,0,-11.f};
    for(int i=0;i<SIDE;i++)team.without.dx[i]=dx[i],team.without.dy[i]=dy[i],team.with.dx[i]=dx[i],team.with.dy[i]=dy[i];
    Now n{};place_everyone(m,s,team,3,n);auto place=belongs(m,s,team,n,false);m.place_x=place.x;m.place_y=place.y;
    m.started=true;m.doing={Kind::go,NOBODY,s.x,s.y,.35f,0,0,0,0};m.sees.who[swap?1:3].at=3-age;m.sees.who[swap?1:3].doubt=variance;
    place_everyone(m,s,team,3,n);race(m,s,n);
    place=belongs(m,s,team,n,false);m.place_x=place.x;m.place_y=place.y;
    Shout shout{};Notes q{};without_it(m,s,team,n,3,shout,&q,false);
    const int peer=swap?1:3;
    std::cout<<std::fixed<<std::setprecision(9)<<direction<<","<<swap<<","<<age<<","<<variance<<","<<knows<<","<<n.x[peer]<<","<<n.y[peer]<<","<<n.doubt[peer]<<","<<q.runner_peer[10]<<","<<q.runner_gap[10]<<","<<q.runner_doubt[10];
    for(int j:{8,10})std::cout<<","<<q.legal[j]<<","<<q.body_screen[j][peer]<<","<<q.possible_stop[j][peer]<<","<<q.forecast_stop[j][peer]<<","<<q.arrival[j][peer];
    std::cout<<","<<q.base_pressure[peer]<<","<<q.base_hold[peer]<<","<<q.chosen<<","<<q.options[q.chosen].x<<","<<q.options[q.chosen].y<<","<<q.options[q.chosen].gain<<","<<q.options[q.chosen].price<<"\n";
    for(int i=0;i<q.n;i++) {const auto& z=q.options[i];std::cerr<<direction<<","<<swap<<","<<age<<","<<variance<<","<<knows<<","<<i<<","<<int(z.kind)<<","<<z.x<<","<<z.y<<","<<z.pace<<","<<std::setprecision(9)<<z.worth<<","<<z.gain<<","<<z.price<<","<<z.effort<<","<<q.felt[i]<<"\n";}

}
int main() {
    std::cerr<<"direction,identity_swapped,age,initial_variance,knows,slot,kind,x,y,pace,worth,gain,price,effort,felt\n";
    std::cout<<"direction,identity_swapped,age,initial_variance,knows,perceived_x,perceived_y,perceived_variance,runner_peer,runner_gap,runner_doubt,legal19,body19,stop19,forecast19,arrive19,legal21,body21,stop21,forecast21,arrive21,press,hold,chosen,target_x,target_y,gain,price\n";
    inspect(0,.1f,0);inspect(0,9.f,0);inspect(3,.1f,0);inspect(3,.1f,1); inspect(0,.1f,0,-1);inspect(0,.1f,0,1);inspect(0,.1f,0,-1,true);
}
