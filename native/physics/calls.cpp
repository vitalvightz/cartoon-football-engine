// What Python asks of the ball and the players together (physics/play.py). It hands over a Scene, and reads back what came of it with
// physics_came: the ball, the players, and rows of what happened.
#include "physics/plans.hpp"

void (*watcher)(const Play &) = nullptr;

namespace {

struct Scene {
    int many; const Player *const *players, *const *starts; const Limits *const *own; const Limits *limits; const World *world; const Ball *ball; const double *who, *rank, *heedless, *grips;
    double origin; bool connected; const char *excluded;
};

thread_local Play play;
thread_local std::vector<double> rows;
void (*onlooker)() = nullptr;
thread_local const Play *observed = nullptr;

Play &set(const Scene &s)
{
    Play &p = play; const int n = s.many; rows.clear(); p.events.clear();
    p.world = *s.world; p.ball = *s.ball; p.origin = s.origin; p.connected = s.connected; p.limits = *s.limits; std::copy_n(s.grips, 4, p.grips);
    p.players.resize(n); p.starts.resize(n); p.own.resize(n); p.swept.resize(n); p.bodies.resize(n);
    for (int i = 0; i < n; i++) { p.players[i] = *s.players[i]; p.starts[i] = *s.starts[i]; p.own[i] = *s.own[i]; p.changed(i); }
    p.who.assign(s.who, s.who+n); p.rank.assign(s.rank, s.rank+n); p.heedless.assign(s.heedless, s.heedless+n);
    return p;
}
Without left_out(const Scene &s) { return {{s.excluded, s.excluded+s.many}, nullptr}; }
std::vector<Struck> struck_rows(const double *row, int many)        // who, which part, when
{
    std::vector<Struck> out;
    for (int i = 0; i < many; i++, row += 3) out.push_back({int(row[0]), int(row[1]), row[2]});
    return out;
}

// A happening as numbers: all of it but what is beside, how many of those there are, and each.
constexpr int PLAIN_ROW = (sizeof(Happening)-sizeof(std::vector<Touch>))/sizeof(double), TOUCH_ROW = sizeof(Touch)/sizeof(double);
void put(const Happening &h)
{
    const double *v = &h.kind, *t = reinterpret_cast<const double *>(h.beside.data());
    rows.insert(rows.end(), v, v+PLAIN_ROW); rows.push_back(double(h.beside.size())); rows.insert(rows.end(), t, t+TOUCH_ROW*h.beside.size());
}
void put(const std::vector<Happening> &all) { rows.push_back(double(all.size())); for (const Happening &h : all) put(h); }
Happening taken(const double *v)
{
    Happening h; std::copy_n(v, PLAIN_ROW, &h.kind); h.beside.resize(size_t(v[PLAIN_ROW]));
    std::copy_n(v+PLAIN_ROW+1, TOUCH_ROW*h.beside.size(), reinterpret_cast<double *>(h.beside.data()));
    return h;
}

template<class Act> int tried(Act act) { try { act(); } catch (Trouble trouble) { return trouble; } return FINE; }

}

extern "C" {

void physics_watch(void (*asks)()) { onlooker = asks; watcher = nullptr; if (asks) watcher = [](const Play &p) { observed = &p; onlooker(); }; }
// For what watches: how the last tick began and ended.
int physics_seen(Ball &before, Player *was, Ball &ball, Player *now, double &origin, const double **out, double *who)
{
    const Play &p = *observed;
    before = p.ball_before; ball = p.ball; origin = p.origin;
    std::copy(p.before.begin(), p.before.end(), was); std::copy(p.players.begin(), p.players.end(), now);
    std::copy(p.who.begin(), p.who.end(), who);
    rows.clear(); put(p.events); *out = rows.data();
    return p.many();
}

void physics_came(Ball &ball, Player *out, const double **happened) { ball = play.ball; std::copy(play.players.begin(), play.players.end(), out); *happened = rows.data(); }

int physics_tick(const Scene &s, bool bodies, bool cull, bool landing, const Plane &target, const double *struck, int many, const Collider *more, int loose)
{
    return tried([&] {
        Play &p = set(s); const std::vector<Struck> hits = struck_rows(struck, many); Without without = left_out(s); without.parts = &hits;
        p.tick(without, {bodies, cull, landing, target, more, loose}); rows.clear(); put(p.events);
    });
}

int physics_live_pass(const Scene &s, int most, bool stop_at_rest)
{
    return tried([&] {
        Play &p = set(s); Happening event; std::vector<Happening> impacts; const bool ended = p.live_pass(left_out(s), most, stop_at_rest, event, &impacts);
        rows.clear(); put(ended ? std::vector<Happening>{event} : std::vector<Happening>{}); put(impacts);
    });
}

int physics_receive(const Scene &s, double delay, const double *miss)
{
    return tried([&] {
        Play &p = set(s);
        receive(p, 0, p.players[0], delay, miss);
        rows.clear(); rows.push_back(0);
    });
}

// ``goal`` null: only push it along. ``place``: from where the touch could be made if not from here (NaN: it needs none, or can not be).
int physics_carry_touch(const Scene &s, const V2 &direction, double quality, double delay, double duration, double swing_limit, const V2 *goal, Place &place)
{
    return tried([&] { Play &p = set(s); carry_touch(p, p.players[0], p.own[0], direction, quality, delay, duration, swing_limit, goal, place); rows.push_back(0); });
}
int physics_carry_on(const Scene &s, const V2 &direction, const V2 &goal, double quality, double delay, double duration, bool running)
{
    return tried([&] { Play &p = set(s); carry_on(p, 0, direction, goal, quality, delay, duration, running, p.players[0]); rows.push_back(0); });
}
int physics_follow_ball(const Scene &s, double until, double facing, double start)
{
    return tried([&] { Play &p = set(s); follow_ball(p.players[0], p.ball, until, facing, start, p.origin, p.world, p.connected); rows.push_back(0); });
}

int physics_left_with(const Scene &s, double until, double &out)
{
    return tried([&] {
        Play &p = set(s);
        std::vector<Struck> struck;
        std::vector<Used> used;
        while (p.now() < until) {
            p.still_struck(struck, p.now());
            p.tick({{}, &struck});
            for (const Happening &event : p.events) if (event.meets()) {
                p.resolve(consume(event, p, used), .5, p.now());
                struck_now(struck, int(event.touch.who), int(event.touch.name), p.ball.elapsed(p.world.tick));
            }
        }
        out = size(flat(p.ball.at)-p.players[0].place());
    });
}

int physics_pursue(const Scene &s, const Candidate *candidates, const double *rank, int most, bool teams, int receiver, bool run)
{
    return tried([&] {
        Play &p = set(s);
        std::copy_n(rank, s.many, p.rank.begin());
        pursue(p, candidates, most, teams, receiver);
        // Keep the shared clock's original contact order, independent of the planner's key order.
        std::copy_n(s.rank, s.many, p.rank.begin());
        rows.clear();
        Happening event;
        if (run && p.live_pass(left_out(s), most, false, event)) { rows.push_back(1); put(event); }
        else rows.push_back(0);
    });
}

// ``teams``: whose box each player may handle the ball in, -1 for none.
int physics_contact_response(const Scene &s, const double *contact, double bound, int most, const int *teams)
{
    return tried([&] {
        Play &p = set(s); Happening terminal; std::vector<Happening> impacts; const bool ended = p.contact_response(taken(contact), bound, left_out(s), most, teams, terminal, impacts);
        rows.clear(); put(ended ? std::vector<Happening>{terminal} : std::vector<Happening>{}); put(impacts);
    });
}

// Which of the excluded still touch the ball.
int physics_overlapping(const Scene &s, char *out)
{
    return tried([&] { Play &p = set(s); std::vector<char> left = left_out(s).players; p.let_go(left, p.now()); std::copy(left.begin(), left.end(), out); });
}
int physics_still_struck(const Scene &s, const double *struck, int many, char *out)
{
    return tried([&] {
        Play &p = set(s);
        for (int i = 0; i < many; i++) { std::vector<Struck> one = struck_rows(struck+3*i, 1); p.still_struck(one, p.now()); out[i] = !one.empty(); }
    });
}
int physics_resolve(const Scene &s, const double *contact, double bound, double time, Ball &out) { return tried([&] { Play &p = set(s); p.resolve(taken(contact), bound, time); out = p.ball; }); }
int physics_retains(const Scene &s, int who, int foot, double time, bool &out) { return tried([&] { out = set(s).retains(who, foot, time); }); }

}
