// All of a player that says where its body is. physics/zones.py packs it in this order; NaN for whatever is not given.
#pragma once
#include "body/upper.hpp"

struct Jump {
    double launched_at, speed;
    double height(double time) const;
};
struct Dive {                                           // movement/dive.py says what each means
    double launched_at, speed; V2 direction; double rotation_rate, landing_at, recovery, slides, falls, lead, recline, trail, toes, tuck, turn, alert, slow,
        bent, get_up, front, over, tips, tipped, curl;
    V3 feet[4], hands[2];                               // left: ankle, how fast it was swinging; right: the same
    bool given() const { return ::given(launched_at); }
    bool slide() const { return ::given(lead); }        // leads with this leg
    bool folds() const { return slide() && trail == 0; }    // with the other folded under
    Side leading() const { return lead ? RIGHT : LEFT; }
    double ready_at() const { return landing_at+recovery; }
    double settled_at() const { return falls ? landing_at+(landing_at-launched_at)/2 : landing_at; }
    double rising_at() const { return ready_at()-get_up; }
    double up(double time, double start = 0, double end = 1) const;
    double hips(double time) const;
    double loose(double time) const;
    double saves(double time, double late = 0) const;
    double angle(double time) const;
    double laid_out(double time) const { return falls || slide() ? angle(time)/(PI/2) : 0; }
    V3 foot(Side side, V2 at, double time) const;
};
struct Acts {                                           // what it does with its limbs just now
    V2 lean; double crouch, leg; V2 leg_lean;           // of its trunk, or of that leg alone
    V3 feet[2], hands[2]; double away[2];               // from where they would be; how far a foot has left its stride
};
struct Arm { V3 goal; double share, bar; V3 elbow, wrist; };        // physics' Hand, in its own body's frame
struct Hurt { double part, side, at; };

struct Person {
    Gait gait; V2 at, velocity; double facing, height, mass, time, connected; V2 lean; Jump jump; Dive dive; Acts acts; Arm arms[2]; V3 aside[4]; V2 bent; double squared, spin;
    Hurt hurt; Gaze gaze; Wrist wrists[2];
    bool strides() const { return given(gait.phase); }
};

// A person's body as far as every way of asking about it shares it.
struct Posed {
    const Person &p; Moment m; V2 forward, right; double laid, up, rises;       // up: its soles over the turf; rises: how fast it goes up
    Posed(const Person &p);
    double hip_centre() const;
    V3 rotated(V3 v, double time, bool inverse = false, double share = 1) const;
    V3 slid(V3 v, bool inverse = false) const;          // a trunk vector from the hip as a slide lays and rolls it
    V3 stood(V3 point, double shift) const;             // a point as it stands to the upright body before that is turned
    V3 own(V3 v) const { return raised(v.x*forward-v.y*right, v.z); }       // from its own frame: ahead, left, up
};

enum Hurts { HURT_HEAD, HURT_TORSO, HURT_CHEST, HURT_FOOT, HURT_SHIN, HURT_THIGH, HURT_ARM, HURT_HAND };
double nursing(const Person &p);                        // how far its hands have gone to what hurts
struct Lying { V2 knee, ankle; };                       // from the hip: ahead, up
Lying lying_leg(const Posed &b, Side side);
double fall_shift(const Posed &b, const Solid &trunk);
struct Falling { V3 from, to; double share; };          // a hand: its shoulder, where it goes, how far it is on its way
// ``wanted``: where each hand should be by now, however far it has got.
void fall_arms(const Posed &b, const Upper &u, const Leg legs[2], double shift, bool wanted, Falling out[2]);
void tuck_head(const Posed &b, Upper &u);

constexpr int LAYOUT = 27;
struct Layout { V3 at[LAYOUT]; double radius[LAYOUT]; };    // a standing body as spheres (ball/controls.py: standing_contact_zones)
struct Standing { V3 origin; V2 forward; double height; V2 lean; double crouch, leg; V2 leg_lean; };
Upper upper_layout(const Standing &s);
void foot_layout(const Standing &s, Side side, V3 out[2]);
Layout layout(const Standing &s);
