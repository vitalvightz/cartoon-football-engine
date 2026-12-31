#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <algorithm>
using namespace mind; using pitch::AuditSnapshot;
struct Match {AuditSnapshot s;Option a,b;float spread,accum,sure,skill,heat;int chosen,current;};
static void run(const AuditSnapshot& s,bool only,bool pert=false) {
 audit_pair_only=only;audit_mode=0;covariance_on=true;audit_truth=false;audit_perturb=pert;audit_pair_hit=false;audit_choices.clear();Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
}
static float margin(const AuditSnapshot& s) {run(s,true,true);return audit_pair_result[0].worth-audit_pair_result[1].worth;}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};std::vector<Match> eligible;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
  run(s,false);const AuditChoice* q=nullptr;for(const auto& t:audit_choices)if(t.purpose==3){q=&t;break;}if(!q||q->current<0)continue;
  const Option *cur=nullptr,*like=nullptr;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->current)cur=&q->o[j];if(int(q->slots[j])==q->liked)like=&q->o[j];}
  if(!cur||!like||cur==like||cur->kind!=Kind::go||like->kind!=Kind::go||like->worth<=cur->worth)continue;
  // The exact previous gaze relevance is already carried in Mind.
  Match k{s,*like,*cur,q->natural,q->accumulated,q->sure,q->skill,q->heat,q->chosen,q->current};eligible.push_back(k);
 }
 if(eligible.empty())return 0;
 auto k=*std::min_element(eligible.begin(),eligible.end(),[](const Match& a,const Match& b){return std::fabs(a.s.now-1.75f)<std::fabs(b.s.now-1.75f);});

 auto dump=[](Option o){std::cout<<"["<<int(o.kind)<<","<<int(o.who)<<","<<o.x<<","<<o.y<<","<<o.pace<<","<<o.worth<<","<<o.gain<<","<<o.price<<","<<o.effort<<"]";};
 std::cout<<std::setprecision(10)<<"{\"player\":"<<k.s.player<<",\"time\":"<<k.s.now<<",\"options\":[";
 dump(k.a);std::cout<<",";dump(k.b);std::cout<<"]}\n";
}
