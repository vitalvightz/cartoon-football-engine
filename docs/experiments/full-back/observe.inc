    // Offline only: inspect existing calculations after the original choice.
    // No new option enters choose(), no value is changed, all scenes copied.
    if (notes && (s.me==1 || s.me==4) && !loose && m.holder>=0) {
        std::fill(fb_data,fb_data+2048,0);
        fb_data[0]=k;fb_data[1]=now;fb_data[2]=m.place_x;fb_data[3]=m.place_y;
        fb_data[4]=back;fb_data[5]=if_lost?if_lost->mine_x:-1;fb_data[6]=if_lost?if_lost->mine_y:-1;
        fb_data[7]=std::sqrt(places.near[s.me]);fb_data[8]=if_lost?std::sqrt(if_lost->near[s.me]):-1;fb_data[9]=p_without;
        const int side=mine?0:1;const int first=mine?s.me:(s.me==1?10:8), second=mine?(s.me==1?8:10):9;
        auto route=[&](Moment& a,int j,float* v) {
            float chance[Moment::WAYS],good[Moment::WAYS],harm[Moment::WAYS];a.weigh(chance,good,harm);
            float best=-1; int at=-1;for(int w=j*Moment::EACH;w<j*Moment::EACH+2;++w)if(a.on[w]){
                float q=chance[w]*good[w]-(1-chance[w])*harm[w];if(q>best)best=q,at=w;
            }
            if(at>=0){v[0]=chance[at];v[1]=best;v[2]=chance[at]*good[at];}
            else v[0]=v[1]=v[2]=-1;
        };
        Imagined original=im;
        route(original.at[side][0],first,fb_data+10);route(original.at[side][0],second,fb_data+13);
        fb_data[16]=shot(original.at[side][0].s,original.at[side][0].s.ball_x,original.at[side][0].s.ball_y,.75f,original.at[side][0].hurried());
        fb_data[17]=original.at[side][0].hurried();fb_data[18]=future_weight;
        for(int i=0;i<k;++i) if(o[i].kind==Kind::go) {
            float *v=fb_data+32+i*24;v[0]=1;
            const Way way(s,o[i].x,o[i].y,o[i].pace);
            v[1]=way.x[1];v[2]=way.y[1];
            float save[2]={held[0],held[1]};
            std::optional<Moment> next;if(successor)next.emplace(*successor);
            v[3]=imagine(original,s,way,p_without,nullptr,held,next?&*next:nullptr,future_weight);
            const Option recomputed=weigh(o[i].kind,o[i].x,o[i].y,o[i].pace,v[3]);v[4]=recomputed.worth;v[5]=recomputed.price;
            auto personal=[&](const Places& p,float x,float y) {const float off=far(x,y,p.mine_x,p.mine_y);return W.own*(std::sqrt(1+off*off/(GUARDS*GUARDS))-1);};
            for(int h=0;h<2;++h) {
                const float x=way.x[h],y=way.y[h],a=personal(places,x,y);
                const float b=if_lost?a+back*(personal(*if_lost,x,y)-a):a;
                v[6]+=.5f*(1-held[h])*W.leaving*ORDINARY_ATTACK*strict*b;
                v[7+h]=held[h];
            }
            v[9]=v[5]-v[6];
            v[10]=imagine(original,s,way,p_without,nullptr,nullptr,nullptr,0);
            held[0]=save[0];held[1]=save[1];
            Moment late=im.at[side][1];
            if(mine)late.move(s.me,way.x[1],way.y[1],way.ux*way.v[1],way.uy*way.v[1]); // marginal route, without extra marker reaction; full gain above includes it.
            else late.move(SIDE+s.me,LONG-way.x[1],WIDE-way.y[1],-way.ux*way.v[1],-way.uy*way.v[1]);
            route(late,first,v+11);route(late,second,v+14);
            v[17]=shot(late.s,late.s.ball_x,late.s.ball_y,.75f,late.hurried());v[18]=late.hurried();v[19]=late.worth();
        }
    }
