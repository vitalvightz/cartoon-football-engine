    // Offline observer only. Called after decision; all counterfactual scenes
    // are copies, never compared by choose(), never executed.
    if (notes && s.me == 2 && m.holder == 20 && im.worth_it[1] && !loose) {
        std::fill(cb_data, cb_data+2048, 0);
        cb_data[0]=k; cb_data[1]=now;
        Moment launch; launch.imagine(moment(m,n,s.me,.15f,has,{m.sees.ball_x,m.sees.ball_y},.15f),im.taste[1]);
        float cc[Moment::WAYS], gg[Moment::WAYS], hh[Moment::WAYS]; launch.weigh(cc,gg,hh);
        int route=-1;float bestroute=-1;
        for(int w=10*Moment::EACH;w<10*Moment::EACH+2;++w) if(launch.on[w]) {
            float c=cc[w]*is_there(n.doubt[21]);float q=c*gg[w]-(1-c)*hh[w];
            if(q>bestroute) route=w,bestroute=q;
        }
        cb_data[2]=route;cb_data[3]=bestroute;
        cb_data[4]=shot(launch.s,launch.s.ball_x,launch.s.ball_y,.75f,launch.hurried());
        cb_data[5]=n.vx[0];cb_data[6]=n.vy[0];
        std::optional<Moment> next;
        if(route>=0){
            float arrives=.15f+launch.there[route];cb_data[7]=arrives;cb_data[8]=cc[route]*is_there(n.doubt[21]); cb_data[9]=gg[route]; cb_data[10]=hh[route];
            cb_data[11]=LONG-launch.tx[route]; cb_data[12]=WIDE-launch.ty[route];
            if(arrives<=AHEAD[1] && bestroute>0){
                Scene at=moment(m,n,s.me,AHEAD[1],21,{cb_data[11],cb_data[12]},arrives);
                at.safe=false;at.vx[10]=launch.s.vx[10]*.5f;at.vy[10]=launch.s.vy[10]*.5f;
                next.emplace();next->imagine(at,im.taste[1]);
                cb_data[13]=shot(next->s,next->s.ball_x,next->s.ball_y,.75f,next->hurried());
            }
        }
        Imagined original=im, alternative=im;
        for(int h=0;h<2;++h){
            auto &a=alternative.at[1][h]; Scene z=a.s;
            // Preserve existing uncertainty and all other players; compare
            // observed keeper coasting with the default position only.
            float on=carries(AHEAD[h]);z.x[SIDE]=LONG-clamp(n.x[0]+n.vx[0]*on,0,LONG);z.y[SIDE]=WIDE-clamp(n.y[0]+n.vy[0]*on,0,WIDE);
            a.imagine(z,im.taste[1]);
            cb_data[14+4*h]=shot(original.at[1][h].s,z.ball_x,z.ball_y,.75f,original.at[1][h].hurried());
            cb_data[15+4*h]=shot(z,z.ball_x,z.ball_y,.75f,a.hurried());
            cb_data[16+4*h]=LONG-z.x[SIDE];cb_data[17+4*h]=WIDE-z.y[SIDE];
        }
        for(int i=0;i<k;++i) if(o[i].kind==Kind::go){
            float *v=cb_data+24+i*12;const Way way(s,o[i].x,o[i].y,o[i].pace);
            float hsave[2]={held[0],held[1]};
            v[0]=imagine(original,s,way,p_without,nullptr,held);v[1]=weigh(o[i].kind,o[i].x,o[i].y,o[i].pace,v[0]).worth;
            v[2]=imagine(alternative,s,way,p_without,nullptr,held);v[3]=weigh(o[i].kind,o[i].x,o[i].y,o[i].pace,v[2]).worth;
            held[0]=hsave[0];held[1]=hsave[1];
            Moment late=im.at[1][1];late.move(SIDE+s.me,LONG-way.x[1],WIDE-way.y[1],-way.ux*way.v[1],-way.uy*way.v[1]);
            v[4]=late.worth();v[5]=shot(late.s,late.s.ball_x,late.s.ball_y,.75f,late.hurried());
            if(next){Moment after=*next;after.move(SIDE+s.me,LONG-way.x[1],WIDE-way.y[1],-way.ux*way.v[1],-way.uy*way.v[1]);v[6]=after.worth();v[7]=shot(after.s,after.s.ball_x,after.s.ball_y,.75f,after.hurried());}
            v[8]=way.x[1];v[9]=way.y[1];
            if(route>=0){float chance[Moment::WAYS],good[Moment::WAYS],harm[Moment::WAYS];late.weigh(chance,good,harm);v[10]=chance[route];v[11]=chance[route]*good[route]-(1-chance[route])*harm[route];}
        }
    }
