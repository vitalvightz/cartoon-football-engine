from pathlib import Path
import sys
d=Path(sys.argv[1])/'practice/mind'
# Share exact existing acceleration step rather than implementing a second path integration.
p=d/'think.cpp';s=p.read_text()
start=s.index('static inline void run_on(');end=s.index('\n}',start)+2
run=s[start:end].replace('static inline','inline',1)
s=s[:start]+s[end:];p.write_text(s)
p=d/'guess.hpp';s=p.read_text();pos=s.rfind('}');s=s[:pos]+'\n'+run+'\n'+s[pos:];p.write_text(s)
p=d/'worth.hpp';s=p.read_text()
s=s.replace('struct Undo;','''struct Undo;
struct Response { float x,y,vx,vy,t; };
// One conditional trajectory before the next action can be distinguished.
// Continuing observed motion is separate from possible early preparation.
struct CoverPath { float x,y,vx,vy; Point aim; bool prepare; Response at(float t) const; };''',1)
needle='''    bool on[WAYS];'''
s=s.replace(needle,'''    struct Cover {
        float stop[WAYS],room[WAYS],behind[WAYS],hold[WAYS],near;
    };
'''+needle,1)
needle='''    Protection protection(int defender, int way) const;'''
s=s.replace(needle,'''    CoverPath cover_path(int defender,int way,bool prepare) const;
    float cover_stop(int defender,int way,const CoverPath&);
    void cover(int defender,const CoverPath&,Cover&);
    void use_cover(int defender,const Cover&,Undo*);
'''+needle,1)
s=s.replace('void opponent(int i, int from, int to);','void opponent(int i, int from, int to, const Response* response=nullptr,const CoverPath* path=nullptr);',1)
s=s.replace('void open_ground(int i, int from, int to);','void open_ground(int i, int from, int to, float notice=NOTICE);',1)
p.write_text(s)
p=d/'worth.cpp';s=p.read_text().replace('#include "worth.hpp"','#include "worth.hpp"\n#include "sight.hpp"',1)
# Existing direct body-screen arithmetic; alternative path uses same physical
# trajectory at crossing, while continuing observed screen stays unchanged.
s=s.replace('static inline float pass_screen(const Moment& m, int i, int g, bool& under) {','static inline float pass_screen(const Moment& m, int i, int g, bool& under,const CoverPath* path=nullptr) {',1)
needle='''    const float aside = std::fabs((x+vx*t-m.s.ball_x)*uy-(y+vy*t-m.s.ball_y)*ux)/std::sqrt(d2);'''
rep='''    float px=x+vx*t,py=y+vy*t;
    if(path&&path->prepare&&t>0){const Response a=path->at(t);px=a.x;py=a.y;}
    const float aside = std::fabs((px-m.s.ball_x)*uy-(py-m.s.ball_y)*ux)/std::sqrt(d2);'''
assert needle in s;s=s.replace(needle,rep,1)
s=s.replace('void Moment::open_ground(int i, int from, int to) {','void Moment::open_ground(int i, int from, int to,float notice) {',1)
s=s.replace('likely(there[w]-NOTICE-room[i][w]);','likely(there[w]-notice-room[i][w]);',1)
s=s.replace('void Moment::opponent(int i, int from, int to) {','void Moment::opponent(int i, int from, int to,const Response* response,const CoverPath* path) {',1)
needle='''    const float sure = call(s.unsure[SIDE+i]), place = s.unsure[SIDE+i]/(RUNS*RUNS);'''
rep='''    const float ax=response?response->x:x,ay=response?response->y:y,avx=response?response->vx:vx,avy=response?response->vy:vy;
    const float elapsed=response?response->t:0,notice=response?0:NOTICE;
    auto arrival=[&](float a,float b){return elapsed+soon(ax,ay,avx,avy,a,b,ORDINARY.top,ORDINARY.accel);};
'''+needle
assert needle in s;s=s.replace(needle,rep,1)
s=s.replace('ro[w] = soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);','ro[w] = arrival(tx[w],ty[w]);',1)
s=s.replace('-NOTICE-ro[g/2*EACH+g%2]','-notice-ro[g/2*EACH+g%2]',1)
s=s.replace('when[q][g]-NOTICE-soon(x, y, vx, vy, px[q][g], py[q][g], ORDINARY.top, ORDINARY.accel)','when[q][g]-notice-arrival(px[q][g],py[q][g])',1)
s=s.replace('const float hit = pass_screen(*this, i, g, under);','const float hit = pass_screen(*this, i, g, under,path);',1)
s=s.replace('takes[w] : comes[w]-NOTICE','takes[w] : comes[w]-notice',1)
s=s.replace('for (int w = CARRY; w < GROUND && w < to; w++) st[w] = 1-.95f/(1+std::exp(-clamp((there[w]-NOTICE-ro[w])*sure*(1/UNSURE), -30, 30)));','for (int w = std::max(CARRY,from); w < GROUND && w < to; w++) st[w] = 1-.95f/(1+std::exp(-clamp((there[w]-notice-ro[w])*sure*(1/UNSURE), -30, 30)));',1)
s=s.replace('if (to == WAYS) open_ground(i, GROUND, WAYS);','if (to > GROUND) open_ground(i,std::max(GROUND,from),to,notice);',1)
needle='''        for (int w = from; w < to; w++) be[w] = spare(x, y, tx[w], ty[w], LONG, 1), ho[w] = in_front(x, y, vx, vy, tx[w], ty[w], LONG, there[w], sure);
        if (to > HERE && s.holder >= 0) ho[HERE] = in_front(x, y, vx, vy, s.ball_x+s.vx[s.holder]*MEETS, s.ball_y+s.vy[s.holder]*MEETS, LONG, IN_TIME-STEP_IN, sure);'''
rep='''        for(int w=from;w<to;w++){
            if(response){
                const float left=std::max(0.f,there[w]-elapsed);
                be[w]=w==HERE?spare(x,y,tx[w],ty[w],LONG,1):spare(ax,ay,tx[w],ty[w],LONG,1)+gets_back(left)-gets_back(there[w]);
                ho[w]=in_front(ax,ay,avx,avy,tx[w],ty[w],LONG,left,sure);
            }else be[w]=spare(x,y,tx[w],ty[w],LONG,1),ho[w]=in_front(x,y,vx,vy,tx[w],ty[w],LONG,there[w],sure);
        }
        if (from<=HERE && to>HERE && s.holder>=0) ho[HERE]=in_front(ax,ay,avx,avy,s.ball_x+s.vx[s.holder]*MEETS,s.ball_y+s.vy[s.holder]*MEETS,LONG,IN_TIME-STEP_IN-elapsed,sure);'''
assert needle in s;s=s.replace(needle,rep,1)
# Helper paths operate on exactly one defender, reusing all existing equations,
# then restore the current Moment. No new threat value.
pos=s.index('void Moment::meets(')
code=r'''
Response CoverPath::at(float t) const {
    if(!prepare){const float c=carries(t),f=std::exp(-t/KEEPS);return {clamp(x+vx*c,0,LONG),clamp(y+vy*c,0,WIDE),vx*f,vy*f,t};}
    const float d=far(x,y,aim.x,aim.y),ux=d>.5f?(aim.x-x)/d:0,uy=d>.5f?(aim.y-y)/d:0;
    float speed=vx*ux+vy*uy,on=0;for(int k=0;k<3;k++)run_on(t/3,ORDINARY,ORDINARY.top,speed,on);
    if(on>=d)on=d,speed=0;
    return {clamp(x+ux*on,0,LONG),clamp(y+uy*on,0,WIDE),ux*speed,uy*speed,t};
}
CoverPath Moment::cover_path(int i,int w,bool prepare) const {
    Point aim;float when;meets(i,w,aim,when);
    const int k=SIDE+i;
    return {s.x[k],s.y[k],s.vx[k],s.vy[k],aim,prepare};
}
void Moment::use_cover(int i,const Cover& a,Undo* undo){
    if(undo){for(float* p:{stops[i],room[i],behind[i],holds[i]})undo->keep(p,WAYS);undo->keep(near+i,1);}
    std::copy(a.stop,a.stop+WAYS,stops[i]);std::copy(a.room,a.room+WAYS,room[i]);std::copy(a.behind,a.behind+WAYS,behind[i]);std::copy(a.hold,a.hold+WAYS,holds[i]);near[i]=a.near;
}
float Moment::cover_stop(int i,int w,const CoverPath& path){
    const int j=w/EACH,from=j*EACH;
    float st[EACH],ro[EACH],be[EACH],ho[EACH];
    std::copy(stops[i]+from,stops[i]+from+EACH,st);std::copy(room[i]+from,room[i]+from+EACH,ro);
    std::copy(behind[i]+from,behind[i]+from+EACH,be);std::copy(holds[i]+from,holds[i]+from+EACH,ho);
    const Response a=path.at(.15f+round_to(s.x[j],s.y[j])+NOTICE);
    opponent(i,from,from+EACH,&a,&path);const float value=1-stops[i][w];
    std::copy(st,st+EACH,stops[i]+from);std::copy(ro,ro+EACH,room[i]+from);std::copy(be,be+EACH,behind[i]+from);std::copy(ho,ho+EACH,holds[i]+from);
    return value;
}
void Moment::cover(int i,const CoverPath& path,Cover& result){
    Cover old;
    auto read=[&](Cover& a){std::copy(stops[i],stops[i]+WAYS,a.stop);std::copy(room[i],room[i]+WAYS,a.room);std::copy(behind[i],behind[i]+WAYS,a.behind);std::copy(holds[i],holds[i]+WAYS,a.hold);a.near=near[i];};
    read(old);
    for(int j=0;j<SIDE;j++){const Response a=path.at(.15f+round_to(s.x[j],s.y[j])+NOTICE);opponent(i,j*EACH,(j+1)*EACH,&a,&path);}
    const Response now=path.at(NOTICE);opponent(i,CARRY,GROUND,&now,&path);
    for(int w=GROUND;w<WAYS;w++){const Response a=path.at(.3f+round_to(tx[w],ty[w])+NOTICE);opponent(i,w,w+1,&a,&path);}
    // Current shot pressure and screen remain tied to the observed body;
    // the generic future possession-loss term sees the conditional path.
    const float t=NOTICE+soon(now.x,now.y,now.vx,now.vy,s.ball_x,s.ball_y,ORDINARY.top,ORDINARY.accel);
    near[i]=1-1/(1+std::exp(t/.7f));
    read(result);use_cover(i,old,nullptr);
}
'''
s=s[:pos]+code+s[pos:];p.write_text(s)
p=d/'think.cpp';s=p.read_text()
needle='''struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; };'''
rep='''struct Help { int who=NOBODY;float weight=0;Moment::Cover continuing,preparing; };
struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; Help help[2]; };'''
assert needle in s;s=s.replace(needle,rep,1)
# Same route confidence formula as future-holder, public evidence only.
needle='''// How the next moments look if he does this. held:'''
rep=r'''
static float route_confidence(const Moment& b,int target,int* best_way=nullptr){
    float chance[Moment::WAYS],good[Moment::WAYS],harm[Moment::WAYS];b.weigh(chance,good,harm);
    float alternatives=0,best=0,other=shot(b.s,b.s.ball_x,b.s.ball_y,.75f,b.hurried(),nullptr);int found=NOBODY;
    for(int j=0;j<SIDE;j++){
        float value=0;for(int w=j*Moment::EACH;w<(j+1)*Moment::EACH;w++)if(b.on[w]){
            chance[w]*=is_there(b.s.unsure[j]);
            const float q=chance[w]*good[w]-(1-chance[w])*harm[w];
            value=std::max(value,q);if(q>best)best=q,found=w;
        }
        alternatives+=value;
    }
    for(int w=Moment::CARRY;w<Moment::GROUND;w++)if(b.on[w])other=std::max(other,chance[w]*good[w]-(1-chance[w])*harm[w]);
    if(best_way)*best_way=found;
    if(target==NOBODY)target=found;
    if(target==NOBODY||!b.on[target])return 0;
    const float q=chance[target]*good[target]-(1-chance[target])*harm[target];
    return q>0?q/(alternatives+other)*chance[target]*trust(.15f+b.there[target]):0;
}
static void possible_help(Imagined& im,const Self& s,float time,Notes* notes){
    if(!im.worth_it[1])return;
    Moment& late=im.at[1][1];if(late.s.safe||late.s.holder<0)return;
    int target=NOBODY;const float confidence=route_confidence(late,NOBODY,&target);
    if(target==NOBODY||confidence<=0)return;
    int who=NOBODY;float most=0;
    for(int i=1;i<SIDE;i++)if(i!=s.me&&late.s.x[SIDE+i]>-50){
        const CoverPath keep=late.cover_path(i,target,false),prep=late.cover_path(i,target,true);
        const float diff=late.cover_stop(i,target,prep)-late.cover_stop(i,target,keep);
        if(diff>most)most=diff,who=i;
    }
    if(who==NOBODY)return;
    for(int h=0;h<2;h++){
        Moment& b=im.at[1][h];if(b.s.safe||!b.on[target]||b.s.x[SIDE+who]<-50)continue;
        Help& a=im.help[h];a.who=who;a.weight=h?confidence:0;
        b.cover(who,b.cover_path(who,target,false),a.continuing);
        if(h)b.cover(who,b.cover_path(who,target,true),a.preparing);
        if(notes)std::fprintf(stderr,"HELP,%.5f,%d,%d,%d,%d,%.8f,%.8f\n",time,s.me,h,who,target,a.weight,most);
    }
}

'''+needle
assert needle in s;s=s.replace(needle,rep,1)
needle='''                const float value = b.worth();'''
rep='''                float value;
                Help& a=im.help[h];
                if(current&&a.who!=NOBODY){
                    b.use_cover(a.who,a.continuing,&undo);const float continuing=b.worth();value=continuing;
                    if(a.weight>0){b.use_cover(a.who,a.preparing,nullptr);const float alternate=b.worth();value+=a.weight*(alternate-continuing);}
                }else value=b.worth();'''
assert needle in s;s=s.replace(needle,rep,1)
# Only construct the one possible helper after normal conditional scenes exist.
needle='''    // Could it come to him? As near as playing it to him is to being the best thing the man on the ball could do.'''
s=s.replace(needle,'''    possible_help(im,s,now,notes);
'''+needle,1)
# go_in can newly create opponent scenes only when original defense scene was omitted;
# its copied helper remains absent in that situation. When existing same scene, helper valid.
p.write_text(s)
