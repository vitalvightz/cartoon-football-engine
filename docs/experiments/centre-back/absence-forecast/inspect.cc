// Only observed state is supplied. Exercise the real without_it() and options;
// the diagnostic clone prints route evidence for each contemplated own move.
#include "mind/think.cpp"
#include <iostream>
#include <iomanip>
using namespace mind;
static void inspect(int mode) {
    Mind m;begin(m,9370100);m.holder=20;m.side_on_ball=-1;
    m.sees.ball_x=31;m.sees.ball_y=30;m.sees.ball_z=.11f;m.sees.ball_at=3;
    const float xy[ALL][2]={{4,34},{17,62},{28.2,30.5},{27.4,35.2},{39,7},{43,54},{39,34},{43,14},{60,54},{58,34},{60,14},
      {100,34},{83,55},{83,42},{83,25},{83,10},{62,54},{62,32},{62,17},{49,53},{31,30},{22,43}};
    for(int i=0;i<ALL;i++) {m.sees.playing[i]=true;m.sees.who[i]={xy[i][0],xy[i][1],0,0,3,.1f,0,0};}
    Self s{};s.me=2;s.x=xy[2][0];s.y=xy[2][1];s.vx=1.2f;s.vy=-.2f;s.legs=ORDINARY;s.knows=0;s.rated={.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f,.75f};
    TeamPlan team{};team.plan={.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f,.5f};
    const float dx[SIDE]={0,-11.268116f,-11.268116f,-11.268116f,-11.268116f,1.252013f,1.252013f,1.252013f,13.772141f,13.772141f,13.772141f};
    const float dy[SIDE]={0,16.5f,5.5f,-5.5f,-16.5f,11.5f,0,-11.5f,11.f,0,-11.f};
    for(int i=0;i<SIDE;i++)team.without.dx[i]=dx[i],team.without.dy[i]=dy[i],team.with.dx[i]=dx[i],team.with.dy[i]=dy[i];
    Now n{};place_everyone(m,s,team,3,n);auto place=belongs(m,s,team,n,false);m.place_x=place.x;m.place_y=place.y;
    m.started=true;m.doing={Kind::go,NOBODY,s.x,s.y,.35f,0,0,0,0};
    if(mode==1)m.sees.who[3].doubt=9;
    if(mode==2)m.sees.who[3].vx=0,m.sees.who[3].vy=3;
    if(mode==3)m.sees.playing[3]=false;
    place_everyone(m,s,team,3,n);race(m,s,n);
    // Do not alter other player's own role reference as the negative changes.
    place=belongs(m,s,team,n,false);m.place_x=place.x;m.place_y=place.y;
    std::cerr<<"MODE,"<<mode<<"\n";
    Shout shout{};Notes q{};without_it(m,s,team,n,3,shout,&q,false);
    std::cout<<std::fixed<<std::setprecision(9);
    for(int i=0;i<q.n;i++) {const auto& z=q.options[i];std::cout<<mode<<","<<i<<","<<(i==q.chosen)<<","<<int(z.kind)<<","<<z.x<<","<<z.y<<","<<z.pace<<","<<z.worth<<","<<z.gain<<","<<z.price<<","<<z.effort<<","<<q.felt[i]<<"\n";}
    std::cout.flush();
}
int main(){std::cout<<"mode,slot,chosen,kind,x,y,pace,worth,gain,price,effort,felt\n";for(int m=0;m<4;m++)inspect(m);}
