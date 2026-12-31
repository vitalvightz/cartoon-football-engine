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
 // Same earlier 32 fixed-pair draws; price and gain not stored previously.
 std::mt19937 gen(s.before.seed);std::normal_distribution<float> z;
 float samples[32],prices[32],gains[32];int valid[32];
 for(int n=0;n<32;n++){
  if(n%2==0)for(auto& row:audit_z)for(float& v:row)v=z(gen);else for(auto& row:audit_z)for(float& v:row)v=-v;
  samples[n]=margin(s);valid[n]=audit_pair_hit;
  prices[n]=audit_pair_result[1].price-audit_pair_result[0].price;
  gains[n]=audit_pair_result[0].gain-audit_pair_result[1].gain;
 }
 // Fixed action pair on true current other-player geometry only; no real choice inference.
 for(int j=0;j<ALL;j++) {int w=(j+(s.player>=SIDE?SIDE:0))%ALL;truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0];truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1];truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2];truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3];}
 audit_truth=true;audit_perturb=false;audit_pair_only=true;audit_pair_hit=false;Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
 float actual=audit_pair_result[0].worth-audit_pair_result[1].worth;
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"base\":"<<baseline<<",\"spread\":"<<k.spread<<",\"accum\":"<<k.accum<<",\"sure\":"<<k.sure<<",\"old_switch\":"<<(k.chosen!=k.current)<<",\"skill\":"<<k.skill<<",\"heat\":"<<k.heat<<",\"truth\":";
 if(audit_pair_hit)std::cout<<actual;else std::cout<<"null";
 std::cout<<",\"total\":[";for(int j=0;j<32;j++){if(j)std::cout<<",";if(valid[j])std::cout<<samples[j];else std::cout<<"null";}
 std::cout<<"],\"price\":[";for(int j=0;j<32;j++){if(j)std::cout<<",";if(valid[j])std::cout<<prices[j];else std::cout<<"null";}
 std::cout<<"],\"gain\":[";for(int j=0;j<32;j++){if(j)std::cout<<",";if(valid[j])std::cout<<gains[j];else std::cout<<"null";}std::cout<<"]}\n";
}
