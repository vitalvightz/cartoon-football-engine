// Trunk, arms and hands, and the solid body round all the bones.
#pragma once
#include "body/boots.hpp"
#include "body/gait.hpp"

// The upper body as points before it has its bones: the layout a standing body starts from, which leans, bends and turns.
struct Upper { V3 head, torso[2][2], chest[2], arm[2][3], hand[2]; };       // by side; torso: low, high; arm: from the top down
V3 trunk_axis(const Upper &u);                          // up the ribs: from the foot of them to the chest
V3 shoulder_joint(const Upper &u, Side side, double height);

double trunk_turn(const Gait &gait);                    // of the trunk from the hips, to the left
double shoulders_turn(const Gait &gait, double height, double look);
struct Gaze { double heading, down; };
// The trunk of a leaning layout bent and twisted between its joints (body/trunk.py: spine).
void bend_spine(Upper &u, double height, V2 forward, V2 pelvis, double turn, double bend, Gaze gaze, double upright);

struct Joints { V3 shoulder, elbow, wrist; };
struct Swing { double shoulder, elbow, turned_in, out, fore_out; };
void balance_arms(const Gait &gait, double height, double out[2]);
void arm_swing(const Gait &gait, double height, Swing swing[2]);
struct Reaching { V3 to; double share, bar; V3 elbow, wrist; };     // NaN share: it does not. ``bar``: how far it is folded to that elbow and wrist
// An arm from its swing (or, without, to the layout's hand), then its share of the way to a reach.
Joints place_arm(const Upper &u, Side side, double height, V2 forward, const Swing *swing, const Reaching &reaching);
V3 elbow_axis(const Joints &arm, Side side, V2 forward);        // what its forearm folds about
V3 turned(V3 by, V3 v);                                 // ``v`` turned about ``by``, by as much as that is long
// An arm knocked out of its pose: its shoulder by one turn, its elbow by so much more.
inline Joints knocked(const Joints &arm, V3 axis, V3 turn, double bend)
{
    const V3 elbow = arm.shoulder+turned(turn, arm.elbow-arm.shoulder); return {arm.shoulder, elbow, elbow+turned(turn, turned(bend*axis, arm.wrist-arm.elbow))};
}

struct Frame { V3 along, back, thumb; };                // along a forearm, the way the back of its hand faces, the thumb's way
V3 in_front(V3 point, Side side);                       // a hand's place from its shoulder brought round to where arms go

struct Wrist { V2 bend; double twist, curl; };
struct Carried { Wrist wrist; double spread, tense; V3 way, rate, rest, at, goes; };      // and how the hand on it moves (movement/hands.py)
struct Hold { double twist; V2 bend; };
struct Holding { Hold hold; double curl, tense, spread; };
Frame forearm_frame(const Joints &arm, Side side, V2 forward, double twist);
Bar place_hand(const Joints &arm, Side side, double height, V2 forward, double radius, const Wrist &wrist);
// Lays a hand flat with its palm to ``palm`` and its fingers to ``fingers``, as nearly as forearm and wrist go.
Hold lay_hand(const Joints &arm, Side side, V2 forward, V3 palm, V3 fingers);
void move_wrist(Carried &wrist, const Joints &arm, Side side, double height, V2 forward, const Holding &wants, double dt);

enum Part { HEAD, NECK, SHOULDERS, CHEST, RIBS, WAIST, PELVIS, UPPER, FORE, THIGH_, SHIN_, HAND, PARTS };       // as in body.THICK
struct Build { double radius[PARTS], wide[PARTS]; Build(double height, double mass, const double limbs[4]); };
struct Leg { V3 hip, knee, ankle; Bar boot[BOOT_PARTS]; };
// Every part of a solid body, in the order Python names them (physics/zones.py: PARTS).
struct Half { Bar boot[BOOT_PARTS], shin, thigh, upper, fore, hand; };
struct Solid { Bar head, neck; Half side[2]; Bar trunk[4], shoulders; };
void trunk_bones(const Upper &u, V3 left, V3 right, double height, const Build &build, Solid &out);
Solid bones(const Upper &u, const Leg legs[2], const Joints arms[2], double height, const Build &build);
constexpr int BONES = sizeof(Solid)/sizeof(Bar), A_HALF = sizeof(Half)/sizeof(Bar);
inline const Bar *bars(const Solid &s) { return reinterpret_cast<const Bar *>(&s); }
inline Joints joints(const Solid &s, Side side) { const Half &half = s.side[side]; return {half.upper.one, half.upper.other, half.hand.one}; }

struct Weight { V3 centre; double turn, level; };       // its centre of mass; its inertia about the upright axis through that and a level one, m2 (per kg)
Weight weigh(const Solid &s, double height);
// How far a body with nothing to hold on to turns about its long axis as its limbs go from one pose to the next while its trunk
// turned that far: together they turn no more than they did, so the trunk goes the other way.
double swung(const Solid &was, const Solid &now, double height, double turned);
// How hard (N/m) it is under the skin of one of its bones nearest to a point.
double firmness(const Solid &s, double height, V2 forward, V2 face, int bone, V3 point);
