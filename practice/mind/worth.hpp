// What a moment is worth, in goals. One question for attackers and defenders, who want the opposite answer.
#pragma once
#include "guess.hpp"

namespace mind {
struct Taste { float loss, waits; };        // how much losing the ball matters to him; how much what comes later does

float danger(float x, float y);             // chance a move from here ends in a goal, whoever is about
float shot(const Scene&, float x, float y, float finishing, float hurried, float* aim = nullptr);     // chance of scoring
float offside_line(const Scene&);            // past this x a man of the side with the ball is offside
Scene other_side(const Scene&);             // the same moment from the other end; the holder is lost

// A scene and everything its holder could do next. Moving one player changes only what he has a part in, so trying out
// where one man might go costs little.
struct Moment {
    static constexpr int EACH = 4, CARRY = SIDE*EACH, HERE = CARRY+5, GROUND = HERE+1, WAYS = 96, STEPS = 5;     // for each mate: along the ground or lofted,
                                                                // to him or ahead of him. GROUND on: 45 spots all over the pitch, for whoever gets there
    Scene s; Taste taste; float passing, line; bool onside[SIDE];
    bool on[WAYS]; float tx[WAYS], ty[WAYS], takes[WAYS], there[WAYS], his[WAYS], long_[WAYS], loft[WAYS];
    float px[STEPS][WAYS], py[STEPS][WAYS], when[STEPS][WAYS];
    float stops[SIDE][WAYS], room[SIDE][WAYS], behind[SIDE][WAYS], back[SIDE][WAYS], holds[SIDE][WAYS], held_back[SIDE][WAYS], rush[SIDE], near[SIDE], gets[SIDE][WAYS];     // what each opponent, and for back, held_back and gets each of ours, does to each way

    void imagine(const Scene&, const Taste&, float passing = .75f);
    void move(int who, float x, float y, float vx, float vy);
    float loses() const;                                        // the chance the ball is lost in the next couple of seconds, by who is near it
    float hurried() const;                                      // 0 all the time he wants, 1 none
    // For each way: the chance it comes off, what it is worth if so, and what it costs if not.
    void weigh(float* chance, float* good, float* harm) const;
    float worth() const;                                        // good ways count most, then the ground that is ours to use next
private:
    void ways_to(int mate); void first_there(); void opponent(int i, int from, int to); void covers(int i, int from, int to); void presses(int i);
};
}
