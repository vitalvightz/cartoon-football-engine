// Seeing. The only place where the real pitch turns into what one player believes; mind/ never gets past his Picture.
#include "world.hpp"

namespace pitch {
using namespace mind;
constexpr double FIELD = 100*M_PI/180, NECK = 70*M_PI/180;       // each side (movement/traits.py)

void World::look(int i) {
    Man& me = men[i]; Mind& m = minds[i]; Picture& p = m.sees; bool away = i >= SIDE; int k = i%SIDE;
    // He looks with his head, as far round as his neck goes. What he takes in happened a moment ago: that is his reaction time.
    double lx = away ? LONG-m.look_x : m.look_x, ly = away ? WIDE-m.look_y : m.look_y;
    double head = std::remainder(std::atan2(ly-me.y, lx-me.x)-me.facing, 2*M_PI);
    me.gaze = me.facing+std::clamp(head, -NECK, NECK);
    const Past& then = past[(now_tick-int(std::min(me.reaction, 1.9)/TICK)/PAST_EVERY*PAST_EVERY+PASTS*PAST_EVERY*1000)/PAST_EVERY%PASTS];
    const Past& last = past[now_tick/PAST_EVERY%PASTS]; double sharp = who(i).vision, at = std::max(0., then.t);
    auto flip = [&](double& x, double& y, double& vx, double& vy) { if (away) { x = LONG-x; y = WIDE-y; vx = -vx; vy = -vy; } };
    auto seen = [&](double x, double y, double& off) { off = std::fabs(std::remainder(std::atan2(y-me.y, x-me.x)-me.gaze, 2*M_PI)); return off < FIELD || std::hypot(x-me.x, y-me.y) < 1.5; };
    for (int j = 0; j < ALL; j++) {
        int slot = (away ? (j+SIDE)%ALL : j); if (j == i) continue;
        const Man& him = then.men[j]; double off, x = him.x, y = him.y, vx = him.vx, vy = him.vy, d = std::hypot(x-me.x, y-me.y);
        if (!on.sees_all) {
            if (!seen(x, y, off)) continue;
            // Straight ahead he takes in everyone; out to the side, somebody now and then.
            double notice = off < .5 ? 1 : 1-.85*(off-.5)/(FIELD-.5); if (d > 3 && luck.unit() > notice) continue;
            double blur = d*(.008+.03*(1-sharp))*(1+2*off/FIELD);       // estimate: 1 m at 40 m for a poor one
            x += blur*luck.normal(); y += blur*luck.normal(); vx += .5*blur*luck.normal(); vy += .5*blur*luck.normal();
        }
        flip(x, y, vx, vy); p.who[slot] = {float(x), float(y), float(vx), float(vy), float(at)};
    }
    bool his = holder == i; const Past& b = his ? last : then; double off, x = b.ball.x, y = b.ball.y, vx = b.ball.vx, vy = b.ball.vy, d = std::hypot(x-me.x, y-me.y);
    if (his || on.sees_all || seen(x, y, off)) {
        if (!his && !on.sees_all) { double blur = d*(.004+.012*(1-sharp)); x += blur*luck.normal(); y += blur*luck.normal(); vx *= 1+.05*(1-sharp)*luck.normal(); vy *= 1+.05*(1-sharp)*luck.normal(); }
        flip(x, y, vx, vy);
        p.ball_x = x; p.ball_y = y; p.ball_z = b.ball.z; p.ball_vx = vx; p.ball_vy = vy; p.ball_vz = b.ball.vz; p.ball_at = his ? b.t : at;
        if (b.hits != heard_hits[i]) { p.ball_new = true; heard_hits[i] = b.hits; }
    }
    auto slot = [&](int j) { return j == NOBODY ? NOBODY : away ? (j+SIDE)%ALL : j; };
    p.in_hands = slot(then.in_hands); p.taker = slot(then.taker); p.restart = then.taker == NOBODY ? 0 : then.taker/SIDE == i/SIDE ? 1 : 2;
    if (last.taker == i) p.restart = 1, p.taker = k;
    if (last.in_hands == i) p.in_hands = k;
}
}
