// What of a player says where its body is, at one moment.
#pragma once
#include "movement/player.hpp"

struct Acts {                                           // what it does with its limbs just now
    V2 lean = {0, 0}; double crouch = 0, leg = NONE; V2 leg_lean = {0, 0};      // of its trunk, or of that leg alone
    // Both feet, both hands: from where they would be, and how fast that swings them; how far a foot has left its stride.
    V3 limbs[4] = {{NONE, 0, 0}, {NONE, 0, 0}, {NONE, 0, 0}, {NONE, 0, 0}}, swings[4] = {}; double away[2] = {0, 0};
};

struct Person {
    Gait gait; V2 at, velocity; double facing, height, mass, time, connected; V2 lean; Jump jump; Dive dive; Acts acts; Arm arms[2]; struct { V3 turn; double bend; } swung[2]; V3 aside[2]; V2 bent; double squared, spin;
    Hurt hurt; Gaze gaze; Wrist wrists[2];
    Person() = default;
    Person(const Player &p, double time, bool connected, bool acting = true);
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
    V3 laid_down(V3 v, bool inverse = false) const;     // a trunk vector as its fall or slide has it
    V3 own(V3 v) const { return raised(v.x*forward-v.y*right, v.z); }       // from its own frame: ahead, left, up
};

double nursing(const Person &p);                        // how far its hands have gone to what hurts
struct Lying { V2 knee, ankle; };                       // from the hip: ahead, up
Lying lying_leg(const Posed &b, Side side);
double fall_shift(const Posed &b, const Solid &trunk);
struct Falling { V3 from, to; double share; };          // a hand: its shoulder, where it goes, how far it is on its way
// ``wanted``: where each hand should be by now, however far it has got.
void fall_arms(const Posed &b, const Upper &u, const Leg legs[2], double shift, bool wanted, Falling out[2]);
void tuck_head(const Posed &b, Upper &u);

struct Posing { Joints arm; V3 axis, ahead, up; };      // an arm as its pose alone has it, whatever knocked it; what its elbow bends about; and which way its trunk faces
Solid solid(const Posed &b, bool turned, Posing held[2]); // all of a connected body; turned: as its dive and what bends it have it

constexpr int LAYOUT = 27;
struct Layout { V3 at[LAYOUT]; double radius[LAYOUT]; };    // a standing body as spheres (ball/controls.py: standing_contact_zones)
struct Standing { V3 origin; V2 forward; double height; V2 lean; double crouch, leg; V2 leg_lean; };
Upper upper_layout(const Standing &s);
void foot_layout(const Standing &s, Side side, V3 out[2]);
Layout layout(const Standing &s);
double grounded_shift(const Posed &b);
bool sweep_fits(const Standing &stance, const Layout &body, int limb, const V3 *path, int count, double duration, double rises);
