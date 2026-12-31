    // Evidence only, after original chooser; recompute existing components in disposable copy.
    if (notes && (s.me==5 || s.me==6) && !coming) {
        std::fill(cdm_data,cdm_data+2048,0);
        cdm_data[0]=k; cdm_data[1]=now; cdm_data[2]=fresh; cdm_data[3]=hurry;
        cdm_data[4]=on_him; cdm_data[5]=tackled; cdm_data[6]=as_it_is; cdm_data[7]=hopes;
        for(int i=0;i<k;++i) if(slots[i]<Moment::CARRY && o[i].who>=0 && o[i].who!=s.me) {
            const int w=slots[i], j=o[i].who;
            float *v=cdm_data+32+i*24;v[0]=1;v[1]=chance[w];v[2]=good[w];v[3]=harm[w];
            const float turn=a.round_to(a.tx[w],a.ty[w]), free=turn>0?keeps(turn):1;
            v[4]=free;v[5]=then(a.there[w], j, a.tx[w],a.ty[w],a.s.vx[j]*.5f,a.s.vy[j]*.5f);
            v[6]=cut_out(w);v[7]=free*(chance[w]*v[5]-(1-chance[w])*v[6])-(1-free)*tackled;
            v[8]=a.there[w];v[9]=turn;v[10]=a.loft[w];
        }
    }
