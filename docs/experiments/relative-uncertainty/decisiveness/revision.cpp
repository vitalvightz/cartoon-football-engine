#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <iostream>
#include <fstream>
#include <iomanip>
using namespace mind; using pitch::AuditSnapshot;
int main(int argc,char** argv){
 if(argc!=2)return 2; std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};
 int ord=0; while(in.read(reinterpret_cast<char*>(&s),sizeof s)){++ord;if(ord!=112&&ord!=150)continue;
 for(int cov=0;cov<2;cov++){
  audit_mode=0; covariance_on=cov;audit_truth=audit_perturb=audit_pair_only=false;audit_choices.clear();Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
  auto q=std::find_if(audit_choices.begin(),audit_choices.end(),[](auto& a){return a.purpose==3;}); if(q==audit_choices.end())return 3;
  const Option *a=nullptr,*b=nullptr;for(int j=0;j<q->n;j++){if(q->slots[j]==4)a=&q->o[j];if(q->slots[j]==0)b=&q->o[j];}if(!a||!b)return 4;
  audit_pair[0]=*a;audit_pair[1]=*b;float nominal=a->worth-b->worth;float effort=b->effort-a->effort;
  for(int j=0;j<ALL;j++){int w=(j+(s.player>=SIDE?SIDE:0))%ALL;truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0];truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1];truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2];truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3];}
  audit_truth=true;audit_pair_only=true;audit_pair_hit=false;Mind actual=s.before;think(actual,s.self,s.team,s.now,sh,nullptr,false);
  std::cout<<std::setprecision(10)<<"ordinal "<<ord<<" player "<<s.player<<" time "<<s.now<<" covariance "<<cov<<" nominal "<<nominal<<" actual "<<(audit_pair_result[0].worth-audit_pair_result[1].worth)<<" hit "<<audit_pair_hit<<" effort saving "<<effort<<"\n";
 }
 }
}
