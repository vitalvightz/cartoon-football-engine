// The ball and the players on one clock, and what players do with it. The Python in physics/ asks for these by name.
#pragma once
#include "ball/ball.hpp"
#include "physics/press.hpp"
#include <vector>

// What a part of a body is called: a Zone and its side (0: neither, 1 left, 2 right). AT_POST: a body of no known part.
constexpr int named(Zone zone, int side = 0) { return 3*zone+side; }
constexpr Zone zone_in(int name) { return Zone(name/3); }
constexpr int foot_of(Side side) { return named(AT_FOOT, 1+side); }
constexpr int CONTROLLED = PLAYER_CONTACT+1;            // a Happens too: somebody has the ball under control, its side a Keeps
enum Keeps { HELD, MOVING, RETAINED };

// A part of a body against the ball: whose and which, from it to the ball, how fast its skin goes, how heavy it may be, and what it means to do.
struct Touch { double who, name; V3 normal, velocity; V2 masses; double quality, action; };
struct Happening {
    double kind, side, time; V3 at; Touch touch; V3 swing; double along; std::vector<Touch> beside;     // beside: what else touches the ball just then
    bool ends() const { return kind > GOAL_FRAME; }
    bool meets() const { return kind == PLAYER_CONTACT; }
    bool does(Action action) const { return touch.action == action; }
    bool settles() const { return does(FOOT_CONTROL) || does(SOLE_CONTROL) || does(GROUND_RECEIVE) || does(DRIBBLE_TOUCH) || does(TACKLE_CONTACT); }
};
struct Struck { int who, name; double when; };          // a part the ball has just been hit by, and when (NaN: before all this)
struct Used { int who, name; double ready_at; };        // an action that has had its one touch

struct Mark { int who, name; double quality, action; };
// A body through a tick, as the ball may meet it.
struct Swept {
    double from = NONE, until = NONE; bool whole = false; Player after; Body first, last, idle[2];       // whole: in one piece
    std::vector<Collider> zones; std::vector<Mark> marks;
    bool covers(double start, double end) const { return std::abs(start-from) < 1e-9 && std::abs(end-until) < 1e-9; }
};

struct Without { std::vector<char> players; const std::vector<Struck> *parts = nullptr; };      // whom, and what of them, the ball passes through
struct Rules { bool bodies = true, cull = true, landing = false; Plane target = {0, 0, NONE}; const Collider *more = nullptr; int many = 0; };    // more: loose parts to meet

struct Play {
    World world; Ball ball; double origin; bool connected; double grips[4]; Limits limits;       // limits: shared; own: with what is the player's own
    std::vector<Player> players, starts; std::vector<Limits> own; std::vector<double> who, rank, heedless;      // starts: as they set off, those without a stride yet
    std::vector<Happening> events;                      // of the last tick
    std::vector<Player> before; Ball ball_before;       // and what it was before that
    std::vector<Swept> swept; std::vector<Body> bodies;

    int many() const { return int(players.size()); }
    double now() const { return origin+ball.elapsed(world.tick); }
    const Body &body(int i, double time) { Body &b = bodies[i]; pose(b, players[i], time, true, connected); return b; }
    const Swept &sweep(int i, double start, double end);
    void changed(int i) { swept[i].from = NONE; }       // the player is not as it was swept
    void alone(const Play &play, int i, const Player &p);       // only that player of another, as ``p``
    // tick.cpp
    void tick(const Without &without, const Rules &rules = {});
    // touch.cpp
    bool touching(int i, double time);
    void let_go(std::vector<char> &excluded, double time);
    void still_struck(std::vector<Struck> &struck, double time);
    std::vector<Touch> beside(const Happening &event);
    // possession.cpp
    bool contested(int key, double time);
    bool playable() const;
    bool retains(int i, int foot, double time);
    void resolve(const Happening &event, double bound, double time);
    bool capture(const Happening &event, double time, int team);
    bool rests() const;
    bool live_pass(Without without, int most, bool stop_at_rest, Happening &event, std::vector<Happening> *impacts = nullptr);
    bool contact_response(Happening contact, double bound, Without without, int most, const int *teams, Happening &terminal, std::vector<Happening> &impacts);
};
constexpr double BOUNCES = .55;                         // provisional: how much of its speed a ball keeps off a body
V2 mass_range(int name);                                // how heavy that part may be against the ball, kg
extern void (*watcher)(const Play &);                   // sees every tick, for tests and drawings (calls.cpp)
Happening consume(Happening event, const Play &play, std::vector<Used> &used);
void struck_now(std::vector<Struck> &struck, int who, int name, double when);
inline bool named_by(const Command &c, int name)        // whether its action is with that part
{
    if (c.kind == LEAN) return name == named(Zone(int(c.action)), given(c.thigh) ? 1+int(c.thigh) : 0);
    for (const Sweep &sweep : c.sweeps) if (given(sweep.limb) && name == named(sweep.limb < 2 ? AT_FOOT : AT_HAND, 1+int(sweep.limb)%2)) return true;
    return false;
}
