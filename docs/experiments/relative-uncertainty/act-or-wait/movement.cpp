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
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};std::vector<AuditSnapshot> snap;std::vector<Pick> eligible;
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)) {
  int i=snap.size();snap.push_back(s);evaluate(s,false);
  const AuditChoice* q=nullptr;for(const auto& c:audit_choices)if(c.purpose==3){q=&c;break;}if(!q||q->current<0)continue;
  const Option* cur=nullptr,*like=nullptr;for(int j=0;j<q->n;j++){if(int(q->slots[j])==q->current)cur=&q->o[j];if(int(q->slots[j])==q->liked)like=&q->o[j];}
  if(!cur||!like||cur==like||cur->kind!=Kind::go||like->kind!=Kind::go||like->worth<=cur->worth)continue;
  eligible.push_back({i,s.player,*like,*cur,q->chosen,q->current,q->liked,q->accumulated,q->sure,q->natural});
 }
 if(eligible.empty())return 0;
 auto k=*std::min_element(eligible.begin(),eligible.end(),[&](const Pick& a,const Pick& b){return std::fabs(snap[a.i].now-1.75f)<std::fabs(snap[b.i].now-1.75f);});
 s=snap[k.i];audit_pair[0]=k.a;audit_pair[1]=k.b;
 auto selected=evaluate(s,false);
 float dt=selected.think_at-s.now;
 std::cout<<std::setprecision(10)<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"idx\":"<<k.i<<",\"holder\":"<<s.holder<<",\"perceived_holder\":"<<selected.holder<<",\"perceived_side\":"<<selected.side_on_ball<<",\"old_switch\":"<<(k.chosen!=k.current)<<",\"doubt\":"<<k.doubt<<",\"sure\":"<<k.sure<<",\"spread\":"<<k.spread<<",\"scheduled\":"<<dt<<",\"recorded\":";opt(s.after.doing);std::cout<<",\"eval_selected\":";opt(selected.doing);
 std::cout<<",\"nominal\":";pair(s,false,dt);
 std::cout<<",\"truth\":";pair(s,true,dt);
 std::cout<<",\"zero\":";pair(s,false,0);
 int next=-1;for(int j=k.i+1;j<int(snap.size());j++)if(snap[j].player==s.player){next=j;break;}
 if(next>=0){
  const auto& n=snap[next];auto after=evaluate(n,false);
  std::cout<<",\"next_time\":"<<n.now<<",\"next_holder\":"<<n.holder<<",\"next_perceived_holder\":"<<after.holder<<",\"next_perceived_side\":"<<after.side_on_ball<<",\"next_news\":"<<audit_news<<",\"next_recorded\":";opt(n.after.doing);std::cout<<",\"next_eval_selected\":";opt(after.doing);
  std::cout<<",\"next_nominal\":";pair(n,false,-1);
  std::cout<<",\"next_truth\":";pair(n,true,-1);
 }
 std::cout<<"}\n";
}
