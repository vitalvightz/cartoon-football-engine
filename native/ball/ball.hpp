// The ball: its state, what it flies through and lands on, and what it meets. The Python in ball/ asks for these by name.
#pragma once
#include "constants.hpp"
#include "maths.hpp"
#include <vector>

struct Ball {                                           // ball/motion.py: BallState
    V3 at, velocity, spin; double ticks, fraction;      // fraction: of its last tick gone; 1 once that is whole
    double elapsed(double tick) const { return (ticks-1+fraction)*tick; }
    bool on_turf() const { return at.z <= BALL_RADIUS; }
};

// How much of its speed it keeps, by how fast it lands.
struct Rebound {
    static constexpr int MOST = 16; double many, table[2*MOST];
    double at(double speed) const;
};
struct World {                                          // the air, the pitch, the ball itself and how long a tick is
    V3 wind, gust; double period, density;
    double rolling_decel, restitution, friction, grip, sliding, spin_decay; Rebound anchors;
    double coefficient, bounce;                         // the ball's own drag coefficient (NaN: as measured), and its rebound over a normal one's
    double tick;
    bool windy() const { return dot(wind, wind) != 0 || dot(gust, gust) != 0; }
    V3 wind_at(double t) const { return wind+std::sin(TAU*t/period)*gust; }
    double drag(double speed) const;                    // per metre, as dense as the air is
    double rebound(double speed) const;                 // off the turf
};

double air_drag(double speed);
double wall_rebound(double speed);
struct Slowed { double speed, distance, time; };
// Slowed by a constant force and the air (its ``share`` of it) for ``dt``, to the ``floor`` speed, or until a slide is a roll: ``surface``
// is how fast its spin has its skin go (NaN: it rolls). Exact within each band of drag, so any split of ``dt`` gives the same motion.
Slowed slowed(double speed, double decel, double dt, const World &world, double share, double surface = NONE, double floor = 0);
double roll(Ball &ball, double dt, double when, const World &world);    // along the turf; how long it took, less than ``dt`` if it came to rest
void fly(V3 &at, V3 &velocity, V3 spin, double dt, double when, const World &world);
double launch_speed(double distance, double arrival, const World &world);

// Contacts (contact.cpp). A surface: from it to the ball, how fast its skin goes, and how heavy it is (infinite: it is fixed).
struct Surface { V3 normal, velocity; double restitution, friction, mass; };
double closing(const Ball &ball, V3 normal, V3 surface);        // how fast ball and surface come together where they touch; over 0 they do
void strike(Ball &ball, const Surface &surface, double tangential = 0);
constexpr int CONTACTS = 64;
struct Solved { double normal[CONTACTS]; V3 tangent[CONTACTS]; double iterations, converged, residual, scale; };
Solved strike_all(Ball &ball, const Surface *surfaces, int many, double tolerance, int most = 1000);
// The first of them, and the others only if it alone would leave the ball going into one.
void answer(Ball &ball, const Surface *surfaces, int many);
double along_bone(V3 point, V3 centre, V3 axis, double taper);
double sweep(V3 from, V3 to, V3 centre, double radius);         // share of the way at which a point meets a ball, NaN if never

// A part of a body, moving evenly from time 0: a ball, or round a bone from centre-axis to centre+axis (NaN: a ball).
struct Collider {
    V3 centre, velocity, swing, axis, turn, swing_turn; double radius, taper, from, until;
    bool bone() const { return given(axis.x); }
};
struct Meeting { double share; int which; double along; V3 normal; bool given() const { return which >= 0; } };    // where along its bone
Meeting first_meeting(V3 from, V3 to, double when, double dt, const Collider *zones, int many, bool cull = true);

// Lines and frames (bounds.cpp).
constexpr double GOAL_WIDTH = 7.32, GOAL_HEIGHT = 2.44;     // the clear opening
enum Happens { GROUND, GOAL_FRAME, TOUCHLINE, GOAL_LINE, GOAL, TARGET, PLAYER_CONTACT };
enum Exit { X_MIN, X_MAX, Y_MIN, Y_MAX, NOWHERE };
struct Hit { double share; V3 normal; Happens kind; bool given() const { return ::given(share); } };
Hit goal_frame(V3 from, V3 to, bool approaching = true);
Hit impact(V3 from, V3 to);
struct Leaves { double share; Happens kind; Exit side; bool given() const { return ::given(share); } };
bool scores(V3 from, V3 to, int team);
Leaves leaves(V3 from, V3 to);

// The ball through time (motion.cpp).
struct Event { double kind, side, time; V3 at; double which, along; V3 normal; };      // which: of the zones
struct Segment { double from, until; V3 start, end; };
struct Plane { double x, y, far; bool given() const { return ::given(far); } };
struct Asks { Plane target = {0, 0, NONE}; bool landing = false, ends = true, cull = true; };       // ends: at a line, a target or a player too
// To the end of its tick, or to where something ends it. False: too many contacts in one tick.
bool step(Ball &ball, const World &world, const Asks &asks, const Collider *zones, int many, std::vector<Event> &events, std::vector<Segment> *path = nullptr);
struct Path {
    Ball initial, final; std::vector<Segment> segments; std::vector<Event> events; double tick;
    double end() const { return segments.empty() ? final.elapsed(tick) : segments.back().until; }
    V3 at(double time) const;
    bool ends() const;                                  // at a line
};
bool at_rest(const Ball &ball, const World &world);
bool forecast(Path &path, const Ball &ball, int steps, const World &world);
V3 along(const Ball &initial, const Ball &final, const Segment *segments, int many, double tick, double time);

// Aiming it (delivery.cpp): on a 60 Hz probe through the same air, as if nothing were in the way.
double aim_speed(double distance, double direction, double elevation, double height, V3 spin, const World &world);
V2 flight_at(double distance, double speed, double elevation, double side, double top, double rise, double direction, const World &world);
