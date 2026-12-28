// A player's stride: its state, and what every part of the stride asks of it.
// body/style.py and body/trunk.py say what each number means. Every one is a double, in their order: Python packs and
// unpacks them as they lie here.
#pragma once
#include "body/limbs.hpp"

struct Foot {
    V2 anchor; double lift, land, yaw, landed, pitch, bend, eased, caught;
    V2 astray, astray_rate, aside; double slip_since; V2 slip; double slid, heel;
    bool planted() const { return !given(lift); }
};

struct Style {
    double arm_swing, arm_asymmetry, walk_elbow, run_elbow, arm_width, shoulder_width, elbow_difference, arm_phase, stride, pelvis, reach, arm_balance,
        hand_tone, hand_curl, hand_back, hand_turn, hand_brace, hand_uneven, hand_fan, hand_wander, air_lift, air_uneven, air_bend, air_ahead, limbs[4];
};

struct Arms { double at[4]; };                          // shoulders, elbows; left first
struct Rise { double z, v, force, aim; };
struct Posture { V2 lean, feet[2]; double hips; };      // a foot: forward, left
struct Hop { double speed, high, since; };
struct Chest { double hips, chest, hips_rate, chest_rate; };

struct Gait {
    double phase; Foot feet[2]; V2 velocity, lean; Arms arms; Style style; V2 pelvis, lean_rate; Rise rise; V2 pelvis_rate; Arms arm_rate;
    V2 brace, brace_rate; Posture posture, posture_rate; double swing, thrown[3], thrown_rate[3], aloft, air[4]; Hop hop;
    double aim, aim_rate, guard, guard_rate, spin, spin_rate; Chest chest; V2 means, means_rate; double shifts;
    bool rises() const { return given(rise.z); }
    bool hops() const { return given(hop.speed); }
    bool flies() const { return given(hop.since); }     // a hop or jump that has left the turf
    bool airborne() const { return !feet[LEFT].planted() && !feet[RIGHT].planted(); }
    bool jumping() const { return flies() && !hop.high && airborne(); }     // not in a hop over something
};
constexpr int GAIT = sizeof(Gait)/sizeof(double);
constexpr double BEATS[2] = {0., .5};                   // the phase each foot lands at

// Stride length and time, and the share of it a foot is down, at a speed.
struct Timing { double stride, period, duty, running; };
Timing timing(double speed, double height, const Style &style);
// Longest hip to ankle of a leg that stands, at a speed.
double stance_leg(double speed, double height, const Timing &t);

// An angle that swings with the stride.
struct Wave { double middle, swing, shift; double at(double phase) const { return middle+swing*std::cos(TAU*(phase-shift)); }
              double rate(double phase) const { return -TAU*swing*std::sin(TAU*(phase-shift)); } };

// A stride at one moment. Everything but the body's place hangs on its velocity, heading, height, style and lean alone,
// and is worked out once, here; ``to`` is the same moment at another place.
struct Moment {
    const Gait *gait; V2 at, velocity; double facing, height;
    V2 forward, left; double speed; Timing time; double share, leg, line, narrowest;    // share: of a contact, before the hip is over the foot
    Wave turn, tilt; V2 pelvis;                         // the pelvis with the stride, and as it is now
    V2 push, shift; double slowing, midline, bend;      // over g; how a foot's landing shifts with it; how hard it brakes; ``leaned``; how a turn shares its contacts
    mutable double level = NONE;

    Moment(const Gait &gait, V2 at, V2 velocity, double facing, double height);
    Moment to(V2 place) const { Moment m = *this; m.at = place; return m; }
    double hip_rise(Side side, V2 pelvis) const;
    V2 hip(Side side, V2 pelvis) const;
    V3 hip(Side side, double drop) const;
    double stands(Side side) const;                     // its hip over the turf, standing
    V2 offset(Side side) const;                         // a foot's place beside the body
    double contact(Side side) const { return 1+bend*sign(side); }
    double rate() const;                                // strides a second
    double rate(Side side) const;                       // as that foot's own swing needs
    V2 beside(V2 point, Side side, V2 centre, V2 left, double room) const;
    double unpressed() const;                           // 1 free of other bodies, 0 set for the push of one
    V2 own_side(V2 point, Side side, double midline, double least = 0) const;
    V2 landing(Side side, double remaining) const;
    void landing_aim(Side side, double remaining, V2 &point, V2 &after) const;
    V2 lasting(V2 point, Side side, double remaining) const;
    double running_level() const;                       // how low a runner's hips sit
    double drop(double when) const;                     // how far the pelvis is below standing
    double stance_drop(double when, bool bouncing = true) const;
};
Style heading_style(const Style &style, V2 velocity, double facing);
V2 trunk_lean(V2 velocity, V2 acceleration, double facing, double height, const Style &style);
double on_the_spot(double speed);
double quickest_swing(double ahead, double across);

// A planted boot under a hip. It rolls on the ball of the foot (pitch below 0) or its heel, whichever stays on the turf.
struct Boot {
    V2 anchor, toe; double yaw, height, up, ball[2], heel[2];       // up: the ankle's height, flat
    Boot(V2 anchor, double yaw, double height);
    V3 ankle(double pitch) const;
};
struct Reach {                                          // how high a leg over that boot holds its hip
    const Boot &boot; double ahead, aside, lift, leg;
    Reach(const Boot &boot, V2 hip, double leg, double lift = 0);
    double limit() const;                               // furthest it rolls for that hip
    double at(double pitch) const;
    double top() const;
    double pitch(double hip) const;                     // least that lets the leg reach a hip that high
};
double shin_lean(V3 hip, V3 ankle, V2 toe, double height);
double heel_up(double pitch, V3 hip, const Boot &boot);
double meeting_leg(const Moment &m);
double meeting_rise(const Moment &m, Side side);
double push_off_behind(double speed, double height, double leg);
double toe_off_thigh(double speed);
double full_leg(double height);

double spring_drive(double up, int feet, double height, double speed);
double spring_time(double up, double drive);
double spring_time(double up, int feet, double height, double speed);
double spring_carry(double up, double height, double speed, const Style &style);
double running_spring(const Timing &t);                 // infinite: it dips first
double step_pace(const Moment &m, double wait);
bool springs_from(const Moment &m, double up);
bool hop_times(const Moment &m, double when, double &since, double &left);
double hop_share(double since, double left);

V2 within_reach(const Moment &m, Side side, V2 point, double drop);
double turn_ahead(const Gait &gait, Side side, double facing);
double foot_yaw(const Gait &gait, Side side, double facing);
V3 foot_point(const Moment &m, Side side);

struct Step { V2 at; double yaw, high; };
Step foot_path(const Moment &m, Side side, double when, bool reachable);
V2 touchdown(const Moment &m, Side side, double when, double remaining);
double rising_speed(const Moment &m);                   // NaN: it need not slow down
double leg_room(const Moment &m, Side side);
double stance_left(const Moment &m);                    // NaN: it does not stand on one foot, running
double stays_down(const Moment &m, Side side, double reach, double rhythm);
double bounce(const Moment &m);
Rise step_rise(const Moment &m, Rise rise, double when, double dt, double floats);

struct Ankle { V3 at; double pitch, bend; };
Ankle gait_foot(const Moment &m, Side side, double when, double drop);
void move_foot(Gait &gait, Side side, V2 by);
void knock(Gait &gait, V2 at, V2 before, V2 after, double facing, double height);
// A swinging foot now going to land ``aside`` of where its stride puts it; where that is, and how much of the way there it gets.
struct Steered { V2 to; double gets; };
Steered steer(Gait &gait, const Moment &m, Side side, V2 aside);
V2 landed_short(const Moment &m, Side side, double when, double rate, V2 astray);
V2 hung(const Moment &m, Side side, V2 at, double high, double when, double drop);
bool meets_turf(const Moment &m, Side side);
double landing_rate(const Moment &m, double rate, double dt);
double pre_swing(const Moment &m, Side side, double when);
void hold_heels(Gait &gait, const Moment &m, double when, double dt);
Gait steady_gait(V2 at, V2 velocity, double facing, double height, double phase, double when, const Style &style, bool seed = true);
double turned_over(const Moment &m, double wanted, double dt);
void jump_arms(const Style &style, std::uint64_t luck, double control, double air[4]);
void arm_waves(const Gait &gait, double height, Wave waves[4]);

double foothold(const Moment &m, Side side, V2 way, const V2 *centre = nullptr, double out = 1);
double footing(const Moment &m, V2 way, const V2 *centre = nullptr);
double leg_gives(const Moment &m, Side side, V2 way, double load, double grip, double flatter, double strength, const V2 *centre);
V2 left_at(const Moment &m, Side side, double when);
Gait catch_foot(const Gait &gait, const Moment &m, Side side, V2 normal, double when, const double *swept);

struct Wishes {                                         // what the player means this tick; step_gait in body/gait.py says how
    V2 brace; Posture posture; double upset, pressed, startled, slow, heading, turning, floats, pace; V2 wants, moves_to;
};
Gait step_gait(const Gait &gait, V2 at, V2 velocity, double facing, double height, double start, double end, Wishes wishes);
