// What a moment is worth, in goals. One question for attackers and defenders, who want the opposite answer.
#pragma once
#include "guess.hpp"
#include <cstring>

namespace mind {
struct Taste { float loss, waits; bool keeper_loss = false; };        // how much losing the ball matters to him; how much what comes later does

Point keeps_goal(float bx, float by, bool ours);
bool pass_can_reach_shot(float x, float y, float seconds);
float danger(float x, float y);             // chance a move from here ends in a goal, whoever is about
float shot(const Scene&, float x, float y, float finishing, float hurried, float* aim = nullptr);     // chance of scoring
float last_line(const float* x, float ball, int with, const float* unsure = nullptr, float* doubt = nullptr);      // how far up a man of the side that starts at `with` can be without being offside, m from his own goal line. doubt: how unsure he is of the man who makes it
float offside_line(const Scene&, float* doubt = nullptr);            // past this x a man of the side with the ball is offside
// The chance that a man this many m short of the line is onside. He may have the man, or the line, a metre or two wrong: the closer it is and the longer since he looked, the less sure he can be.
inline float may_play(float short_of_it, float doubt) { return likely(short_of_it, .55f*std::sqrt(doubt)+.01f); }
float in_his_way(float x, float y, float vx, float vy, float unsure, float px, float py, float goal);     // the chance that somebody is in front of the man with the ball at (px, py), between him and the goal at x = goal
Scene other_side(const Scene&);             // the same moment from the other end; the holder is lost

// Keeper-only shot-lane openness depends on these exact scene values,
// not on which other player Moment::move has temporarily moved.
struct KeeperShotCache { float key[11], open[4]; bool valid = false; };

struct Undo;
// A scene and everything its holder could do next. Moving one player changes only what he has a part in, so trying out
// where one man might go costs little.
struct Moment {
    static constexpr int EACH = 4, CARRY = SIDE*EACH, HERE = CARRY+5, GROUND = HERE+1, WAYS = 96, STEPS = 4, ROLLS = 2*SIDE;     // for each mate: along the ground or lofted,
                                                                // to him or ahead of him. GROUND on: 45 spots all over the pitch, for whoever gets there
    static constexpr float PREPARE = .15f;    // named-pass preparation, before the turn and flight
    Scene s; Taste taste; float passing, unclean, line, prepare; bool onside[SIDE];
    bool on[WAYS]; float tx[WAYS], ty[WAYS], takes[WAYS], comes[WAYS], there[WAYS], his[WAYS], long_[WAYS], loft[WAYS], out[CARRY];     // out: how fine a race he can call there, squared, s^2
    float px[STEPS][ROLLS], py[STEPS][ROLLS], when[STEPS][ROLLS];     // points on the way of a ball along the ground, two for each mate: only that one can be cut out before it gets there
    float stops[SIDE][WAYS], room[SIDE][WAYS], behind[SIDE][WAYS], back[SIDE][WAYS], holds[SIDE][WAYS], held_back[SIDE][WAYS], left_to_them[SIDE][WAYS], rush[SIDE], near[SIDE], gets[SIDE][WAYS], since[ALL], goal_far[2][WAYS], goal_near[2][WAYS];     // goal_: how far from their goal, and from ours, each way ends, and exp(-that/80). What each opponent, and for back, held_back, left_to_them and gets each of ours, does to each way

    void imagine(const Scene&, const Taste&, float passing = .75f, float unclean = 0, float preparation = PREPARE);     // unclean: how much further a pass strays, m for each metre, because he strikes a ball that is still coming at him
    void put_back(Undo&);                                       // as it was before the moves made with this undo
    void move(int who, float x, float y, float vx, float vy, Undo* undo = nullptr);     // undo: for anyone but the holder
    float loses(const float* chance) const;                     // the chance the ball is lost in the next couple of seconds, by who is near it and whether anyone is free to take it. chance: from weigh
    float event_time(float elapsed) const { return s.since+elapsed; } // from the original picture, not the advanced scene
    float shooting(float finishing, float hurried, float* aim = nullptr) const;
    float round_to(float x, float y) const;                     // s before the man with the ball is turned far enough to play it there
    void meets(int i, int w, Point& at, float& when) const;     // where and when opponent i would best get in the way of it
    float clearance_spread(float distance) const;
    float release_block(int i, Point direction, float speed, float turn, float distance, Point& at, float& when) const;
    float hurried() const;                                      // 0 all the time he wants, 1 none
    // For each way: the chance it comes off, what it is worth if so, and what it costs if not.
    void weigh(float* chance, float* good, float* harm) const;
    float weighed_worth(const float* chance, const float* good, const float* harm) const;  // unmodified outputs of weigh
    float worth() const;                                        // good ways count most, then the ground that is ours to use next
private:
    struct Targets;
    void ways_to(int mate, Undo*); void goals(int from, int to); void costs() const; void first_there(Undo*); void opponent(int i, int from, int to, const Targets* targets = nullptr); void covers(int i, int from, int to, const Targets* targets = nullptr); void presses(int i); void open_ground(int i, int from, int to);
public:
    mutable float cost[WAYS], kept_from_us; mutable bool costed = false;      // what losing it there costs, once weighed. It hangs on where our own men are alone, so it lasts while only opponents move.
    mutable KeeperShotCache keeper_shot;         // remembered by exact scene key, not a part of the imagined state
};
// What trying something out has changed, so that it can be put back. A moment is far bigger than what one man's move alters, so this is much cheaper than a copy.
struct Undo {
    struct Kept { float* at; int n; float (*all)[Moment::WAYS]; }; Kept kept[1200]; float was[8000]; int n = 0, used = 0; bool costs = false; Scene s; float line; bool on[Moment::CARRY], onside[SIDE], begun = false;
    void keep(float* at, int many) { kept[n++] = {at, many, nullptr}; copy(was+used, at, many); used += many; }
    void keep_each(float (*all)[Moment::WAYS], int from) { kept[n++] = {nullptr, from, all}; for (int i = 0; i < SIDE; i++, used += Moment::EACH) copy(was+used, &all[i][from], Moment::EACH); }      // one mate's four ways, for every man: n is then the first of them
    static void copy(float* to, const float* from, int many) { if (many == Moment::EACH) std::memcpy(to, from, Moment::EACH*sizeof(float)); else for (int k = 0; k < many; k++) to[k] = from[k]; }      // nearly all are one mate's four ways: those need no call
};
}
