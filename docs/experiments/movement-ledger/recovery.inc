            // Opening audit only. Evaluate the same slot using the run_on
            // continuation used by the keeper, and inspect the actual routes.
            if (x<35 && coverage[0]) {
                const auto& jobs=*coverage[0];
                const auto& picture=im.at[1][0];
                const float t=picture.s.since;
                for (int k : {3,4}) {
                    const float dx=jobs.x[k]-s.x,dy=jobs.y[k]-s.y,d=std::hypot(dx,dy);
                    float speed=(dx*s.vx+dy*s.vy)/d, travel=0;
                    for(int j=0;j<3;j++) run_on(t/3,s.legs,s.legs.top,speed,travel);
                    float arrival=soon(s.x,s.y,s.vx,s.vy,jobs.x[k],jobs.y[k],s.legs.top,s.legs.accel);
                    std::fprintf(stderr,"reach slot %d event %.4f direct %.4f need %.4f run %.4f nominal floor %.4f\n",
                        k,t,arrival,d,travel,std::sqrt(jobs.unavoidable[k]));
                }
                Moment view=picture;
                float px,py,pv;
                way.at(s,0,t,px,py,pv);
                view.move(SIDE+s.me,LONG-px,WIDE-py,-way.ux*pv,-way.uy*pv);
                float value=view.worth();
                for (int k=0;k<Moment::WAYS;k++) {
                    auto r=view.protection(s.me,k);
                    if(r.relevant && (r.screen>0 || k==Moment::HERE))
                        std::fprintf(stderr,"route %d screen %.5f stop %.5f delay %.5f arrival %.4f\n",k,r.screen,r.stop,r.delay,r.arrival);
                }
                std::fprintf(stderr,"reach worth before %.9f after %.9f\n", value,view.worth());
            }
