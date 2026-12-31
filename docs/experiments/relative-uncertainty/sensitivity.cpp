#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <algorithm>
using namespace mind; using pitch::AuditSnapshot;
struct Match {AuditSnapshot s;Option a,b;float weight[ALL];};
static void run(const AuditSnapshot& s,bool only,bool pert=false) {
 audit_pair_only=only;audit_mode=0;covariance_on=true;audit_truth=false;audit_perturb=pert;audit_choices.clear();Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
}
static float margin(const AuditSnapshot& s) {run(s,true,true);return audit_pair_result[0].worth-audit_pair_result[1].worth;}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};std::vector<Match> eligible;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
  run(s,false);const AuditChoice* q=nullptr;for(const auto& t:audit_choices)if(t.purpose==3){q=&t;break;}if(!q||q->current<0)continue;
  const Option *cur=nullptr,*like=nullptr;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->current)cur=&q->o[j];if(int(q->slots[j])==q->liked)like=&q->o[j];}
  if(!cur||!like||cur==like||cur->kind!=Kind::go||like->kind!=Kind::go||like->worth<=cur->worth)continue;
  // The exact previous gaze relevance is already carried in Mind.
  Match k{s,*like,*cur,{}};std::copy(s.before.matters,s.before.matters+ALL,k.weight);eligible.push_back(k);
 }
 if(eligible.empty())return 0;
 auto k=*std::min_element(eligible.begin(),eligible.end(),[](const Match& a,const Match& b){return std::fabs(a.s.now-1.75f)<std::fabs(b.s.now-1.75f);});
 s=k.s;audit_pair[0]=k.a;audit_pair[1]=k.b;
 run(s,true,false);float baseline=audit_pair_result[0].worth-audit_pair_result[1].worth;
 if(std::fabs(baseline-(k.a.worth-k.b.worth))>1e-6)return 3;
 float contributions[ALL]={};for(auto& row:audit_z)for(float& v:row)v=0;
 for(int j=0;j<ALL;j++)if(j!=s.self.me&&s.before.sees.playing[j])for(int axis=0;axis<4;axis++){
  audit_z[j][axis]=1;float plus=margin(s);audit_z[j][axis]=-1;float minus=margin(s);audit_z[j][axis]=0;float d=.5f*(plus-minus);contributions[j]+=d*d;
 }
 // independent offline shared-state estimate with antithetic draws,
 // same exact fixed pair, no true geometry in scoring.
 std::mt19937 gen(s.before.seed);std::normal_distribution<float> z;
 float samples[32];for(int n=0;n<32;n++){if(n%2==0)for(auto& row:audit_z)for(float& v:row)v=z(gen);else for(auto& row:audit_z)for(float& v:row)v=-v;samples[n]=margin(s);}
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"margin\":"<<baseline<<",\"contributions\":[";
 for(int j=0;j<ALL;j++)std::cout<<(j?",":"")<<contributions[j];std::cout<<"],\"attention\":[";
 for(int j=0;j<ALL;j++)std::cout<<(j?",":"")<<k.weight[j];std::cout<<"],\"samples\":[";
 for(int j=0;j<32;j++)std::cout<<(j?",":"")<<samples[j];std::cout<<"]}\n";
}
