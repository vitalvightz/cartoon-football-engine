#include "sight.hpp"
#include "guess.hpp"
#include <algorithm>

namespace mind {
constexpr float KICK = 14, KEPT = 1.8f;     // m/s a kick gives the ball, and s a man keeps it (practice/real.py): why a ball at someone's feet can't be left unwatched for long, and one that is on its way can

float doubt_after(const Seen& w, float t, float q) {
    float c = carries(t), f = 1-c/KEEPS; return w.doubt+2*w.both*c+w.doubt_v*c*c+q*KEEPS*KEEPS*std::max(0.f, t-2*c+.5f*KEEPS*(1-f*f));
}
void drift(Seen& w, float t, float q) {
    float c = carries(t), f = 1-c/KEEPS; w.doubt = doubt_after(w, t, q); w.both = (w.both+w.doubt_v*c)*f+.5f*q*c*c; w.doubt_v = w.doubt_v*f*f+.5f*q*KEEPS*(1-f*f);
    w.x += w.vx*c; w.y += w.vy*c; w.vx *= f; w.vy *= f; w.at += t;
}
void take_place(Seen& w, float x, float y, float variance) {
    const float k = w.doubt/(w.doubt+variance), kv = w.both/(w.doubt+variance), dx = x-w.x, dy = y-w.y;
    w.x += k*dx; w.y += k*dy; w.vx += kv*dx; w.vy += kv*dy; w.doubt_v -= kv*w.both; w.doubt *= 1-k; w.both *= 1-k;
}
void take_in(Seen& w, float x, float y, float vx, float vy, float misread, float misread_v) {
    take_place(w, x, y, misread);
    const float k = w.both/(w.doubt_v+misread_v), kv = w.doubt_v/(w.doubt_v+misread_v), dx = vx-w.vx, dy = vy-w.vy;
    w.x += k*dx; w.y += k*dy; w.vx += kv*dx; w.vy += kv*dy; w.doubt -= k*w.both; w.both *= 1-kv; w.doubt_v *= 1-kv;
}
float ball_doubt(const Picture& p, float now) {
    float t = clamp(now-p.ball_seen, 0, 3), t3 = t*t*t; return p.ball_doubt+(now < p.ball_met ? GOES : KICK*KICK/(6*KEPT))*t3;
}
// Attention comes and goes by itself, over some 10 s (sources: the document). How much of it he loses when it goes is his concentration, and twice as much once he is worn out, for tired is about .2 then.
constexpr float COMES_AND_GOES = 10, WANDERS = .6f, WORN = 5;      // s; share lost at an ordinary low ebb by a man who can't concentrate at all, and how much more of it for each bit of tired (estimates)
float wandered(const Self& s, float adrift) { return std::min(.9f, WANDERS*std::max(0.f, adrift)*(1-s.rated.concentration)*(1+WORN*s.tired)); }
float takes_in(const Self& s, float pressed, float adrift) {
    const Ratings& r = s.rated; return W.takes_in*(.6f+.8f*r.vision)*(1-.5f*pressed*(1-r.composure))*(1-wandered(s, adrift))*(s.can_touch ? 1-.5f*(1-r.dribbling) : 1);
}
constexpr float AWAY = .4f;                 // s: how long a glance takes his eyes off everything else (.40 s, Aksum et al. 2021)

void drifts_off(Mind& m, float luck) { constexpr float still = 1-LOOK/COMES_AND_GOES; m.adrift = still*m.adrift+std::sqrt(1-still*still)*luck; }
void watch(Mind& m, const Self& s, const float* x, const float* y, const float* doubt, float now) {
    if (now < m.look_until) return;
    // Everything he could look at, the ball last. drawn: how much of what he doesn't know about it matters.
    float at[ALL+1], d[ALL+1], sd[ALL+1], counts[ALL+1], unsure[ALL+1]; int n = 0, who[ALL+1];
    auto add = [&](int j, float px, float py, float doubts, float matters) {
        float dx = px-s.x, dy = py-s.y; who[n] = j; at[n] = std::atan2(dy, dx); d[n] = std::max(.5f, std::hypot(dx, dy)); unsure[n] = doubts; sd[n] = std::sqrt(doubts); counts[n++] = matters;
    };
    for (int j = 0; j < ALL; j++) if (j != s.me && m.sees.playing[j]) { const Seen& w = m.sees.who[j]; add(j, x[j], y[j], doubt[j]+2*AWAY*std::max(0.f, w.both)+AWAY*AWAY*w.doubt_v, m.matters[j]); }      // how unsure he will be of it by the end of a glance, if it is not at that: what he would be missing
    add(ALL, m.sees.ball_x, m.sees.ball_y, ball_doubt(m.sees, now+AWAY), m.matters[ALL]);
    float most = -1; int best = n-1;
    for (int g = 0; g < n; g++) {
        float turn = std::remainder(at[g]-s.facing, 6.2831853f); turn = s.facing+clamp(turn, -TURNS, TURNS); float swing = std::fabs(std::remainder(turn-s.gaze, 6.2831853f))/EYES;
        float still = std::max(.1f, (AWAY-swing)/FIXES), gains = 0;         // what is left of the glance once his eyes have got there: while they swing he takes in next to nothing
        for (int k = 0; k < n; k++) {
            float off = std::fabs(at[k]-turn); off = off > 6.2831853f ? off-6.2831853f : off; off = off > 3.1415927f ? 6.2831853f-off : off;
            float wrong = misread(d[k], off)/still; gains += off < FIELD ? counts[k]*(sd[k]-std::sqrt(unsure[k]*wrong/(unsure[k]+wrong+1e-9f))) : 0;
        }
        gains -= counts[g]*sd[g]*std::exp(-(now-m.sees.missed[who[g]]));     // he has just looked there and couldn't see him
        if (gains > most) most = gains, best = g;
    }
    m.looks_at = who[best]; m.look_x = who[best] < ALL ? x[who[best]] : m.sees.ball_x; m.look_y = who[best] < ALL ? y[who[best]] : m.sees.ball_y; m.look_until = now+.19f;
}
}
