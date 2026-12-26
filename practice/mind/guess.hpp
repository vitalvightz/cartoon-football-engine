// Guesses about what happens next, from what a player knows. No forecasts from the engine.
#pragma once
#include "mind.hpp"

namespace mind {
constexpr float REACH = .9f;        // m, how far a leg gets from the body's middle (estimate)
constexpr float NOTICE = .2f;       // s before anyone answers something new
constexpr float UNSURE = .25f;      // s: how fine a race he can call. Pass models fit .45 to .54 / 1.81 (Spearman 2017, 2018)

constexpr float RUNS = 6;           // m/s: a metre out about where a man is puts the race out by about 1/RUNS s (estimate)

inline float likely(float ahead) { return 1/(1+std::exp(-clamp(ahead/UNSURE, -30, 30))); }     // of winning a race by so many seconds

// How soon somebody gets a foot there. Speed towards it helps; speed across it or away has to be stopped first, which takes ground
// that grows with its square. The numbers are fitted to running on the pitch: .2 s out on average, whichever way he was going.
inline float soon(float x, float y, float vx, float vy, float tx, float ty, float top, float accel) {
    float dx = tx-x, dy = ty-y, d = std::sqrt(dx*dx+dy*dy)+1e-3f, to = (vx*dx+vy*dy)/d, across = vx*vx+vy*vy-to*to;
    float rest = std::sqrt(2*d/accel + d*d/(top*top))*.36f, away = to < 0 ? to : 0; rest = rest < 1.03f ? rest : 1.03f; to = to > 0 ? to : 0;
    d += .30f*away*away+.15f*across-to*rest-.48f; d = d > 0 ? d : 0;
    return std::sqrt(2*d/accel + d*d/(top*top));
}

// A ball along the ground as he expects it to slow down. A good reader has it about right (.8 m/s^2 of grass, and the air);
// a poor one thinks it will keep going.
inline float slows(float v, float anticipation) { return (.8f+.011f*v*v)*(.4f+.6f*anticipation); }
Point ball_ahead(const Picture&, float t, float anticipation);
void carry_ball(Picture&, float now, float anticipation);     // where it must be by now, if he last saw it a while ago
float lands_in(const Picture&);                         // s until a ball in the air is low enough to play; 0 if it is

// Where everybody will be in a while, if they carry on: the picture he imagines his choices in.
struct Scene {                                          // always from the side with the ball: 0-10 have it and attack x = 105
    float x[ALL], y[ALL], vx[ALL], vy[ALL], unsure[ALL], ball_x, ball_y; int holder; bool safe; float late, stays = 1, since = 0;     // unsure: how far out he may be about each man's place, m^2. safe: in the keeper's hands. late: s still to wait for the ball. since: how far off this moment is, s
};
}
