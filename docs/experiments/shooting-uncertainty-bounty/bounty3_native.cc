#include "mind/worth.hpp"
#include <cstdio>
using namespace mind;
int main() {
 for(float ky:{34.f,39.f,43.f}) {
  Scene s{}; for(int i=0;i<ALL;i++) s.x[i]=-999;
  s.x[SIDE]=100.f;s.y[SIDE]=ky;
  for(float var:{0.f,.25f,4.f,16.f,36.f}) {
    s.unsure[SIDE]=var;float aim=0;float score=shot(s,80.f,34.f,.75f,0.f,&aim);
    std::printf("keeper_y=%g variance=%g shot=%0.9f aim=%g\n",ky,var,score,aim);
  }
 }
}
