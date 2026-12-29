// The practice pitch: a ball, 22 simple bodies and the rules. It is not the game's engine: README.md says what is simplified.
#pragma once
#include "mind/mind.hpp"

namespace pitch {
constexpr double TICK = 1./120;
struct Limits { double top, accel, brake, turn_rate, side_speed, back_speed, lateral_accel, turn_slow, brake_taper; };
struct Attributes { double pace, acceleration, agility, balance, stamina, strength, anticipation, decision, vision, positioning, off_the_ball, teamwork,
    work_rate, passing, dribbling, finishing, first_touch, composure, technique, defend, shot_power, keeping, concentration, marking; };   // 0 to 1
struct Side { mind::TeamPlan plan; Attributes who[mind::SIDE]; float knows[mind::SIDE]; };
struct Start { double x[mind::ALL], y[mind::ALL], ball_x, ball_y, tired[mind::ALL]; int holder; bool kick_off; };   // both sides on one pitch: side 0 attacks x = 105
// What to switch off, to see what it does.
struct Switches { bool sees_all, silent; };

// Something altered while a run is going on, at a given tick (120 a second). Everything it doesn't name stays as it was: speed, tiredness, memory, plans.
enum { SIDES = 1, PLACE, BALL, GIVE, TIRED, OFF, ON };      // SIDES: new ratings and tactics. TIRED: x, 0 to 1. OFF and ON: a man leaves the pitch, or comes on at (x, y)
struct Change { double x, y; int tick, what, who; Side sides[2]; };

struct Man { double x, y, vx, vy, facing, gaze, fitness, sprinted, slowed_until, touched_at, tackled_at, reaction, ran, fast; Limits fresh, now; };
struct Ball { double x, y, z, vx, vy, vz; bool rolls; double rolls_at, back; };     // rolls_at: it skids until it is down to this speed. back: backspin, rad/s, which holds a lofted ball up
struct Frame { float t, bx, by, bz, x[mind::ALL], y[mind::ALL]; int8_t holder, side, tired[mind::ALL], gaze[mind::ALL]; };       // tired: %, 0 fresh. gaze: 127 is half a turn
struct Thought { float t; int8_t who, holder, side_on_ball, drew; mind::Option chose, nearly, stay; float place_x, place_y, followed, alone, mates; int16_t sees[46]; };   // sees: where he thinks everyone and the ball are, dm stay, drew, followed, alone, mates explain him, and are filled in only in a run that can be looked into (lab.Run, the page): in lab.play drew is -1 and the last three 0
enum { KICKED = 1, GOT, LOST, TACKLED, BEATEN, SAVED, CAUGHT, GOAL, WIDE_OF, OUT, OFFSIDE, BLOCKED, SHOUTED };
struct Event { float t; int8_t what, who, to; int8_t kind; float x, y, tx, ty; };      // GOT with a kind: he played it as it came; tx is then the chance he gave it
struct Inside { mind::Notes notes; float t, gaze, reaction; };      // one thought, looked into. gaze: on the real pitch, radians
struct Counts { int frames, thoughts, events; double thinking, seconds; float ran[mind::ALL], fast[mind::ALL], fitness[mind::ALL]; };

void step_legs(double state[4], double& facing, const Limits&, double tx, double ty, double cap, const double* watch, double dt, bool faces = false);
void step_ball(Ball&, double dt);
}
