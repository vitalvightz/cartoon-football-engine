// #139 decoy, then bring only the carrier and ball close to the same marker.
#include "mind/think.cpp"
#include <cassert>
#include <cstdio>
using namespace mind;
int main() {
    float pos[][2]={{5,34},{37,10},{37,26},{37,42},{37,58},{51,16},{60,30},{52,54},{64,36},{72,38},{72,58},
        {102,34},{82,10},{80,25},{80,42},{82,58},{68,17},{65,34},{68,54},{56,12},{55,44},{58,58}};
    for(int sign : {1,-1}) for(bool close : {false,true}) for(int follows : {0,1}) {
        Scene s{};
        for(int i=0;i<ALL;i++) s.x[i]=pos[i][0],s.y[i]=34+sign*(pos[i][1]-34);
        s.holder=6;
        if(close) s.x[6]=64, s.y[6]=34;
        s.ball_x=s.x[6]; s.ball_y=s.y[6];
        Self me{}; me.me=8; me.x=s.x[8]; me.y=s.y[8]; me.legs=ORDINARY;
        Way w(me,64,34+sign*10,1);
        Imagined im{}; im.worth_it[0]=true;
        for(auto& a:im.at[0]) a.imagine(s,Taste{1,0});
        Mind::Why why{};
        W.follows=follows;
        imagine(im,me,w,1,&why);
        assert(why.drew==17);
        Undo undo; Moment a; a.imagine(s,Taste{1,0});
        float free=a.rush[6];
        if(!follows) assert(why.alone==why.followed);
        a.move(8,w.x[1],w.y[1],w.ux*w.v[1],w.uy*w.v[1],&undo);
        float pull=(w.y[1]-me.y)*FOLLOWS*std::exp(-std::sqrt(5.f)/LETS_GO)*follows;
        a.move(17,65,34+pull*free,0,0,&undo);
        printf("%d %d %d free %.6f alone %.8f followed %.8f mates %.8f predicted-with-discount %.8f\n",
               sign,close,follows,free,why.alone,why.followed,why.mates,a.worth());
    }
}
