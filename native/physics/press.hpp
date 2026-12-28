// One tick of bodies touching: what the files that settle it share.
#pragma once
#include "constants.hpp"
#include "physics/person.hpp"
#include <array>
#include <vector>

// A bone as its middle and the half of it that goes to the end nearer the trunk; spots along it go from -1 to 1 there.
struct Rod {
    V3 centre, axis; double radius, taper, square, span;    // square: of the axis; span: of a ball round it all
    V3 at(double s) const { return centre+s*axis; }
    double thick(double s) const { return radius+s*taper; }
    double along(V3 point) const;                       // where it is nearest a point's surface
    double room(V3 point) const { const double s = along(point); return apart(point, at(s))-thick(s); }     // from its surface
    V3 nearest(V3 point) const { return at(along(point)); }
};
Rod rod(V3 centre, V3 axis, double radius, double taper);
struct Meets { double s, t; V3 line; double apart, counts = 1; };       // where on one, where on the other, from the other to the one, how much it counts
int meeting(const Rod &a, const Rod &b, double margin, Meets out[5]);
int nearest(const Rod &a, const Rod &b, double reach, Meets out[5]);     // the same, the nearest first, and more only for two that lie along each other (solid.cpp)

// The bones in their order (Solid): which part of a body each is, and on which side (-1: neither).
constexpr int TRUNK_FROM = BONES-5, FIRST_SHIN = 2+BOOT_PARTS;       // pelvis, waist, ribs, chest, shoulders come last
constexpr Side side_of(int bone) { return bone < 2+A_HALF ? LEFT : RIGHT; }
constexpr int within(int bone) { return (bone-2)%A_HALF-BOOT_PARTS; }     // a half: boot < 0, shin, thigh, upper arm, forearm, hand
constexpr Zone zone_of(int bone)
{
    if (bone >= BONES) return AT_POST;
    if (bone < 2) return bone ? AT_NECK : AT_HEAD;
    if (bone >= TRUNK_FROM) return bone < TRUNK_FROM+2 ? AT_TORSO : AT_CHEST;
    const int i = within(bone);
    return i < 0 ? AT_FOOT : i == 0 ? AT_SHIN : i == 1 ? AT_THIGH : i < 4 ? AT_ARM : AT_HAND;
}
constexpr bool of_leg(int bone) { const Zone z = zone_of(bone); return z == AT_FOOT || z == AT_SHIN || z == AT_THIGH; }
constexpr bool of_arm(int bone) { const Zone z = zone_of(bone); return z == AT_ARM || z == AT_HAND; }
constexpr bool bare(int bone) { return !of_leg(bone) && bone < TRUNK_FROM; }       // heads, arms and hands
constexpr bool of_trunk(int bone) { return bone < 2 || (bone >= TRUNK_FROM && bone < BONES); }     // with neck and head
constexpr bool of_half(int bone) { return bone >= 2 && bone < TRUNK_FROM; }
constexpr int bone_of(Side side, int i) { return 2+A_HALF*side+BOOT_PARTS+i; }
constexpr double bending(int bone) { return bone >= BONES || of_leg(bone) ? 0 : bone == 0 ? 1.8 : bone == 1 ? 1.4 : bone < TRUNK_FROM+2 && bone >= TRUNK_FROM ? .5 : 1; }

struct Body { bool made = false; Person person; Solid solid; int many; Rod rod[BONES]; Posing held[2]; };        // not connected: only rods, without an axis (zones.cpp: spheres)
// The player's body at that moment; worked out again only if anything that says where it is has changed, and is not as ``spare`` has it,
// which it then changes places with. ``acting`` off: as if it did nothing with its limbs. Throws a Trouble if it can not be.
void pose(Body &body, const Player &p, double time, bool turned = true, bool connected = true, bool acting = true, Body *spare = nullptr);
void lay_out(Body &body, bool turned);                  // that of its person (zones.cpp)
void within_reach(const Player &p, double time, bool connected);        // throws one if a limb without joints of its own is swept out of reach or into the pitch
constexpr int name_of(int bone, bool connected)         // what each is called (physics/play.hpp: named)
{
    if (connected) return 3*zone_of(bone)+(bone >= 2 && bone < TRUNK_FROM ? 1+side_of(bone) : 0);
    const int part = bone ? (bone-1)%13 : 12; const Zone zones[] = {AT_FOOT, AT_FOOT, AT_SHIN, AT_SHIN, AT_THIGH, AT_THIGH, AT_ARM, AT_ARM, AT_ARM, AT_HAND, AT_TORSO, AT_TORSO, AT_CHEST};
    return !bone ? 3*AT_HEAD : 3*zones[part]+(part < 10 ? 1+(bone-1)/13 : 0);
}

struct Given { int one, other; V3 impulse, at; int parts[2]; double turns[2]; };       // on ``one`` from ``other`` (-1: a post), and what it turns each by
struct Speeds { double v[4]; };                         // x, y, up (off its feet), turning
struct Held { double pressed; V2 normal, point; double height, skin; };
struct Pair { int a, b; std::vector<Held> held; };
struct Group { int many = 0, at[BONES]; void add(int bone) { at[many++] = bone; } };
struct Parts { bool made = false; Group firm, limbs, legs, head; };

struct Press {
    int many; Player *players; const Player *before; const Limits *limits; const double *who, *rank, *heedless; double time, dt; V3 ball; const double *grips;
    std::vector<Body> now, was, posed; std::vector<Parts> parts;
    std::vector<std::vector<Push>> pushes; std::vector<std::vector<Caught>> caught; std::vector<std::vector<int>> near; std::vector<int> met;
    std::vector<V2> awaited, ready, bent; std::vector<double> turned; std::vector<bool> awaits, sets, turns; std::vector<std::array<int, 2>> noticed; std::vector<bool> known; std::vector<Pair> held;

    Press(int many, Player *players, const Player *before, const Limits *limits, const double *who, const double *rank, const double *heedless, double time, double dt, V3 ball, const double *grips);
    void run();
    const Body &body(int i) const { return now[i]; }    // as the press found it, straight: what bends out of the way is part of how deep two are pressed
    const Body &earlier(int i);                         // and a tick before
    V3 motion(int i, int bone, double s);               // of the surface: body, stride and foot action together
    int find(double number) const;                      // which player that is, or -1
    void notice(int one, int other);
    std::vector<Held> &holds(int a, int b);
    bool sweeps(int one, int bone, int rival) const;    // whether a leg goes with the slide that sweeps it
};

void tell(const Press &press);                          // keeps its pushes for Python to ask about (contacts.cpp)
void hurt(Press &press, int a, int bone, V3 at, int b, int other, V3 there, double speed);      // two that knock their bones together (contacts.cpp)

// Bars, holds and leans in with the arms (arms.cpp).
void turns_to_bar(const Press &press, const Player &p, double &waist, double &hips);
void use_arms(Press &press);
void leans_in(const Press &press, int which);

// Arms that something knocks, and what that does to the bodies (swings.cpp).
void swing_arms(Press &press);

// No body goes deeper into another than flesh gives (solid.cpp).
const std::vector<std::array<int, 2>> &own_pairs();     // which parts of one body can meet
bool off_feet(const Player &p, double time);
struct Post { Rod part[3]; };
const Post &goal(double x);
void keep_apart(Press &press, std::vector<Speeds> &speeds, std::vector<Given> &pushes);

// Necks, eyes and wrists (hands.cpp).
double look_round(const Player &p);
double braces(const Player &p);
void use_neck(Player &p, double dt, V3 ball);
void use_wrists(Player &p, const Solid &s, double time, double dt, bool on_ball);
