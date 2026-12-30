#pragma once
#include <algorithm>
#include <cmath>
#include <deque>
#include <vector>
#include "pitch.hpp"

namespace pitch {
struct Luck {                               // the pitch's own chance, one seed for the whole run
    uint64_t s;
    double unit() { s += 0x9e3779b97f4a7c15ull; uint64_t z = s; z = (z^z>>30)*0xbf58476d1ce4e5b9ull; z = (z^z>>27)*0x94d049bb133111ebull; return ((z^z>>31)>>11)*0x1p-53; }
    double normal() { double u = std::max(unit(), 1e-12); return std::sqrt(-2*std::log(u))*std::cos(2*M_PI*unit()); }
};
constexpr int PASTS = 64, PAST_EVERY = 4;   // two seconds of what really happened, which players see late
struct Past { double t; Man men[mind::ALL]; bool playing[mind::ALL]; Ball ball; int in_hands, taker; int hits; double shapes_at, aim_x, aim_y; };     // shapes_at: when the man with the ball began to shape for a pass, or 0; a body shows it before the ball goes

// All there is to know about a run at one instant: put it back and the very same football follows.
struct State {
    Man men[mind::ALL]; bool playing[mind::ALL]; Ball ball; mind::Mind minds[mind::ALL]; Side sides[2]; int changed; Switches on; Luck luck;
    Past past[PASTS]; int now_tick, hits, tried, heard_hits[mind::ALL]; double read[mind::ALL];
    int holder, in_hands, taker, last_touch, kicker, meant_for; double now, kicked_at, held_since, ready_at; bool off[mind::ALL]; bool shot;
};
struct Kept { State state; size_t frames, thoughts, events; };
constexpr int KEEP_EVERY = 240;             // ticks from one kept state to the next, for a run that can be gone back into
struct World : State {
    std::vector<Frame> frames; std::vector<Thought> thoughts; std::vector<Event> events; double thinking = 0;
    std::vector<Change> changes; std::deque<Kept> kept; bool keeps = false;        // changes: in order of tick; State::changed of them have been made
    int watched = mind::NOBODY; Inside inside; bool caught = false;                 // whose thoughts to write down

    const Attributes& who(int i) const { return sides[i/mind::SIDE].who[i%mind::SIDE]; }
    void begin(const Side*, const Start&, Switches, uint64_t seed);
    const float* track = nullptr; int rows = 0, row = -1;       // for replay.py: side 1 and the ball do what they did in a real match
    const float* mates = nullptr; int only = -1;                 // and all of side 0 but this one too, if mates is given
    void follow(); void already_moving(const double* v);
    void run(int until);                    // tick
    void change(const Change&);
    void edit(const Change*, int n);        // other changes than before: goes back to where they first differ
    bool look_into(int who, double t, Inside&) const;
    void tire(int i);
    void remember(); void look_round();
    void look(int i);                       // look.cpp
    mind::Self feels(int i) const;
    void decide(int i);
    void move(int i);
    void collide();
    bool kick(int i, const Ball* coming = nullptr);      // coming: as it came to him, if he plays it first time
    mind::Point spills(int i, const Ball& before);
    void touches(const Ball& before);
    void get(int i, const Ball& before);
    double off_the_body(int i, const Ball& before);
    void comes_off(int i, bool keeper);
    void dribble(int i);
    bool dive(const Ball& before, int end);
    void rules(const Ball& before);
    void restart(int side, double x, double y, int taker);
    void kick_off(int side);
    void tell(int what, int who, int to = -1, int kind = 0, double tx = 0, double ty = 0);
    void hit(int by) { hits++; last_touch = by; ball.back = 0; }
};
}
