    // Read only. Score a direct press, screen and live tackle separately.
    if (s.me && m.holder >= SIDE && !m.sees.restart && m.sees.in_hands == NOBODY) {
        FILE* log=std::fopen(std::getenv("PRESSURE_LOG"),"a");
        for (int j=0;j<k;j++) if (slots[j]==press || slots[j]==screen || slots[j]==meet) {
            std::fprintf(log,"%u,%.6f,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d",m.seed,now,s.me,m.holder,s.x,s.y,s.vx,s.vy,m.sees.ball_x,m.sees.ball_y,m.place_x,m.place_y,spread,future_weight,slots[j]==press?1:slots[j]==screen?2:3);
            for (auto q : {o[j],best}) std::fprintf(log,",%d,%.4f,%.4f,%.5f,%.9f,%.9f,%.9f,%.9f",int(q.kind),q.x,q.y,q.pace,q.worth,q.gain,q.price,q.effort);
            std::fprintf(log,",%d\n",current>=0 && best.kind==o[current].kind && best.x==o[current].x && best.y==o[current].y);
        }
        std::fclose(log);
    }
