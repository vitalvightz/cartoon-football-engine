#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
using namespace mind;
using pitch::AuditSnapshot;
static void opt(const Option& o) {std::cout<<"["<<int(o.kind)<<","<<int(o.who)<<","<<o.x<<","<<o.y<<","<<o.pace<<","<<o.worth<<","<<o.gain<<","<<o.price<<","<<o.effort<<"]";}
int main(int argc,char** argv) {
 if(argc!=2)return 2;
 std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};
 std::cout<<std::setprecision(10);
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)) {
  for(auto& a:audit_scales) for(float& x:a)x=-1;
  std::cout<<"{\"player\":"<<s.player<<",\"t\":"<<s.now<<",\"holder\":"<<s.holder<<",\"epoch\":"<<s.before.choices<<",\"pitch_rng\":\""<<s.pitch_rng<<"\",\"recorded\":";opt(s.after.doing);
  std::cout<<",\"actual_first\":";opt(s.after.first);
  std::cout<<",\"ball\":[";for(int j=0;j<6;j++)std::cout<<(j?",":"")<<s.ball[j];std::cout<<"],\"physical\":[";
  for(int j=0;j<22;j++)for(int k=0;k<4;k++)std::cout<<(j||k?",":"")<<s.actual[j][k];std::cout<<"],\"modes\":[";
  for(int m=0;m<4;m++) {
   audit_mode=m;covariance_on=m==1||m==2; audit_choices.clear();Mind copy=s.before;Shout shout;Notes notes{};bool thought=think(copy,s.self,s.team,s.now,shout,&notes,s.explains);
   std::cout<<(m?",":"")<<"{\"mode\":"<<m<<",\"thought\":"<<thought<<",\"action\":";opt(copy.doing);std::cout<<",\"first\":";opt(copy.first);
   std::cout<<",\"look\":"<<copy.looks_at<<",\"look_xy\":["<<copy.look_x<<","<<copy.look_y<<"],\"matters\":[";
   for(int j=0;j<=ALL;j++)std::cout<<(j?",":"")<<copy.matters[j];
   std::cout<<"],\"choice\":[";
   bool first=true;
   for(const auto& q:audit_choices) {
    std::cout<<(first?"":",");first=false;
    std::cout<<"{\"purpose\":"<<q.purpose<<",\"natural\":"<<q.natural<<",\"used\":"<<q.used<<",\"override\":"<<q.overridden<<",\"current\":"<<q.current<<",\"liked\":"<<q.liked<<",\"chosen\":"<<q.chosen<<",\"skill\":"<<q.skill<<",\"heat\":"<<q.heat<<",\"before\":"<<q.before<<",\"doubt\":"<<q.accumulated<<",\"sure\":"<<q.sure<<",\"options\":[";
    for(int i=0;i<q.n;i++) {std::cout<<(i?",":"")<<"{\"slot\":"<<q.slots[i]<<",\"o\":";opt(q.o[i]);std::cout<<",\"draw\":"<<q.draw[i]<<",\"felt\":"<<q.felt[i]<<"}";}
    std::cout<<"]}";
   }std::cout<<"]}";
  }std::cout<<"]}\n";
 }
 return 0;
}
