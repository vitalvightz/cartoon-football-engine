#include "mind/think.cpp"
#include <cassert>
#include <cstdio>
using namespace mind;
int main(){
 int checked=0;
 for(int phase=0;phase<3;phase++)for(int state=0;state<4;state++)for(float t:{.15f,.9f,1.6f,3.2f})for(float y:{17.f,34.f,43.f}){
   Mind m{},r{}; Now n{},z{};
   Point ball{18,y};int who=20;
   for(int i=0;i<ALL;i++){m.sees.playing[i]=r.sees.playing[i]=true;n.x[i]=i<SIDE?14:48;n.y[i]=6+2*i;}
   n.x[20]=ball.x;n.y[20]=ball.y;
   Point target=keeps_goal(ball.x,ball.y,false);
   n.x[0]=target.x+(state==2?9:0);n.y[0]=target.y+(state==0?0:8);
   n.vx[0]=state==2?-3.4f:0;n.vy[0]=state==3?3.2f:state==1?-3.2f:0;
   n.doubt[0]=2;n.both[0]=-.3f;n.doubt_v[0]=1.5f;
   m.holder=phase==0?20:phase==1?21:NOBODY;
   m.sees.in_hands=NOBODY;m.sees.ball_x=ball.x;m.sees.ball_y=ball.y;
   // Same relative possession as seen from the opposite club's perspective:
   // rotate positions and velocities and swap team IDs.
   for(int i=0;i<ALL;i++){const int j=(i+SIDE)%ALL;z.x[j]=LONG-n.x[i];z.y[j]=WIDE-n.y[i];z.vx[j]=-n.vx[i];z.vy[j]=-n.vy[i];z.doubt[j]=n.doubt[i];z.both[j]=n.both[i];z.doubt_v[j]=n.doubt_v[i];}
   r.holder=m.holder==NOBODY?NOBODY:(m.holder+SIDE)%ALL;
   r.sees.in_hands=NOBODY;r.sees.ball_x=LONG-ball.x;r.sees.ball_y=WIDE-ball.y;
   Scene a=moment(m,n,2,t,who,ball),b=moment(r,z,13,t,9,{LONG-ball.x,WIDE-ball.y});
   // moment returns attacking orientation in both cases, so same physical keeper is slot11.
   assert(std::fabs(a.x[SIDE]-b.x[SIDE])<2e-5f);
   assert(std::fabs(a.y[SIDE]-b.y[SIDE])<2e-5f);
   assert(std::fabs(a.vx[SIDE]-b.vx[SIDE])<1e-6f);
   assert(std::fabs(a.vy[SIDE]-b.vy[SIDE])<1e-6f);
   assert(a.unsure[SIDE]==b.unsure[SIDE]);
   checked++;
 }
 std::printf("%d rotated conditional open-play forecasts match position/velocity and covariance\n",checked);
}
