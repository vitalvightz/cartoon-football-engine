// A body through a tick, which of its parts touch the ball, and letting go.
#include "physics/play.hpp"

namespace {

constexpr double RELEASE = RELEASE_TOLERANCE;

struct Spot { V3 centre, velocity; double radius; };
// The ball round the bone that a part has nearest to a point at a moment.
Spot nearest(const Collider &z, V3 point, double time)
{
    const V3 centre = z.centre+time*z.velocity;
    if (!z.bone()) return {centre, z.velocity, z.radius};
    const V3 axis = z.axis+time*z.turn; const double s = along_bone(point, centre, axis, z.taper);
    return {centre+s*axis, z.velocity+s*z.turn, z.radius+s*z.taper};
}

// Linear sweeps of every part through the tick, split where an action or a dive changes how it moves. Places are as of time 0.
void sweep_body(Swept &out, const Player &p, const Limits &limits, double start, double end, double origin, bool connected)
{
    out.from = start; out.until = end; out.zones.clear(); out.marks.clear();
    const Command &c = p.command; const Dive &d = p.dive; double cuts[POINTS+8]; int n = 0; const auto cut = [&](double t) { if (start < t && t < end) cuts[n++] = t; };
    cuts[n++] = start;
    if (d.given()) { cut(d.launched_at); cut(d.landing_at); cut(d.ready_at()); if (d.slides) cut(d.ready_at()-d.rising()); }
    if (c.given()) for (int i = 0, parts = c.kind == LEAN ? 2 : int(c.sweeps[0].points)-1; i <= parts; i++) cut(c.ready_at+i*(c.end_at-c.ready_at)/parts);
    cuts[n++] = end; std::sort(cuts, cuts+n); n = int(std::unique(cuts, cuts+n)-cuts); out.whole = n == 2;
    Player now = p;
    for (int k = 0; k+1 < n; k++) {
        const double lo = cuts[k], hi = cuts[k+1], dt = hi-lo, from = lo-origin, until = hi-origin, mid = (lo+hi)/2;
        out.after = now; advance(out.after, lo, hi, limits);
        // Cuts a rounding error apart are one moment: dividing by them gives no speed.
        if (dt < 1e-9 || until <= from) { now = out.after; continue; }
        const bool active = c.at(mid), sliding = d.given() && d.slides && d.launched_at <= mid && mid < d.ready_at()-d.rising() && c.given() && c.kind != LEAN && c.action == TACKLE_CONTACT;
        pose(out.first, now, lo, true, connected, true, &out.last); pose(out.last, out.after, hi, true, connected);
        if (active) { pose(out.idle[0], now, lo, true, connected, false); pose(out.idle[1], out.after, hi, true, connected, false); }
        for (int i = 0; i < out.first.many; i++) {
            const Rod &a = out.first.rod[i], &b = out.last.rod[i]; const double rate = 1/dt; const bool bone = connected; Collider z = {};
            z.velocity = rate*(b.centre-a.centre); z.centre = a.centre-from*z.velocity; z.radius = a.radius; z.from = from; z.until = until;
            if (bone) { z.turn = rate*(b.axis-a.axis); z.axis = a.axis-from*z.turn; z.taper = a.taper; } else z.axis = {NONE, NONE, NONE};
            if (active) {
                const Rod &u = out.idle[0].rod[i], &v = out.idle[1].rod[i];
                z.swing = z.velocity-rate*(v.centre-u.centre);
                if (bone) z.swing_turn = z.turn-rate*(v.axis-u.axis);
            }
            const int name = name_of(i, connected); const bool means = (active || sliding) && named_by(c, name);
            out.zones.push_back(z); out.marks.push_back({-1, name, means ? c.quality : NONE, means && c.kind != LEAN ? c.action : NONE});
        }
        now = out.after;
    }
}

}

const Swept &Play::sweep(int i, double start, double end)
{
    Swept &s = swept[i];
    if (!s.covers(start, end)) sweep_body(s, players[i], own[i], start, end, origin, connected);
    return s;
}

// Whether any part of a player that is swept over the next tick touches the ball.
bool Play::touching(int i, double time)
{
    for (const Collider &z : sweep(i, time, time+world.tick).zones) {
        const Spot spot = nearest(z, ball.at, time-origin);
        if (apart(ball.at, spot.centre)-spot.radius <= BALL_RADIUS+RELEASE) return true;
    }
    return false;
}

// Players left out whole (a kicker at launch) are so for as long as their bodies touch the ball.
void Play::let_go(std::vector<char> &excluded, double time) { for (int i = 0; i < int(excluded.size()); i++) if (excluded[i]) excluded[i] = touching(i, time); }

// The body parts just hit that still overlap the ball. Skipping them suppresses numerical rediscovery of a contact already resolved. The
// player's other parts meet the ball as ever, and so does this one once it closes on the ball faster than the release tolerance per tick,
// but never at the very instant it was resolved.
void Play::still_struck(std::vector<Struck> &struck, double time)
{
    const auto free = [&](const Struck &hit) {
        const Swept &s = sweep(hit.who, time, time+world.tick); bool near = false, closes = false;
        for (size_t n = 0; n < s.zones.size(); n++) if (s.marks[n].name == hit.name) {
            const Spot spot = nearest(s.zones[n], ball.at, time-origin); const V3 off = ball.at-spot.centre; const double far = size(off);
            if (far-spot.radius > BALL_RADIUS+RELEASE) continue;
            near = true; closes = closes || (far && closing(ball, (1/far)*off, spot.velocity)*world.tick > RELEASE);
        }
        return !near || (closes && hit.when != ball.elapsed(world.tick));
    };
    struck.erase(std::remove_if(struck.begin(), struck.end(), free), struck.end());
}

void struck_now(std::vector<Struck> &struck, int who, int name, double when)
{
    for (Struck &hit : struck) if (hit.who == who && hit.name == name) { hit.when = when; return; }
    struck.push_back({who, name, when});
}

V2 mass_range(int name)
{
    const Zone zone = zone_in(name) == AT_POST ? AT_TORSO : zone_in(name);
    return {EFFECTIVE_MASS_RANGES[2*zone], EFFECTIVE_MASS_RANGES[2*zone+1]};
}

// Other parts of bodies touching the ball at a contact, excluded ones too. The contact solver resolves them together with its own part, so a
// ball held between two limbs is not pushed through one by the other.
std::vector<Touch> Play::beside(const Happening &event)
{
    static thread_local Swept s; std::vector<Touch> found; const double at = origin+event.time;
    for (int i = 0; i < many(); i++) {
        // Twice nominal stature encloses every limb, lean and dive about the hip.
        if (size(players[i].place()-flat(event.at)) > std::min(4.5, 2*players[i].height+2*BALL_RADIUS)) continue;
        sweep_body(s, players[i], own[i], at, at+world.tick, origin, connected);
        for (size_t n = 0; n < s.zones.size(); n++) {
            const Mark &mark = s.marks[n];
            if (event.touch.who == i && event.touch.name == mark.name) continue;
            const Spot spot = nearest(s.zones[n], event.at, event.time); const V3 off = event.at-spot.centre; const double far = size(off);
            if (far > 0 && far <= BALL_RADIUS+spot.radius+RELEASE) found.push_back({double(i), double(mark.name), (1/far)*off, spot.velocity, mass_range(mark.name), mark.quality, mark.action});
        }
    }
    return found;
}

// One deliberate impulse per limb command (measured contact ~10 ms). Later contacts from the same, already used command are passive. The command
// is identified by player, part and start time, because the swept tick can label a contact after the command itself has expired.
Happening consume(Happening event, const Play &play, std::vector<Used> &used)
{
    if (!event.meets() || !given(event.touch.action)) return event;
    const int who = int(event.touch.who); const Command *c = who >= 0 && who < play.many() && play.players[who].command.given() ? &play.players[who].command : nullptr;
    const Used now = {who, int(event.touch.name), c ? c->ready_at : NONE};
    for (Used &was : used) if (was.who == who) {
        if (!c || (was.name == now.name && was.ready_at == now.ready_at)) event.touch.quality = event.touch.action = NONE;
        else was = now;
        return event;
    }
    used.push_back(now);
    return event;
}
