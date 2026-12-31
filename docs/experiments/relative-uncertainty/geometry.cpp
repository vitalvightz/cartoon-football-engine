#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
using namespace mind;
using pitch::AuditSnapshot;
int main(int argc,char** argv){
 if(argc<2||argc>3)return 2;int observer=argc==3?std::atoi(argv[2]):2;
 std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};
 std::cout<<std::setprecision(9);
 unsigned o=0;while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
 ++o;if(s.player!=observer)continue;
 Mind m=s.before;carry_ball(m.sees,s.now,s.self.rated.anticipation);Now n;place_everyone(m,s.self,s.team,s.now,n);
 std::cout<<"{\"ordinal\":"<<o<<",\"t\":"<<s.now<<",\"b\":["<<m.sees.ball_x<<","<<m.sees.ball_y<<"],\"ball_actual\":["<<s.ball[0]<<","<<s.ball[1]<<"],\"people\":[";
 for(int j=0;j<ALL;j++){
  if(j)std::cout<<",";
  std::cout<<"["<<j<<","<<n.x[j]<<","<<n.y[j]<<","<<n.vx[j]<<","<<n.vy[j]<<","<<n.doubt[j]<<","<<n.doubt_v[j]<<","<<n.both[j]<<","<<s.actual[j][0]<<","<<s.actual[j][1]<<","<<s.actual[j][2]<<","<<s.actual[j][3]<<","<<s.before.sees.who[j].at<<","<<s.before.sees.clear[j]<<","<<int(s.before.sees.sight[j])<<"]";
 }
 std::cout<<"]}\n";
 }
}
