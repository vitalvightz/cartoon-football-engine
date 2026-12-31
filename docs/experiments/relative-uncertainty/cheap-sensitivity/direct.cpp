#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <chrono>
using namespace mind; using pitch::AuditSnapshot;
struct Match {AuditSnapshot s;Option a,b;};
static double run(const AuditSnapshot& s,bool only,bool direct=false,bool numeric=false) {
 audit_pair_only=only;audit_direct_price=direct;audit_price_numeric_on=numeric;
 audit_mode=0;covariance_on=true;audit_truth=false;audit_perturb=false;audit_choices.clear();Mind m=s.before;Shout sh;
 auto t=std::chrono::steady_clock::now();think(m,s.self,s.team,s.now,sh,nullptr,false);return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count();
}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};std::vector<Match> eligible;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
  run(s,false);const AuditChoice* q=nullptr;for(const auto& t:audit_choices)if(t.purpose==3){q=&t;break;}if(!q||q->current<0)continue;
  const Option *cur=nullptr,*like=nullptr;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->current)cur=&q->o[j];if(int(q->slots[j])==q->liked)like=&q->o[j];}
  if(!cur||!like||cur==like||cur->kind!=Kind::go||like->kind!=Kind::go||like->worth<=cur->worth)continue;
  eligible.push_back({s,*like,*cur});
 }
 if(eligible.empty())return 0;
 auto k=*std::min_element(eligible.begin(),eligible.end(),[](const Match& a,const Match& b){return std::fabs(a.s.now-1.75f)<std::fabs(b.s.now-1.75f);});
 s=k.s;audit_pair[0]=k.a;audit_pair[1]=k.b;run(s,true,true,true);
 double max_value_error=0;for(int j=0;j<2;j++)max_value_error=std::max(max_value_error,double(std::fabs(audit_pair[j].worth-audit_pair_result[j].worth)));
 std::vector<float> slope,fd;float on=carries(1);
 for(int j=0;j<ALL;j++)if(j!=s.self.me&&s.before.sees.playing[j]){
  float p=std::sqrt(std::max(0.f,audit_now.doubt[j])),c=p>0?audit_now.both[j]/p:0,v=std::sqrt(std::max(0.f,audit_now.doubt_v[j]-c*c));
  for(bool numeric:{false,true}) {
   auto* g=numeric?audit_price_numeric:audit_price_gradient;auto& dest=numeric?fd:slope;
   // worth = gain - price - effort. Pair = A-B.
   float x=g[1].x[j]-g[0].x[j], y=g[1].y[j]-g[0].y[j];
   dest.insert(dest.end(),{x*(p+on*c),y*(p+on*c),x*on*v,y*on*v});
  }
 }
 // Time the increment inside an identical already-created pair context.
 // No numerical check or competing evaluations in measured section.
 double base=0,direct=0;
 for(int j=0;j<16;j++)if(j%2==0){base+=run(s,true,false);direct+=run(s,true,true);}else{direct+=run(s,true,true);base+=run(s,true,false);}
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"max_value_error\":"<<max_value_error<<",\"base_us\":"<<base/16<<",\"direct_us\":"<<direct/16<<",\"slope\":[";
 for(unsigned j=0;j<slope.size();j++)std::cout<<(j?",":"")<<slope[j];std::cout<<"],\"conditional_fd\":[";
 for(unsigned j=0;j<fd.size();j++)std::cout<<(j?",":"")<<fd[j];std::cout<<"]}\n";
}
