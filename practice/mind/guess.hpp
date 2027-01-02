// Guesses about what happens next, from what a player knows. No forecasts from the engine.
#pragma once
#include "mind.hpp"
#include <algorithm>

namespace mind {
constexpr float REACH = .9f;        // m, how far a leg gets from the body's middle (estimate)
constexpr float NOTICE = .2f;       // s before anyone answers something new
// The same practice-pitch contact envelope and control arithmetic, used with
// observed/ordinary estimates in a hypothetical kick, never private attributes.
constexpr double CONTACT_RISE = .25, TOUCH_AGAIN = .25, KICKER_WAIT = .5, READ_TOUCH = .1;
inline double contact_reach(double stretch, bool keeper) {
    return keeper ? .3+(1.6-.3)*stretch : .25+(.9-.25)*stretch;
}
// Existing physical deflection distribution: used as a short, uncertain
// recovery picture rather than an invented certain stop at contact.
constexpr double DEFLECT_LOW = .15, DEFLECT_RANGE = .35, DEFLECT_TURN = 1.2, KEEPER_DEFLECT_TURN = 1.7, DEFLECT_KICK_AGE = .2;
inline double deflect_speed(double fast, double draw) { return fast*(DEFLECT_LOW+DEFLECT_RANGE*draw); }
inline double touch_control(double fast, double keeps, bool keeper, bool prepared) {
    return std::clamp(1.25-(fast*(1.3-.6*keeps)-(keeper ? 14 : 9))/14-(prepared ? 0 : .7), .05, 1.);
}

constexpr float UNSURE = .25f;      // s: how fine a race he can call. Pass models fit .45 to .54 / 1.81 (Spearman 2017, 2018)

constexpr float RUNS = 6;           // m/s: a metre out about where a man is puts the race out by about 1/RUNS s (estimate)

// The further off a race is, the less sure he can be of it: time is judged worse the more of it there is, and he can't tell to the metre where the ball will come down. TIMING was
// measured on who got to 1,429 real passes in four matches, and holds in the three kept aside (docs/TESTING_STANDARD.md, E1 to E6).
constexpr float TIMING = .15f;      // s out for each second ahead
// Nor can he see a moment that hasn't happened: how far out his picture of a man is, each way, squared, over 2,000 to 3,700 real moments at each of seven times from .6 to 4 s ahead (.5 m^2 at 1 s,
// 3.4 at 2, 12 at 3.2; the same in the matches kept aside). So a prize a long way off is a less certain one, whatever kind of ball gets it there.
inline float strays_by(float ahead) { return .6f*ahead*ahead*std::sqrt(ahead); }     // m^2
// And the less of a picture is left, the more he goes by how things stand now, as people do with any guess (Koerding & Wolpert 2004, 10.1038/nature02169). With HALF of that blur the two deserve the same. Over
// 2,400 real passes that came off, set on four matches: what they were worth 2 s later is .0059 out in the three kept aside, against .0070 for the picture alone.
constexpr float HALF = 2;           // m^2
inline float trust(float ahead) { return HALF/(HALF+strays_by(ahead)); }
constexpr float GOES = 2;           // m^2/s^3: how fast doubt about a moving ball grows
inline float out_by(float ahead, float place) { return std::sqrt(UNSURE*UNSURE+TIMING*TIMING*ahead*ahead+place/(RUNS*RUNS)); }     // s. place: how unsure he is of where, m^2
inline float likely(float ahead, float out) { return 1/(1+std::exp(-clamp(ahead/out, -30, 30))); }
inline float likely(float ahead) { return 1/(1+std::exp(-clamp(ahead/UNSURE, -30, 30))); }     // of winning a race by so many seconds

// How soon somebody gets a foot there. Speed towards it helps; speed across it or away has to be stopped first, which takes ground
// that grows with its square. The numbers are fitted to running on the pitch: .2 s out on average, whichever way he was going.
inline float soon(float x, float y, float vx, float vy, float tx, float ty, float top, float accel) {
    float dx = tx-x, dy = ty-y, d = std::sqrt(dx*dx+dy*dy)+1e-3f, to = (vx*dx+vy*dy)/d, across = vx*vx+vy*vy-to*to;
    float rest = std::sqrt(2*d/accel + d*d/(top*top))*.36f, away = to < 0 ? to : 0; rest = rest < 1.03f ? rest : 1.03f; to = to > 0 ? to : 0;
    d += .30f*away*away+.15f*across-to*rest-.48f; d = d > 0 ? d : 0;
    return std::sqrt(2*d/accel + d*d/(top*top));
}

// His own body. A man can't strike a ball while he is still going the other way: over the last .2 s before 3,239 real passes .081 were, .024 at more than 1 m/s, and those came off .66 of the time, not .91. First he has to
// stop, ball and all, and real men lose that speed at TURNS_WITH_IT (211 who were going the wrong way a second before; the quickest tenth 4.8). So how soon he can play it depends on which way it is to go: (ux, uy).
constexpr float TURNS_WITH_IT = 3.2f, WITH_IT = .87f;       // m/s^2; the share of his top speed a middling man runs at with the ball, as with_it has it
inline float gets_round(float vx, float vy, float ux, float uy) { float wrong = -(vx*ux+vy*uy); return wrong > 0 ? wrong/TURNS_WITH_IT : 0; }

// The existing movement-option integrator: gain ground with the legs, not by
// assuming the destination is already reached.
inline void run_on(float dt, const Legs& legs, float top, float& speed, float& distance) {
    const float fast = std::max(0.f, speed)/legs.top, then = speed < top ? std::min(top, speed+legs.accel*(1-fast*fast)*dt) : top;
    distance += .5f*(speed+then)*dt; speed = then;
}

// The observed drift has already been applied. Only add reachable
// recovery toward the keeper's expected place, using the same legs.
inline void keeper_recover(float& x, float& y, float tx, float ty, float vx, float vy, float t, float on) {
    const float dx = tx-x, dy = ty-y, d = std::hypot(dx, dy);
    if (d > 0) {
        const float ux = dx/d, uy = dy/d, v = vx*ux+vy*uy;
        float speed = v, runs = 0;
        for (int i = 0; i < 3; i++) run_on(t/3, ORDINARY, ORDINARY.top, speed, runs);
        const float extra = clamp(runs-v*on, 0, d);
        x += ux*extra; y += uy*extra;
    }
}
constexpr float SWINGS = .2f;          // s: kick commitment (BACKSWING in world.cpp)

// A ball along the ground as he expects it to slow down. A good reader has it about right (.8 m/s^2 of grass, and the air);
// a poor one thinks it will keep going.
constexpr float AIR = .011f;         // 1/m: how much of its speed the air takes off a ball for each metre and each m/s, rolling or flying. People have the fall of a ball and its slowing from long practice
inline float slows(float v, float anticipation) { return (.8f+AIR*v*v)*(.4f+.6f*anticipation); }
constexpr float FALLS = 7.5f;        // m/s^2: how fast a struck ball comes down. Backspin holds it up, and he has seen thousands: with 9.8 he looks for real ones .3 s too soon (557 of them, seven matches)
Point ball_ahead(const Picture&, float t, float anticipation);
void carry_ball(Picture&, float now, float anticipation);     // where it must be by now, if he last saw it a while ago
float lands_in(const Picture&);                         // s until a ball in the air is low enough to play; 0 if it is

// Where everybody will be in a while, if they carry on: the picture he imagines his choices in.
struct Scene {                                          // always from the side with the ball: 0-10 have it and attack x = 105
    float x[ALL], y[ALL], vx[ALL], vy[ALL], unsure[ALL], ball_x, ball_y; int holder; bool safe; float late, stays = 1, since = 0;     // unsure: how far out he may be about each man's place, m^2. safe: in the keeper's hands. late: s still to wait for the ball. since: how far off this moment is, s
};
}
