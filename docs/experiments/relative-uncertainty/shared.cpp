#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <chrono>
using namespace mind;
using pitch::AuditSnapshot;
struct Pair { int purpose; unsigned a,b; Option va,vb; float spread; };
static const AuditChoice* choice(const std::vector<AuditChoice>& v,int p) {
 for(const auto& a:v) if(a.purpose==p)return &a;
 return nullptr;
}
static const Option* option(const AuditChoice* q,unsigned slot,const Option& before) {
 if(q)for(int j=0;j<q->n;j++)if(q->slots[j]==slot&&q->o[j].kind==before.kind&&q->o[j].who==before.who)return &q->o[j];
 return nullptr;
}
struct Values { bool present=false; float a=0,b=0,da=0,db=0; };
static Values values(const std::vector<AuditChoice>& q,const Pair& p) {
 auto c=choice(q,p.purpose); auto a=option(c,p.a,p.va),b=option(c,p.b,p.vb);
 if(!a||!b)return {};
 return {true,a->worth,b->worth,far(a->x,a->y,p.va.x,p.va.y),far(b->x,b->y,p.vb.x,p.vb.y)};
}
static void out(const Values& q) {if(!q.present)std::cout<<"null";else std::cout<<"["<<q.a<<","<<q.b<<","<<q.da<<","<<q.db<<"]";}
static std::vector<AuditChoice> run(const AuditSnapshot& s,int mode,double& ms,float& uncertainty) {
 audit_mode=0;covariance_on=true;audit_truth=mode==1;audit_perturb=mode==2;audit_choices.clear(); Mind m=s.before;Shout sh;Notes no{};
 auto start=std::chrono::steady_clock::now();think(m,s.self,s.team,s.now,sh,&no,s.explains);ms+=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
 float sum=0;for(int i=0;i<ALL;i++)if(i!=s.self.me)sum+=no.unsure[i]*no.unsure[i];uncertainty=std::sqrt(sum/(ALL-1));
 return audit_choices;
}
int main(int argc,char** argv) {
 if(argc<2||argc>4)return 2;
 int designated=argc>=3?std::atoi(argv[2]):-1,purpose=argc>=4?std::atoi(argv[3]):-1;
 std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};unsigned ordinal=0,movement=0;
 std::cout<<std::setprecision(10);
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)) {
  ++ordinal;if(designated>=0&&s.player!=designated)continue;
  for(int j=0;j<ALL;j++) { int w=(j+(s.player>=SIDE?SIDE:0))%ALL; truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0]; truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1]; truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2]; truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3]; }
  double basems=0,truthms=0,pertms=0;float un=0,throwaway=0;
  auto normal=run(s,0,basems,un);std::vector<Pair> pairs;
  for(const auto& q:normal) {
   if(purpose>=0&&q.purpose!=purpose)continue;
   if(q.purpose==3&&designated<0&&movement++%20!=0)continue;
   if(q.n<2)continue;
   int top=0,second=-1,cur=-1;
   for(int i=0;i<q.n;i++){if(q.o[i].worth>q.o[top].worth||q.o[i].worth==q.o[top].worth&&q.slots[i]<q.slots[top])top=i;if(int(q.slots[i])==q.current)cur=i;}
   for(int i=0;i<q.n;i++)if(i!=top&&(second<0||q.o[i].worth>q.o[second].worth||q.o[i].worth==q.o[second].worth&&q.slots[i]<q.slots[second]))second=i;
   if(cur>=0&&cur!=top)second=cur;
   pairs.push_back({q.purpose,q.slots[top],q.slots[second],q.o[top],q.o[second],q.natural});
  }
  if(pairs.empty())continue;
  auto actual=run(s,1,truthms,throwaway);
  std::vector<std::vector<Values>> panel(pairs.size());
  std::mt19937 gen(s.before.seed ^ (ordinal*2654435761u));std::normal_distribution<float> z;
  audit_people=audit_clamped=audit_psd=0;
  for(int k=0;k<32;k++) {
   if(k%2==0)for(auto& row:audit_z)for(float& v:row)v=z(gen);
   else for(auto& row:audit_z)for(float& v:row)v=-v;
   auto q=run(s,2,pertms,throwaway);
   for(unsigned j=0;j<pairs.size();j++)panel[j].push_back(values(q,pairs[j]));
  }
  for(unsigned j=0;j<pairs.size();j++){
   const auto& p=pairs[j];std::cout<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"ordinal\":"<<ordinal<<",\"purpose\":"<<p.purpose<<",\"a\":"<<p.a<<",\"b\":"<<p.b<<",\"base\":["<<p.va.worth<<","<<p.vb.worth<<"],\"spread\":"<<p.spread<<",\"uncertainty\":"<<un<<",\"actual\":";out(values(actual,p));
   std::cout<<",\"samples\":[";for(unsigned k=0;k<panel[j].size();k++){if(k)std::cout<<",";out(panel[j][k]);}
   std::cout<<"],\"base_ms\":"<<basems<<",\"per_sample_ms\":"<<pertms/32<<",\"people\":"<<audit_people<<",\"clamped\":"<<audit_clamped<<",\"psd\":"<<audit_psd<<"}\n";
  }
 }
}
