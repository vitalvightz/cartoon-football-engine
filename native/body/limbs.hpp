// Placing arms and legs: joint solving within anatomical limits.
#pragma once
#include "maths.hpp"

enum Side : int { LEFT = 0, RIGHT = 1 };
inline Side other(Side side) { return side == LEFT ? RIGHT : LEFT; }
inline double sign(Side side) { return side == LEFT ? 1. : -1.; }

struct Limb { V3 joint, end; };         // knee and ankle, or elbow and wrist
struct Angles { double flexion, abduction; };

// Joint and reachable end of a two-boned limb; ``bend`` is the way its joint points. ``most`` is how far it bends.
Limb solve_limb(V3 root, V3 target, V3 bend, double upper, double lower, double most);
// Flexion and abduction of a thigh (or upper arm) on a pelvis whose left side is ``tilt`` up.
Angles hip_angles(V3 hip, V3 knee, V2 forward, Side side, double tilt);
// Knee and ankle as near ``target`` as hip and knee allow, the ankle no lower than ``floor``.
Limb solve_leg(V3 hip, V3 target, double floor, double upper, double lower, V2 forward, Side side, V2 bend, double tilt);
double reach_behind(double depth, double upper, double lower);
// Which way a knee points: over the boot, as far as the hip turns.
V2 knee_way(V2 forward, V2 foot_forward);
V2 bounded_lean(V2 lean);
// Knee and ankle of the leg of a body off its feet, as near ``target`` as hip and knee bend.
Limb folded_leg(V3 hip, V3 target, double upper, double lower, V2 forward, Side side);

struct Tilt { double pitch, roll; };
// How a boot tips with its shin once the ankle has bent as far as it goes. Off its feet (``level``: the turf's pitch to it) a shin points anywhere.
Tilt ankle_tilt(V3 shin, V2 forward, Side side, double level = NONE);
