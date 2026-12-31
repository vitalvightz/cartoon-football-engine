#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <algorithm>
#include <chrono>
using namespace mind; using pitch::AuditSnapshot;
struct Match {AuditSnapshot s;Option a,b;};
static void run(const AuditSnapshot& s,bool only) {
 audit_pair_only=only;audit_price_capture=only;audit_mode=0;covariance_on=true;audit_truth=false;audit_perturb=false;audit_choices.clear();Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);
}
static float price_margin(const PriceContext& ctx, const float z[ALL][4]) {
 const Mind& m=ctx.m;const Self& s=ctx.s;const TeamPlan& team=ctx.team;Now n=ctx.n;
 // Same current per-player covariance and antithetic normals as the full diagnostic.
 if(z)for(int i=0;i<ALL;i++)if(i!=s.me&&m.sees.playing[i]){
  float p=std::sqrt(std::max(0.f,n.doubt[i])),c=p>0?n.both[i]/p:0,v=std::sqrt(std::max(0.f,n.doubt_v[i]-c*c));
  n.x[i]=clamp(n.x[i]+p*z[i][0],0,LONG);n.y[i]=clamp(n.y[i]+p*z[i][1],0,WIDE);
  n.vx[i]+=c*z[i][0]+v*z[i][2];n.vy[i]+=c*z[i][1]+v*z[i][3];
 }
 bool loose=m.holder==NOBODY&&!m.sees.restart;
 if(loose&&z)race(m,s,n);
 Mind copy=m;if(z){Point q=belongs(copy,s,team,n,copy.side_on_ball>0);copy.place_x=q.x;copy.place_y=q.y;}
 audit_price_only=true;Shout sh;without_it(copy,s,team,n,ctx.now,sh,nullptr,false);audit_price_only=false;
 return audit_price_margin;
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
 s=k.s;audit_pair[0]=k.a;audit_pair[1]=k.b;run(s,true);
 double full=0,eight=0,sixteen=0;float checksum=0; constexpr int reps=12;
 auto batch=[&](int count){auto start=std::chrono::steady_clock::now();std::mt19937 gen(s.before.seed);std::normal_distribution<float> normal;float z[ALL][4];for(int j=0;j<count;j++){if(j%2==0)for(auto& row:z)for(float& v:row)v=normal(gen);else for(auto& row:z)for(float& v:row)v=-v;checksum+=price_margin(audit_price_context,z);}return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();};
 auto thought=[&](){auto start=std::chrono::steady_clock::now();run(s,false);return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();};
 for(int n=0;n<reps;n++)if(n%2==0){full+=thought();eight+=batch(8);sixteen+=batch(16);}else{sixteen+=batch(16);eight+=batch(8);full+=thought();}
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"holder\":"<<audit_price_context.m.holder<<",\"full_us\":"<<full/reps<<",\"eight_us\":"<<eight/reps<<",\"sixteen_us\":"<<sixteen/reps<<",\"checksum\":"<<checksum<<"}\n";
}
