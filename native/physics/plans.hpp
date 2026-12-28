#pragma once
#include "physics/play.hpp"

Jump takeoff_jump(const Player &ground, double now, double at, double rise, double capacity, int foot, const Limits &limits, double top, bool runup);
Dive build_dive(const Player &player, double launch, double speed, V2 direction, double rotation_rate, double recovery, bool connected);
V3 limb_sweep_towards(const Player &player, V3 point, int limb, double at, double duration, double speed, V2 lean, double crouch, bool connected);
V2 clamp_target(V2 point);
void target(Player &p, V2 xy, double facing, double time, double delay, bool yields = false, double expected = NONE, V2 arrival = {NONE, NONE});
Command foot_out_and_back(const Player &player, int limb, V3 out, V3 home, double ready, double step, double speed, Action action);
void receive(const Play &play, int i, Player &player, double delay, const double miss[4]);

struct Candidate {
    double delay, miss[4], jump_speed, team, order;
    V2 shape;
};
void pursue(Play &play, const Candidate *candidates, int most, bool teams, int receiver);

// Running with the ball (carry.cpp).
struct Place { V2 at; double facing; };                 // where a body should be, and which way
double touch_speed(double change, double mass, double bounces);     // how fast skin that heavy must close on the ball to change its speed by that much
Command foot_action(int limb, const V3 *path, int points, double ready, double lasts, double most, double quality, Action action);
Place foot_placement(const Player &player, double now, V3 point, V3 normal, double radius, double overlap, bool connected);
V2 ball_goal(const Player &player, V2 to, double facing, double now, V2 near, bool connected);
void follow_ball(Player &p, const Ball &ball, double until, double facing, double start, double origin, const World &world, bool connected);
bool carry_touch(const Play &play, Player &player, const Limits &own, V2 direction, double quality, double delay, double duration, double swing_limit, const V2 *goal, Place &place);
void carry_on(const Play &play, int i, V2 direction, V2 goal, double quality, double delay, double duration, bool running, Player &player);
