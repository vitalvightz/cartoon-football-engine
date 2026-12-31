// Read existing captures, evaluate only listed snapshots once, recover the existing action values.
#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <vector>
using namespace mind; using pitch::AuditSnapshot;
struct Pick {int purpose,a,b;};
static void out(const Option& o){ std::cout<<"["<<int(o.kind)<<","<<int(o.who)<<","<<o.x<<","<<o.y<<","<<o.pace<<","<<o.worth<<","<<o.gain<<","<<o.price<<","<<o.effort<<"]"; }
int main(int argc,char** argv) {
 if(argc!=2)return 2;
 std::map<unsigned,std::vector<Pick>> picks; unsigned ordinal; Pick p;
 while(std::cin>>ordinal>>p.purpose>>p.a>>p.b)picks[ordinal].push_back(p);
 std::ifstream in(argv[1],std::ios::binary); AuditSnapshot s{}; ordinal=0;
 std::cout<<std::setprecision(10);
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)) {
  ++ordinal; if(!picks.count(ordinal))continue;
  audit_mode=0; covariance_on=true; audit_truth=audit_perturb=false; audit_choices.clear();
  Mind m=s.before; Shout sh; Notes no{}; think(m,s.self,s.team,s.now,sh,&no,s.explains);
  for(auto p:picks[ordinal]) {
   const AuditChoice *q=nullptr; for(const auto& a:audit_choices)if(a.purpose==p.purpose)q=&a;
   if(!q)return 3;
   int a=-1,b=-1; for(int i=0;i<q->n;i++){if(int(q->slots[i])==p.a)a=i;if(int(q->slots[i])==p.b)b=i;}
   if(a<0||b<0)return 4;
   std::cout<<"{\"ordinal\":"<<ordinal<<",\"purpose\":"<<p.purpose<<",\"time\":"<<s.now<<",\"player\":"<<s.player<<",\"a\":"<<p.a<<",\"b\":"<<p.b<<",\"current\":"<<q->current<<",\"liked\":"<<q->liked<<",\"chosen\":"<<q->chosen<<",\"skill\":"<<q->skill<<",\"heat\":"<<q->heat<<",\"before\":"<<q->before<<",\"accum\":"<<q->accumulated<<",\"sure\":"<<q->sure<<",\"news\":"<<audit_news<<",\"holder\":"<<no.holder<<",\"options\":[";
   out(q->o[a]);std::cout<<",";out(q->o[b]);std::cout<<"]}\n";
  }
 }
}
