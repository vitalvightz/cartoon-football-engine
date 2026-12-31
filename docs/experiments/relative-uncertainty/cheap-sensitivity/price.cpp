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
 if(loose&&z)race(m,s,n); // no chooser, no Moment, no new path model
 bool ours=m.side_on_ball>0;
 const Point place=z?belongs(m,s,team,n,ours):Point{m.place_x,m.place_y};
 bool called=m.sees.calls!=NOBODY&&n.t_caller<n.first_me+1;
 leaves_to_nearest(m,s,n,loose,called);
 const float back=ours?BACK_AGAIN*std::exp(-std::pow(ctx.now-m.turned_over_at,2)/(SURE_BY*SURE_BY)):0;
 const Places places(m,s,team,n,ours,place);std::optional<Places> lost;if(back>.02f)lost.emplace(m,s,team,n,false,belongs(m,s,team,n,false));
 const float strict=team.plan.strict*(.5f+s.rated.teamwork)*(s.me?1.f:2.5f),coeff=W.leaving*ORDINARY_ATTACK*strict;
 float price[2]={};
 for(int j=0;j<2;j++){
  Way way(s,audit_pair[j].x,audit_pair[j].y,audit_pair[j].pace);
  for(int h=0;h<2;h++){float c=places.costs(!s.me,way.x[h],way.y[h]);if(lost)c+=back*(lost->costs(!s.me,way.x[h],way.y[h])-c);price[j]+=.5f*(1-audit_held[j][h])*c;}
  price[j]*=coeff;
 }
 return price[1]-price[0]; // contribution to A-B worth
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
 float base=k.a.worth-k.b.worth,price0=price_margin(audit_price_context,nullptr),expected=k.b.price-k.a.price;
 float nominal_error=std::fabs(price0-expected);
 std::mt19937 gen(s.before.seed);std::normal_distribution<float> normal;
 float z[ALL][4],samples[32];double us=0;
 for(int j=0;j<32;j++){
  if(j%2==0)for(auto& row:z)for(float& v:row)v=normal(gen);else for(auto& row:z)for(float& v:row)v=-v;
  auto start=std::chrono::steady_clock::now();float p=price_margin(audit_price_context,z);us+=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();samples[j]=base+(p-price0);
 }
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"holder\":"<<audit_price_context.m.holder<<",\"base\":"<<base<<",\"nominal_error\":"<<nominal_error<<",\"per_sample_us\":"<<us/32<<",\"samples\":[";
 for(int j=0;j<32;j++)std::cout<<(j?",":"")<<samples[j];std::cout<<"]}\n";
}
