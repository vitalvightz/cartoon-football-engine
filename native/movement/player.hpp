// All of a player that moves it. movement/player.py and movement/dive.py say what each number means; physics/... builds its
// body from it (physics/person.hpp). Python packs one in this order (movement/player_row.py), NaN for whatever is not given.
#pragma once
#include "body/upper.hpp"
#include "constants.hpp"
#include "movement/stepping.hpp"

struct Jump {
    double launched_at, speed, recovery; V2 push, went, gave, lean;     // went, gave: where, and how much faster, its push has taken it so far
    bool given() const { return ::given(launched_at); }
    double landing_at() const { return launched_at+2*speed/GRAVITY; }
    double ready_at() const { return landing_at()+recovery; }
    double height(double time) const;
};
struct Dive {
    double launched_at, speed; V2 direction; double rotation_rate, landing_at, recovery, slides, falls, lead, recline, trail, toes, tuck, turn, alert, slow,
        bent, get_up, front, over, tips, tipped, curl;
    V3 feet[4], hands[2];                               // left: ankle, how fast it was swinging; right: the same
    V2 push; double over_rate, turning, tip_rate, acts;
    bool given() const { return ::given(launched_at); }
    bool slide() const { return ::given(lead); }        // leads with this leg
    bool folds() const { return slide() && trail == 0; }    // with the other folded under
    Side leading() const { return lead ? RIGHT : LEFT; }
    double ready_at() const { return landing_at+recovery; }
    double rising() const { return slide() ? .7 : falls ? get_up : .35; }       // how long it takes to get up
    double settled_at() const { return falls ? landing_at+(landing_at-launched_at)/2 : landing_at; }
    double rising_at() const { return ready_at()-rising(); }
    double up(double time, double start = 0, double end = 1) const;
    double hips(double time) const;
    double loose(double time) const;
    double saves(double time, double late = 0) const;
    double angle(double time) const;
    double trunk(double time) const;                    // of a slide, whose trunk comes up before its legs are under it
    double laid_out(double time) const { return falls || slide() ? angle(time)/(PI/2) : 0; }
    V3 foot(Side side, V2 at, double time) const;
};

struct Sway { V2 off, turns, push; bool given() const { return ::given(off.x); } };
struct Pose { V2 lean, feet[2]; double low; };
struct Leap { double height, agility, balance, recovery; };
enum Zone { AT_NECK, AT_HEAD, AT_TORSO, AT_CHEST, AT_FOOT, AT_SHIN, AT_THIGH, AT_ARM, AT_HAND, AT_POST };     // what a part of a body is
struct Hurt { double part, side, hard, at; };           // part: a Zone
// What its arms and hands do (movement/hands.py). Players know each other by number (``who``).
struct Want { double who, push, grip; bool given() const { return ::given(who); } };
struct Arm { V3 goal; double share, bar; V3 elbow, wrist; };        // in its own body's frame
struct Hand { Arm arm; double who, zone, rate; V3 held; double force, since, pushed, pulled, bar_rate; bool given() const { return ::given(who); } bool holds() const { return ::given(held.x); } };
struct Known { double who, since, last; };              // somebody it knows to be about
constexpr int KNOWN = 24;
enum Doing { PLAIN, HAND_SAVE, TACKLE, LEAN };          // what an action does with the rest of the body; LEAN: a BodyControl
// What it means to do with that part (ball/contact.py: CONTACT_ACTION_ZONES, in its order).
enum Action { KICK, FOOT_CONTROL, SOLE_CONTROL, GROUND_RECEIVE, SHIN_BLOCK, THIGH_CONTROL, DRIBBLE_TOUCH, TACKLE_CONTACT, HEADER, BRACED_HEADER, SAVES_BY_HAND, ARM_BLOCK, CHEST_CONTROL };
constexpr int POINTS = 44;                              // a hook slide's foot has one for each 1/12 s it slides
struct Sweep { double limb, lasts, points; };           // limb: left and right foot, left and right hand
struct Command {
    double kind, ready_at, end_at; V2 lean; double crouch, thigh; Sweep sweeps[2]; double action, quality, most;       // action: an Action; most: how fast it swings
    V3 path[POINTS];                                    // the first sweep's points, then the second's
    bool given() const { return ::given(kind); }
    bool at(double time) const { return given() && ready_at <= time && time < end_at; }
};

struct Player {
    Gait gait; Motion at; Sway sway; V2 awaited, tipping; double upset_at, spin; std::uint64_t luck;
    Intent active, pending; Jump jump; Dive dive; Command command;
    // The rest no tick of its own changes: what it is, and what it means to do with its arms.
    double height, mass, strength, balance, top, reaction, judgement, freshness, grip, uneven, pitch, theatre, reading, bravery, wet;
    Leap leap; Pose pose; Want wants[2];
    // Changed where bodies meet (native/physics).
    double side_on; Weight weight /* the centre from its position */; Hurt hurt; Intent swerve; double swerves_until;
    Hand hands[2]; V3 aside[4]; V2 bent; double squared; Gaze gaze; V2 gaze_rate; double alarmed; V2 swung /* a rival's limb last came at its head: when, from which way */; Carried wrists[2]; Known aware[KNOWN];

    bool strides() const { return given(gait.phase); }
    bool rises() const { return strides() && gait.rises(); }
    bool airborne(double time) const { return jump.given() && jump.launched_at <= time && time < jump.landing_at(); }
    V2 place() const { return {at.x, at.y}; }
    V2 velocity() const { return {at.vx, at.vy}; }
    // Its velocity changed by so much within this tick.
    void shove(V2 by, double dt) { at.x += by.x*dt/2; at.y += by.y*dt/2; at.vx += by.x; at.vy += by.y; }

    double load() const { return gait.rise.force; }
    double lowered() const { return rises() ? gait.rise.z : 0; }
    bool poised() const { return given(weight.turn) && (!dive.given() || dive.falls); }     // up or falling, its weight known from its pose
    double centre() const { return poised() ? weight.centre.z : CENTRE_OF_MASS*height+lowered(); }
    V2 offset() const { return poised() ? flat(weight.centre) : V2{NONE, NONE}; }
    V2 middle() const { return poised() ? place()+flat(weight.centre) : place(); }       // of its mass
    double turn_inertia() const { return poised() ? weight.turn : TURN_INERTIA*height*height; }
    double tip_inertia() const { return poised() ? weight.level : OWN_INERTIA*height*height; }
    double bracing() const { return freshness*(BRACE[0]+BRACE[1]*rated(strength, STRENGTH)); }
    // What of that it feels a shove with, and steps back under one with: past an ordinary man's, strength would only take it
    // back sooner and faster (docs/TESTING_STANDARD.md, "Strength in shielding"; .5 is an estimate).
    double yielding() const { return std::min(bracing(), freshness*(BRACE[0]+BRACE[1]*.5)); }
    double latency() const { return LATENCY*reaction/REACTION; }
    double balance_rate() const { return 1/(BALANCE_DELAY-LATENCY+latency()); }
    double slowness() const { return 1-STEP_AGILITY*((given(leap.height) ? leap.agility : AGILITY)-AGILITY); }
    double trusts() const { return grip*(1-uneven*judgement); }
    double shoves() const { double most = 0; for (const Want &want : wants) if (want.given()) most = std::max(most, std::min(1., want.push)); return most; }
    bool leant_on() const { return sway.given() && size(sway.push) > .1; }
    double aches() const { return given(hurt.part) && dive.given() && hurt.at > dive.launched_at-HURTS ? ACHES*hurt.hard*(1+2*theatre) : 0; }
    bool clutches() const { return aches() && hurt.hard > CLUTCHES*(1-theatre); }       // whether its hands go to what hurts
    static double rated(double rating, double norm) { return given(rating) ? share(rating/99) : norm; }
};
constexpr double TICK = 1/240.+1e-9;                    // the longest step of the live clock

inline V2 rightwards(V2 forward) { return {forward.y, -forward.x}; }
inline Moment here(const Player &p) { return Moment(p.gait, p.place(), p.velocity(), p.at.facing, p.height); }
inline int planted(const Gait &gait) { return gait.feet[LEFT].planted()+gait.feet[RIGHT].planted(); }

// Weight and balance (balance.cpp).
struct Topples { double rate, caught; };                // how fast it topples, 1/s; the knock whose tipping a foot set 1 m further out would catch
Topples topples(const Player &p);
V2 teeters(const Player &p, const Moment &m);
double balance_limit(const Player &p, const Moment *m, V2 way);
double imbalance(const Player &p);
Posture posture(const Player &p, const Moment &m, double time);

// What the boots can push and hold (footing.cpp).
double turf_grip(V2 at, double grip, double uneven, double pitch);
V2 met(const Player &p);
void shift_weight(const Player &was, Player &now, double dt);
void shove_on(const Player &was, Player &now, double dt);
void push_off(const Player &was, const Moment &m, Player &now, double dt);
void turn_on(const Player &was, Player &now, double dt);
void brace(const Player &was, const Moment &m, Player &now, double time, double dt);
bool slipping(const Foot &foot);
double holds(const Player &p, const Foot &foot);
void slip(Player &was, Player &now, double start, double dt);
struct Push { V2 impulse; double height, turn; };
struct Caught { double right; V2 from; double swept; };
void push(Player &p, const Push *pushes, int many, double time, double dt, const Caught *caught, int legs);

// Jumps (jumps.cpp).
double jump_height(const Leap &leap, double approach, double top);
double push_speed(double capacity, double elevation);
double push_reach(double facing, V2 direction);
V3 plan_takeoff(double capacity, V2 approach, double facing, double vertical, V2 wanted, double top, int foot, bool runup);
double spring_speed(const Player &p, int feet);
double jump_lead(const Player &p, double up);
void get_ready(Player &p, double start, double end);
double floats(const Player &p, const Moment &m, double start);
struct Gathers { double pace; bool slows; };
Gathers gathers(const Player &p, const Moment &m, double start);
bool springing(const Gait &gait);                       // off the turf it is about to leave
void loft(Gait &gait, double z, double v, const Hop &hop);

// Going down (falls.cpp).
void fall(Player &p, V2 way, double time, double over = 0);
void tumble(Player &p, double start, double end);
template<class T> T none() { T out; std::fill_n(reinterpret_cast<double *>(&out), sizeof out/sizeof(double), NONE); return out; }

// What it sees, knows and steers clear of (awareness.cpp). ``who``: another's number.
bool sees(const Player &p, V2 at);
void notices(Player &p, double who, double time);
double sure_of(const Player &p, double who, double time);
bool foresees(const Player &p, const Player &other, double sure, V2 &push);
struct Lies { V2 one, other; double radius; };          // something low enough to step on
Lies boot(V2 at, double yaw, double height);            // its heel, its toe, its half width
bool clear_of(const Player &p, V2 place, const Lies *things, int many);     // its boot, set down there
struct Shape { int many; struct { V3 at; double radius; } part[5*BONES]; };     // a body laid out, as balls along its bones
bool may_avoid(const Player &p, double since, double time);
bool avoids(Player &p, const Player &other, const Shape shapes[3], double time, const Limits &limits);
struct Other { V2 at, velocity; };
void goes_round(Player &p, const Other *others, int many, double time, const Limits &limits);
// A foot in the air that would come down on what ``lies(ahead, at, things)`` there (so long from now; it says how many) goes to the nearest
// spot free of it that the time left lets it reach; with none, it goes on and meets it.
constexpr int UNDER = 256;
template<class There> void steps_clear(Player &p, There lies)
{
    const double busy = p.command.given() ? p.command.kind == LEAN ? p.command.thigh : p.command.sweeps[0].limb : NONE;
    for (Side side : {LEFT, RIGHT}) {
        const Foot &foot = p.gait.feet[side];
        if (foot.planted() || given(foot.caught) || busy == side) continue;
        const Moment m = here(p); const double rate = m.rate(side), left = rate ? std::max(0., foot.land-p.gait.phase)/rate : 0; Gait gait; Lies things[UNDER];
        const V2 at = steer(gait, m, side, foot.aside).to; const int many = left ? lies(left, at, things) : 0;
        if (clear_of(p, at, things, many)) continue;
        // Shorter or longer first, then out to the foot's own side, then in.
        const V2 ahead = m.speed > .3 ? (1/m.speed)*m.velocity : m.forward, out = sign(side)*leftwards(ahead); bool found = false;
        for (double far : STEPS_ASIDE) {
            for (V2 way : {V2{1, 0}, V2{-1, 0}, V2{0, 1}, V2{0, -1}, V2{.7, .7}, V2{-.7, .7}}) {
                const Steered goes = steer(gait, m, side, foot.aside+far*(way.x*ahead+way.y*out));
                // One slow on its feet brings it less far round in the time.
                if (clear_of(p, at+std::min(1., goes.gets/p.slowness())*(goes.to-at), things, many)) { found = true; break; }
            }
            if (found) { p.gait = gait; break; }
        }
    }
}

// Its stride and arms along with the movement (strides.cpp): ``was`` as it was, ``now`` moved.
double turns_with_travel(const Player &was, const Intent &to, double heading, V2 wants);
void throw_arms(const Player &was, Player &now, double start, double end);
void stride(const Player &was, Player &now, double start, double end, double heading = NONE, V2 wants = {NONE, NONE});

void advance(Player &p, double start, double end, const Limits &limits);
extern "C" int movement_advance_many(const Player &p, double start, const double *times, int many, const Limits &limits, Player *out);
void hands_led(const Player &p, double time, double dt, V3 out[2]);     // physics/zones.cpp
