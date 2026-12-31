#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
using namespace mind;using pitch::AuditSnapshot;
static void opt(const Option& o){std::cout<<"["<<int(o.kind)<<","<<int(o.who)<<","<<o.x<<","<<o.y<<","<<o.pace<<","<<o.worth<<","<<o.gain<<","<<o.price<<","<<o.effort<<"]";}
static bool mode(const AuditSnapshot& s,bool actual,bool emit){
 audit_pair_only=false;audit_mode=0;covariance_on=true;audit_truth=actual;audit_perturb=false;audit_choices.clear();
 for(int j=0;j<ALL;j++){int w=(j+(s.player>=SIDE?SIDE:0))%ALL;truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0];truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1];truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2];truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3];}
 Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
 const AuditChoice* q=nullptr;for(const auto& c:audit_choices)if(c.purpose==4||c.purpose==5){q=&c;break;}
 if(!q){if(emit)std::cout<<"null";return false;}
 if(!emit)return true;
 std::cout<<"{\"purpose\":"<<q->purpose<<",\"current\":"<<q->current<<",\"liked\":"<<q->liked<<",\"chosen\":"<<q->chosen<<",\"doubt\":"<<q->accumulated<<",\"sure\":"<<q->sure<<",\"spread\":"<<q->natural<<",\"news\":"<<audit_news<<",\"next\":"<<m.think_at<<",\"holder\":"<<m.holder<<",\"wait\":"<<audit_wait_slot<<",\"ball\":[";
 for(int j=0;j<6;j++)std::cout<<(j?",":"")<<audit_ball[j];std::cout<<"],\"options\":[";
 for(int i=0;i<q->n;i++){std::cout<<(i?",":"")<<"{\"slot\":"<<q->slots[i]<<",\"opt\":";opt(q->o[i]);std::cout<<",\"turn\":"<<audit_turns[i]<<",\"end\":"<<audit_ends[i]<<"}";}std::cout<<"]}";
 return true;
}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};unsigned idx=0;
 std::cout<<std::setprecision(10);
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
  ++idx;if(!mode(s,false,false))continue;
  std::cout<<"{\"idx\":"<<idx<<",\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"actual_holder\":"<<s.holder<<",\"recorded\":";opt(s.after.doing);std::cout<<",\"recorded_first\":";opt(s.after.first);
  std::cout<<",\"nominal\":";mode(s,false,true);std::cout<<",\"truth\":";mode(s,true,true);std::cout<<"}\n";
 }
}
