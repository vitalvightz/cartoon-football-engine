#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <chrono>
using namespace mind;
using pitch::AuditSnapshot;
static double run(const AuditSnapshot& s,bool only) {
 audit_pair_only=only;audit_mode=0;covariance_on=true;audit_truth=false;audit_perturb=false;audit_choices.clear();Mind m=s.before;Shout sh;
 auto start=std::chrono::steady_clock::now();think(m,s.self,s.team,s.now,sh,nullptr,false);return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();
}
int main(int argc,char** argv) {
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};
 unsigned moves=0,incumbents=0,positive=0,eligible=0,sampled=0,mismatch=0;double total=0,pairtime=0,maxerr=0;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)) {
  run(s,false);const AuditChoice* q=nullptr;for(const auto& c:audit_choices)if(c.purpose==3){q=&c;break;}
  if(!q)continue;++moves;if(q->current<0)continue;++incumbents;
  int cur=-1,like=-1;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->current)cur=j;if(int(q->slots[j])==q->liked)like=j;}
  if(cur<0||like<0||cur==like||q->o[like].worth<=q->o[cur].worth)continue;++positive;
  if(q->o[cur].kind!=Kind::go||q->o[like].kind!=Kind::go)continue;++eligible;
  if(eligible%5!=1)continue;++sampled;
  audit_pair[0]=q->o[like];audit_pair[1]=q->o[cur];
  // interleave three timed repetitions of same frozen thought
  for(int k=0;k<3;k++){
   if(k%2==0){total+=run(s,false);pairtime+=run(s,true);}else{pairtime+=run(s,true);total+=run(s,false);}
   for(int j=0;j<2;j++){double e=std::fabs(audit_pair[j].worth-audit_pair_result[j].worth);maxerr=std::max(maxerr,e);if(e>1e-6)++mismatch;}
  }
 }
 std::cout<<moves<<" "<<incumbents<<" "<<positive<<" "<<eligible<<" "<<sampled<<" "<<mismatch<<" "<<std::setprecision(10)<<maxerr<<" "<<total<<" "<<pairtime<<"\n";
}
