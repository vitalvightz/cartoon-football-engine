#include "mind/worth.cpp"
#include <cstdio>
#include <cassert>
using namespace mind;
int main() {
 for(float len:{5.f,12.f,25.f,37.f}) for(float along:{-3.f,.3f,3.f,5.76f,8.f,12.16f,len-1,len+1,len+3})
 for(float off:{0.f,1.f,2.6f,4.f,7.f}) for(float var:{.000001f,.01f,.25f,1.f,4.f,16.f,36.f}) {
  double sd=std::sqrt(var)*len/(len+.001);
  double c=uncertain_keeper(along*len/(len+.001),off*len/(len+.001),len+.001,sd);
  std::printf("%g,%g,%g,%g,%.10g\n",len,along,off,var,c);
 }
}
