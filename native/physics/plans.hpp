#pragma once
#include "physics/play.hpp"

Jump takeoff_jump(const Player &ground, double now, double at, double rise, double capacity, int foot, const Limits &limits, double top, bool runup);
Dive build_dive(const Player &player, double launch, double speed, V2 direction, double rotation_rate, double recovery, bool connected);
V3 limb_sweep_towards(const Player &player, V3 point, int limb, double at, double duration, double speed, V2 lean, double crouch, bool connected);
V2 clamp_target(V2 point);
void target(Player &p, V2 xy, double facing, double time, double delay, bool yields = false);
Command foot_out_and_back(const Player &player, int limb, V3 out, V3 home, double ready, double step, double speed, Action action);
void receive(const Play &play, int i, Player &player, double delay, const double miss[4]);

struct Candidate {
    double delay, miss[4], jump_speed, team, order;
    V2 shape;
};
void pursue(Play &play, const Candidate *candidates, int most, bool teams, int receiver);
