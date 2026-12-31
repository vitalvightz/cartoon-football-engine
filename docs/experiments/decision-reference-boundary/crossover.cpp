#include "mind/think.cpp"
#include "audit_capture.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <map>
#include <vector>
using namespace mind;using pitch::AuditSnapshot;
using NotesList=std::vector<AuditChoice>;
static NotesList run(const AuditSnapshot& s,int mode,bool actual=false){
 audit_mode=mode;covariance_on=mode==1||mode==2;audit_truth=actual;audit_choices.clear();
 for(int j=0;j<ALL;j++){int w=(j+(s.player>=SIDE?SIDE:0))%ALL;truth[j][0]=s.player>=SIDE?LONG-s.actual[w][0]:s.actual[w][0];truth[j][1]=s.player>=SIDE?WIDE-s.actual[w][1]:s.actual[w][1];truth[j][2]=s.player>=SIDE?-s.actual[w][2]:s.actual[w][2];truth[j][3]=s.player>=SIDE?-s.actual[w][3]:s.actual[w][3];}
 Mind copy=s.before;Shout shout;think(copy,s.self,s.team,s.now,shout,nullptr,s.explains);return audit_choices;
}
static const AuditChoice* get(const NotesList& a,int p){for(const auto& q:a)if(q.purpose==p)return &q;return nullptr;}
static const Option* opt(const AuditChoice& q,int slot){for(int j=0;j<q.n;j++)if(int(q.slots[j])==slot)return &q.o[j];return nullptr;}
static bool same(const Option* a,const Option* b){return a&&b&&a->kind==b->kind&&a->who==b->who&&far(a->x,a->y,b->x,b->y)<.5f&&(a->kind!=Kind::go||a->pace==b->pace);}
static bool picked(const AuditChoice* a,const AuditChoice* b){return a&&b&&a->chosen==b->chosen&&same(opt(*a,a->chosen),opt(*b,b->chosen));}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream in(argv[1],std::ios::binary);AuditSnapshot s{};std::cout<<std::setprecision(10);
 while(in.read(reinterpret_cast<char*>(&s),sizeof s)){
  for(auto& a:audit_scales)for(float& v:a)v=-1;
  auto old=run(s,0),fix=run(s,1);
  bool material=false;for(int p:{3,4,5}){auto a=get(old,p),b=get(fix,p);if(a&&b&&!picked(a,b))material=true;}
  NotesList hold_old,hold_new,actual;
  if(material){hold_old=run(s,2);hold_new=run(s,3);actual=run(s,1,true);}
  for(int p:{3,4,5}){
   auto a=get(old,p),b=get(fix,p);if(!a&&!b)continue;
   std::cout<<"{\"player\":"<<s.player<<",\"time\":"<<s.now<<",\"purpose\":"<<p<<",\"both\":"<<bool(a&&b);
   if(!a||!b){std::cout<<"}\n";continue;}
   bool menus=a->n==b->n, strict=menus; if(menus)for(int j=0;j<a->n;j++){auto v=opt(*b,a->slots[j]);menus&=v!=nullptr;strict&=same(&a->o[j],v);}
   bool change=!picked(a,b);
   std::cout<<",\"menu\":"<<menus<<",\"strict_menu\":"<<strict<<",\"changed\":"<<change<<",\"old_spread\":"<<a->natural<<",\"new_spread\":"<<b->natural<<",\"old_pick\":"<<a->chosen<<",\"new_pick\":"<<b->chosen;
   if(change){
    auto h=get(hold_old,p),n=get(hold_new,p),t=get(actual,p);
    bool restored=picked(a,h),recreated=picked(b,n);
    std::cout<<",\"restore_old\":"<<restored<<",\"recreate_new\":"<<recreated<<",\"same_liked\":"<<(a->liked==b->liked&&same(opt(*a,a->liked),opt(*b,b->liked)))<<",\"same_current\":"<<(a->current==b->current&&same(opt(*a,a->current),opt(*b,b->current)))<<",\"truth\":";
    const Option* av=nullptr,*bv=nullptr;if(t){av=opt(*t,a->chosen);bv=opt(*t,b->chosen);}
    if(same(av,opt(*a,a->chosen))&&same(bv,opt(*b,b->chosen)))std::cout<<bv->worth-av->worth;else std::cout<<"null";
    std::cout<<",\"raw_old\":"<<opt(*a,a->chosen)->worth<<",\"raw_new\":"<<opt(*b,b->chosen)->worth;
   }
   std::cout<<"}\n";
  }
 }
}
