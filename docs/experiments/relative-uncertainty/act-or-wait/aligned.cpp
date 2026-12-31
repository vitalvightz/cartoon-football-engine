#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <algorithm>
using namespace mind;using pitch::AuditSnapshot;
struct Pick{int i,player; Option a,b;int chosen,current,liked;float doubt,sure,spread;};
static Mind evaluate(const AuditSnapshot& s,bool pair,bool actual=false,float delay=-1){
 audit_pair_only=pair;audit_mode=0;covariance_on=true;audit_truth=actual;audit_perturb=false;audit_pair_hit=false;audit_choices.clear();audit_delay=delay;
 for(int j=0;j<ALL;j++){int w=(j+(s.player>=SIDE?SIDE:0))%ALL;truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0];truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1];truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2];truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3];}
 Mind m=s.before;Shout sh;think(m,s.self,s.team,s.now,sh,nullptr,false);return m;
}
static void opt(const Option& o){std::cout<<"["<<int(o.kind)<<","<<int(o.who)<<","<<o.x<<","<<o.y<<","<<o.pace<<","<<o.worth<<","<<o.gain<<","<<o.price<<","<<o.effort<<"]";}
static void pair(const AuditSnapshot& s,bool actual,float delay){
 evaluate(s,true,actual,delay);
 if(!audit_pair_hit){std::cout<<"null";return;}
 std::cout<<"{\"a\":";opt(audit_pair_result[0]);std::cout<<",\"b\":";opt(audit_pair_result[1]);
 if(delay>=0&&delay<AHEAD[0])std::cout<<",\"delayed\":[["<<audit_delayed_gain[0]<<","<<audit_delayed_price[0]<<","<<audit_delayed_x[0]<<","<<audit_delayed_y[0]<<"],["<<audit_delayed_gain[1]<<","<<audit_delayed_price[1]<<","<<audit_delayed_x[1]<<","<<audit_delayed_y[1]<<"]]";
 std::cout<<"}";
}

int main(int argc,char** argv){
 if(argc!=3)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{},first{},next{};int idx=std::atoi(argv[2]),i=0;bool got=false;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
   if(i++==idx){first=s;got=true;continue;}
   if(got && s.player==first.player){next=s;break;}
 }
 if(!got||next.now<=first.now||next.now-first.now>=AHEAD[0])return 3;
 evaluate(first,false);const AuditChoice* q=nullptr;for(const auto& a:audit_choices)if(a.purpose==3){q=&a;break;}
 if(!q)return 4;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->liked)audit_pair[0]=q->o[j];if(int(q->slots[j])==q->current)audit_pair[1]=q->o[j];}
 float dt=next.now-first.now;
 evaluate(first,true,true,dt);if(!audit_pair_hit)return 5;
 float immediate=audit_pair_result[0].worth-audit_pair_result[1].worth;
 float pred_gross=audit_delayed_gain[0]-audit_delayed_price[0]-audit_delayed_gain[1]+audit_delayed_price[1],pred_effort=audit_delayed_effort[0]-audit_delayed_effort[1];
 const float h[2]={dt,dt};const Way from(first.self,audit_pair[1].x,audit_pair[1].y,audit_pair[1].pace,h);
 float pe=far(from.x[1],from.y[1],next.self.x,next.self.y),ve=far(from.ux*from.v[1],from.uy*from.v[1],next.self.vx,next.self.vy);
 AHEAD[0]-=dt;AHEAD[1]-=dt;evaluate(next,true,true);if(!audit_pair_hit)return 6;
 float actual=audit_pair_result[0].worth-audit_pair_result[1].worth,actual_effort=audit_pair_result[0].effort-audit_pair_result[1].effort;
 std::cout<<std::setprecision(10)<<"{\"player\":"<<first.player<<",\"t0\":"<<first.now<<",\"t1\":"<<next.now<<",\"now\":"<<immediate<<",\"predicted\":"<<pred_gross-pred_effort<<",\"actual\":"<<actual<<",\"predicted_effort\":"<<pred_effort<<",\"actual_effort\":"<<actual_effort<<",\"own_position_error\":"<<pe<<",\"own_speed_vector_error\":"<<ve<<"}\n";
}
