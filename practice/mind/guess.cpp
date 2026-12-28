#include "guess.hpp"
#include <algorithm>

namespace mind {
static float rolls(float v, float t, float anticipation, float rolls_at, float* left = nullptr) {     // how far, and how fast it is then
    float gone = 0;
    if (v > rolls_at && rolls_at > 4) {     // it skids first: a good reader knows how much that takes off it
        float a = (6.2f+.0125f*v*v)*(.4f+.6f*anticipation), skid = std::min(t, (v-rolls_at)/a); gone = v*skid-.5f*a*skid*skid; v -= a*skid; t -= skid;
    }
    float a = slows(v, anticipation)*(1-.25f*clamp(t/3, 0, 1)), stops = v/a; if (t > stops) t = stops; if (left) *left = v-a*t; return gone+v*t-.5f*a*t*t;     // the air bites less as it slows
}
Point ball_ahead(const Picture& p, float t, float anticipation) {
    float v = std::sqrt(p.ball_vx*p.ball_vx+p.ball_vy*p.ball_vy); if (v < .05f) return {p.ball_x, p.ball_y};
    float air = lands_in(p), flying = t < air ? t : air, held = 1+AIR*v*flying, far = std::log(held)/AIR + (t > flying ? rolls(v/held*(flying > .1f ? .7f : 1), t-flying, anticipation, p.ball_rolls_at) : 0);    // .7: what a landing leaves it (estimate)
    return {p.ball_x+p.ball_vx/v*far, p.ball_y+p.ball_vy/v*far};
}
void carry_ball(Picture& p, float now, float anticipation) {
    float t = now-p.ball_at, v = std::sqrt(p.ball_vx*p.ball_vx+p.ball_vy*p.ball_vy); if (t <= 0) return;
    Point b = ball_ahead(p, t, anticipation); bool up = p.ball_z > .3f || p.ball_vz > 1; float left = v; if (!up && v > .05f) rolls(v, t, anticipation, p.ball_rolls_at, &left); if (up) left = v/(1+AIR*v*t); left /= v+1e-6f;
    p.ball_x = clamp(b.x, 0, LONG); p.ball_y = clamp(b.y, 0, WIDE); p.ball_vx *= left; p.ball_vy *= left; p.ball_at = now;
    if (up) { p.ball_z += p.ball_vz*t-.5f*FALLS*t*t; p.ball_vz -= FALLS*t; if (p.ball_z < .11f) p.ball_z = .11f, p.ball_vz = 0; }
}
float lands_in(const Picture& p) {
    float up = p.ball_z-1.f;
    if (up <= 0 && p.ball_vz <= 3) return 0;
    float under = p.ball_vz*p.ball_vz+2*FALLS*up;
    return under <= 0 ? 0 : (p.ball_vz+std::sqrt(under))/FALLS;
}
}
