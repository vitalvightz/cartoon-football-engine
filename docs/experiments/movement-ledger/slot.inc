        // Diagnostic for the opening CB2 choice. Print one evaluation per destination.
        if (s.me==2 && now<.1f && kind==Kind::go &&
            ((std::fabs(x-40.74957f)<.001f && pace==GEARS[1]) ||
             (std::fabs(x-30.65629f)<.001f && pace==GEARS[2]))) {
            static bool done[2]{};
            if (!done[x<35]) {
                done[x<35]=true;
                for (int h=0; h<2; ++h) {
                    auto split=[&](const Places& j,float px,float py,float weight,int branch,float t) {
                        if (!weight) return;
                        const float unit=.5f*W.leaving*ORDINARY_ATTACK*strict*weight;
                        for (int k=0;k<j.n;++k) {
                            float a=k?j.x[k]:j.mine_x, b=k?j.y[k]:j.mine_y;
                            float g=k<SIDE?GUARDS:MINDS;
                            auto cost=[&](float xx,float yy) {
                                float dx=xx-a,dy=yy-b,d=dx*dx+dy*dy;
                                if(k)d=std::min(d,j.near[k]);
                                return (k?(1-W.own)*j.counts[k]:W.own)*(std::sqrt(1+d/(g*g))-1);
                            };
                            std::fprintf(stderr,"slot,%.4f,%d,%d,%.5f,%.5f,%.4f,%.4f,%d,%.4f,%.4f,%.4f,%.10f,%.10f\n",
                                x,h,branch,t,weight,px,py,k,a,b,k?std::sqrt(j.near[k]):0,unit*(cost(px,py)-cost(j.mine_x,j.mine_y)),q.price);
                        }
                    };
                    float p=coverage[h]?outcome.possession:1;
                    split(places,way.x[h],way.y[h],p*(if_lost?1-back:1),0,AHEAD[h]);
                    if(if_lost)split(*if_lost,way.x[h],way.y[h],p*back,1,AHEAD[h]);
                    if(coverage[h]) {
                        float x1,y1,v1,t=im.at[1][h].s.since;
                        way.at(s,h,t,x1,y1,v1);
                        float f=h&&after_pass?future_weight:0;
                        split(*coverage[h],x1,y1,(1-p-outcome.held[h])*(1-f),2,t);
                        if(f) {
                            t=successor->s.since;
                            way.at(s,h,t,x1,y1,v1);
                            split(*after_pass,x1,y1,(1-p-outcome.next_hold)*f,3,t);
                        }
                    }
                }
            }
        }
