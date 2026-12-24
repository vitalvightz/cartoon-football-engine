// Seeing. The only place where the real pitch turns into what one player believes; mind/ never gets past his Picture.
#include "world.hpp"
#include "mind/sight.hpp"

namespace pitch {
using namespace mind;
constexpr double BODY = .25;                                     // m: half as wide as a man is to look at

void World::look(int i) {
    Man& me = men[i]; Mind& m = minds[i]; Picture& p = m.sees; bool away = i >= SIDE; int k = i%SIDE; const Self self = feels(i);
    // Eyes and head swing towards what he wants to see, as far round as they go, and take next to nothing in on the way. What he sees happened a moment ago: that is his reaction time.
    double lx = away ? LONG-m.look_x : m.look_x, ly = away ? WIDE-m.look_y : m.look_y, turn = std::clamp(std::remainder(std::atan2(ly-me.y, lx-me.x)-me.facing, 2*M_PI), -double(TURNS), double(TURNS));
    double swing = std::remainder(me.facing+turn-me.gaze, 2*M_PI), most = EYES*LOOK; me.gaze += std::clamp(swing, -most, most); double still = std::max(.1, 1-std::fabs(swing)/most);
    const Past& then = past[(now_tick-int(std::min(me.reaction, 1.9)/TICK)/PAST_EVERY*PAST_EVERY+PASTS*PAST_EVERY*1000)/PAST_EVERY%PASTS];
    const Past& last = past[now_tick/PAST_EVERY%PASTS]; double at = std::max(0., then.t);
    auto flip = [&](double& x, double& y, double& vx, double& vy) { if (away) { x = LONG-x; y = WIDE-y; vx = -vx; vy = -vy; } };
    // Everything there is to see from where he stands, the ball last: which way it is, how far, and how much of it shows past the bodies in front of it.
    double way[ALL+1], d[ALL+1], off[ALL+1], shows[ALL+1]; int slots[ALL];
    for (int j = 0; j <= ALL; j++) {
        if (j < ALL) { slots[j] = away ? (j+SIDE)%ALL : j; p.playing[slots[j]] = then.playing[j] || j == i; if (j == i || !then.playing[j]) { d[j] = -1; continue; } }     // the whole ground knows who is on
        double dx = (j < ALL ? then.men[j].x : then.ball.x)-me.x, dy = (j < ALL ? then.men[j].y : then.ball.y)-me.y; way[j] = std::atan2(dy, dx); d[j] = std::max(.3, std::hypot(dx, dy)); off[j] = std::fabs(std::remainder(way[j]-me.gaze, 2*M_PI)); shows[j] = 1;
    }
    if (!on.sees_all) for (int j = 0; j <= ALL; j++) if (d[j] > 0) for (int b = 0; b < ALL; b++) if (d[b] > 0 && d[b] < d[j]-.3 && b != j) {
        double apart = std::fabs(way[b]-way[j]); if (apart > .6 && apart < 5.6) continue; apart = std::fabs(std::remainder(apart, 2*M_PI));
        double wide = (j < ALL ? BODY : .11)/d[j], covers = BODY/d[b]; if (apart >= wide+covers || (j == ALL && then.ball.z > 1.6)) continue;
        shows[j] *= 1-std::min(2*wide, std::min(wide, covers-apart)+wide)/(2*wide);
    }
    if (d[ALL] < 40) shows[ALL] = std::max(shows[ALL], .2);         // a ball shows between legs now and then (estimate)
    // He can only follow so much at once. What he has goes to what is in view in proportion to how much it matters to him and how unsure he is of it, so the more there is going on the less he gets of each.
    double drawn[ALL+1], all = 1e-9, close = 99;
    for (int j = 0; j < ALL; j++) if (d[j] > 0) {
        int s = slots[j]; if (s >= SIDE) close = std::min(close, d[j]); bool in = (off[j] < FIELD || d[j] < 1.5) && shows[j] > .15; Seen& w = p.who[s];
        drift(w, std::max(0.f, float(at)-w.at), wanders(far(w.x, w.y, p.ball_x, p.ball_y))); drawn[j] = in ? m.matters[s]*std::sqrt(w.doubt) : 0; all += drawn[j];
        p.sight[s] = off[j] >= FIELD && d[j] >= 1.5 ? OUT_OF_VIEW : in ? NOT_TAKEN_IN : HIDDEN;
    }
    bool his = holder == i, ball_in = !his && (off[ALL] < FIELD || d[ALL] < 1.5) && shows[ALL] > .15; double unsure = ball_doubt(p, float(at)); drawn[ALL] = ball_in ? m.matters[ALL]*std::sqrt(unsure) : 0; all += drawn[ALL];
    p.pressed = std::clamp(1-close/5, 0., 1.); const double can = takes_in(self, p.pressed, m.adrift)/all, ease = 1/still;          // the time it takes to take something in is part of his reaction time
    auto reading = [&](int j, float& along, float& across) { double spare = 1/(can*drawn[j]+1e-9), worse = ease*(1+spare)/(shows[j]*shows[j]); float wrong = misread(d[j], off[j], along, across)*worse; along *= std::sqrt(worse); across *= std::sqrt(worse); return wrong+1e-4f; };
    float ball_along, ball_across, ball_wrong = reading(ALL, ball_along, ball_across); const double ball_n[2] = {luck.normal(), luck.normal()};
    for (int j = 0; j < ALL; j++) {
        if (d[j] < 0) continue;
        const Man& him = then.men[j]; double x = him.x, y = him.y, vx = him.vx, vy = him.vy; Seen& w = p.who[slots[j]];
        if (on.sees_all) { flip(x, y, vx, vy); w = {float(x), float(y), float(vx), float(vy), float(at), .01f, 0, .01f}; p.clear[slots[j]] = at; p.sight[slots[j]] = TAKEN_IN; continue; }
        if (!drawn[j]) { if (off[j] < .35 && std::fabs(swing) < most) p.missed[slots[j]] = now; continue; }
        float along, across, wrong = reading(j, along, across); if (wrong > 20*w.doubt) continue;       // tells him nothing
        // Two things side by side are misjudged together, so he can tell who the ball is with from further off than he can tell just where they are.
        double same = std::exp(-std::fabs(std::remainder(way[j]-way[ALL], 2*M_PI))/.175)*(ball_in ? 1 : 0), own = std::sqrt(1-same*same), a = along*(same*ball_n[0]+own*luck.normal()), b = across*(same*ball_n[1]+own*luck.normal()), c = std::cos(way[j]), n = std::sin(way[j]);
        // Speed is seen for itself, about as well anywhere in view (to 6%, McKee & Nakayama 1983).
        float speed = std::hypot(vx-me.vx, vy-me.vy), wrong_v = .0036f*speed*speed*wrong/misread(d[j], off[j])+.5f*wrong; double sv = std::sqrt(wrong_v);
        x += a*c-b*n; y += a*n+b*c; vx += sv*luck.normal(); vy += sv*luck.normal(); flip(x, y, vx, vy);
        float gap = (x-w.x)*(x-w.x)+(y-w.y)*(y-w.y); if (gap > 9*2*(w.doubt+wrong)) { w.doubt += gap; if (gap > 4 && m.matters[slots[j]] > .5f) p.surprised = true; }       // not where he could have been: he drops what he thought he knew
        take_in(w, x, y, vx, vy, wrong, wrong_v); if (wrong < 2.25f) p.sight[slots[j]] = TAKEN_IN, p.clear[slots[j]] = at;
    }
    if (!his && !ball_in && off[ALL] >= 0) { double bx = away ? LONG-p.ball_x : p.ball_x, by = away ? WIDE-p.ball_y : p.ball_y; if (std::fabs(std::remainder(std::atan2(by-me.y, bx-me.x)-me.gaze, 2*M_PI)) < .35) p.missed[ALL] = now; }      // it isn't where he looked for it
    const Past& b = his ? last : then; double x = b.ball.x, y = b.ball.y, vx = b.ball.vx, vy = b.ball.vy; p.sight[ALL] = his || on.sees_all ? TAKEN_IN : ball_in ? NOT_TAKEN_IN : off[ALL] < FIELD ? HIDDEN : OUT_OF_VIEW;
    if (his || on.sees_all || ball_in && ball_wrong < 20*unsure) {
        bool hit = b.hits != heard_hits[i]; float k_ = 1;
        if (!his && !on.sees_all) {
            double c = std::cos(way[ALL]), n = std::sin(way[ALL]); x += ball_along*ball_n[0]*c-ball_across*ball_n[1]*n; y += ball_along*ball_n[0]*n+ball_across*ball_n[1]*c; double poor = std::sqrt(ball_wrong/misread(d[ALL], off[ALL])), fast = 1+.06*poor*luck.normal(), aside = .02*poor*luck.normal(), was = vx; vx = fast*(vx-aside*vy); vy = fast*(vy+aside*was);
            flip(x, y, vx, vy); float ago = at-p.ball_at, gap = std::pow(x-p.ball_x-p.ball_vx*ago, 2)+std::pow(y-p.ball_y-p.ball_vy*ago, 2); flip(x, y, vx, vy);
            if (hit || gap > 9*2*(unsure+ball_wrong)) unsure += 25+gap; k_ = unsure/(unsure+ball_wrong);        // it was struck: what he expected of it no longer holds
        }
        flip(x, y, vx, vy); double ago = (his ? b.t : at)-p.ball_at; auto mix = [&](float had, double sees) { return float(had+k_*(sees-had)); };
        p.ball_x = mix(p.ball_x+p.ball_vx*ago, x); p.ball_y = mix(p.ball_y+p.ball_vy*ago, y); p.ball_vx = mix(p.ball_vx, vx); p.ball_vy = mix(p.ball_vy, vy); p.ball_z = b.ball.z; p.ball_vz = b.ball.vz; p.ball_at = p.ball_seen = his ? b.t : at;
        p.ball_doubt = his || on.sees_all ? .01f : unsure*(1-k_); if (ball_wrong < 2.25f) p.sight[ALL] = TAKEN_IN;
        if (hit) { p.ball_new = true; heard_hits[i] = b.hits; p.ball_rolls_at = b.ball.z < .3 && !b.ball.vz ? std::hypot(p.ball_vx, p.ball_vy)*5/7 : 0; }
        // Shaping to pass: hips, eyes and the leg going back give away about where it is going before it goes, better to a good reader.
        else if (!his && then.shapes_at > 0 && then.shapes_at != read[i] && now-then.shapes_at < 1) {
            double ax = then.aim_x, ay = then.aim_y, none = 0; flip(ax, ay, none, none); double far = std::hypot(ax-x, ay-y), dir = std::atan2(ay-y, ax-x)+(.06+.3*(1-who(i).anticipation))*luck.normal(), v = 9.5+.35*far;
            read[i] = then.shapes_at; p.ball_new = true; p.ball_vx = v*std::cos(dir); p.ball_vy = v*std::sin(dir); p.ball_vz = 0; p.ball_rolls_at = v*5/7; p.ball_at = at+.1;
        }
    }
    auto slot = [&](int j) { return j == NOBODY ? NOBODY : away ? (j+SIDE)%ALL : j; };
    p.in_hands = slot(then.in_hands); p.taker = slot(then.taker); p.restart = then.taker == NOBODY ? 0 : then.taker/SIDE == i/SIDE ? 1 : 2;
    if (last.taker == i) p.restart = 1, p.taker = k;
    if (last.in_hands == i) p.in_hands = k;
}
}
