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
 s=k.s;audit_pair[0]=k.a;audit_pair[1]=k.b;
 run(s,true,false);float baseline=audit_pair_result[0].worth-audit_pair_result[1].worth;
 if(std::fabs(baseline-(k.a.worth-k.b.worth))>1e-6)return 3;

 if(k.chosen!=k.current)return 0;
 audit_pair_only=false;audit_truth=false;audit_perturb=false;Mind normal=s.before;Shout sh;think(normal,s.self,s.team,s.now,sh,nullptr,false);
 audit_delay=normal.think_at-s.now;
 run(s,true,false);
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"delay\":"<<audit_delay<<",\"nominal\":["<<audit_pair_result[0].worth<<","<<audit_pair_result[1].worth<<","<<audit_delayed_gain[0]-audit_delayed_price[0]<<","<<audit_delayed_min_effort[0]<<","<<audit_pair_h[0][0]-audit_pair_h[1][0]<<","<<audit_pair_h[0][1]-audit_pair_h[1][1]<<","<<audit_delayed_gain[1]-audit_delayed_price[1]<<","<<audit_delayed_effort[0]<<","<<audit_delayed_effort[1]<<"],\"samples\":[";
 std::mt19937 gen(s.before.seed);std::normal_distribution<float> z;
 for(int n=0;n<32;n++){
   if(n%2==0)for(auto& row:audit_z)for(float& v:row)v=z(gen);else for(auto& row:audit_z)for(float& v:row)v=-v;
   margin(s);if(!audit_pair_hit)return 5;
   std::cout<<(n?",":"")<<"["<<audit_pair_result[0].worth<<","<<audit_pair_result[1].worth<<","<<audit_delayed_gain[0]-audit_delayed_price[0]<<","<<audit_delayed_min_effort[0]<<","<<audit_pair_h[0][0]-audit_pair_h[1][0]<<","<<audit_pair_h[0][1]-audit_pair_h[1][1]<<","<<audit_delayed_gain[1]-audit_delayed_price[1]<<","<<audit_delayed_effort[0]<<","<<audit_delayed_effort[1]<<"]";
 }
 std::cout<<"]}\n";
}
