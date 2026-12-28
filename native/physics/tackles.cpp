// Whether a tackle met the other player: a foot, or a sliding body, on a leg, or a shoulder on a trunk.
#include "physics/play.hpp"

namespace {

bool leg(int name) { const Zone z = zone_in(name); return z == AT_FOOT || z == AT_SHIN || z == AT_THIGH; }
bool trunk(int name) { const Zone z = zone_in(name); return z == AT_TORSO || z == AT_CHEST; }

// A part from the start of a stretch of time to its end, and the box round all of that.
struct Moving {
    const Rod *from, *to; V3 low, high;
    Moving(const Rod &a, const Rod &b) : from(&a), to(&b)
    {
        const double r = std::max(a.radius+std::abs(a.taper), b.radius+std::abs(b.taper))+1e-9;
        const auto side = [r](double c, double u, double d, double v, double &lo, double &hi) { u = std::abs(u); v = std::abs(v); lo = std::min(c-u, d-v)-r; hi = std::max(c+u, d+v)+r; };
        side(a.centre.x, a.axis.x, b.centre.x, b.axis.x, low.x, high.x); side(a.centre.y, a.axis.y, b.centre.y, b.axis.y, low.y, high.y); side(a.centre.z, a.axis.z, b.centre.z, b.axis.z, low.z, high.z);
    }
    bool misses(const Moving &o) const { return high.x < o.low.x || low.x > o.high.x || high.y < o.low.y || low.y > o.high.y || high.z < o.low.z || low.z > o.high.z; }
    Rod at(double f) const { return rod(from->centre+f*(to->centre-from->centre), from->axis+f*(to->axis-from->axis), from->radius, from->taper); }
};

// When two parts first meet, as a share of the time, and where along each. Steps on by the gap left over the fastest it can close, as
// first_meeting (ball/contact.cpp) does.
bool parts_meet(const Moving &a, const Moving &b, double &f, double &s, double &t)
{
    const double fastest = apart(a.to->centre-a.from->centre, b.to->centre-b.from->centre)+apart(a.from->axis, a.to->axis)+apart(b.from->axis, b.to->axis);
    f = 0;
    for (int i = 0; i < 200; i++) {
        const Rod x = a.at(f), y = b.at(f); Meets meets[5]; double left = FAR;
        for (int k = 0, found = meeting(x, y, FAR, meets); k < found; k++)
            if (const double gap = meets[k].apart-x.thick(meets[k].s)-y.thick(meets[k].t); gap < left) { left = gap; s = meets[k].s; t = meets[k].t; }
        if (left == FAR) return false;
        if (left < 1e-9) return true;
        if (!fastest || f+left/fastest > 1) return false;
        f += left/fastest;
    }
    return false;
}

struct Challenge { double time, zone, relative, closing; V3 at, normal; double swing_start, lateral; };

}

// ``one`` tackles ``other`` from ``start`` to ``end``. By where a limb changes how it moves that is taken in pieces. Time NaN: they did not meet.
extern "C" int physics_challenge(const Player &one, const Player &one_after, const Player &other, const Player &other_after, const Limits &own, const Limits &others, double start, double end, bool shoulder, bool sliding, bool connected, Challenge &out)
{
    static thread_local Body bodies[4]; const Command &c = one.command; const Dive &d = one.dive; out.time = NONE;
    sliding = sliding && d.given() && d.slides;
    if (end <= start || (!shoulder && (!c.given() || c.kind == LEAN || c.action != TACKLE_CONTACT))) return FINE;
    const double ready = shoulder ? start : sliding ? d.launched_at : c.ready_at, finish = shoulder ? end : sliding ? d.ready_at() : c.end_at;
    // Twice nominal stature encloses every limb, lean and dive about the hip.
    if (ready >= end || finish <= start || size(one.place()-other.place()) > 2*(one.height+other.height)) return FINE;
    double cuts[POINTS+6]; int n = 0; const double lo = std::max(start, ready), hi = std::min(end, finish); const auto cut = [&](double t) { if (lo < t && t < hi) cuts[n++] = t; };
    cuts[n++] = lo; cuts[n++] = hi;
    if (!shoulder) for (int i = 0, parts = int(c.sweeps[0].points)-1; i <= parts; i++) cut(c.ready_at+i*c.sweeps[0].lasts/parts);
    if (sliding) { cut(d.landing_at); cut(d.ready_at()-d.rising()); }
    std::sort(cuts, cuts+n); n = int(std::unique(cuts, cuts+n)-cuts);
    try {
        for (int k = 0; k+1 < n && !given(out.time); k++) {
            const double from = cuts[k], to = cuts[k+1];
            const auto then = [&](Body &body, const Player &p, const Player &after, const Limits &limits, double t) {
                if (t == start || t == end) return pose(body, t == start ? p : after, t, true, connected);
                Player q = p; advance(q, start, t, limits); pose(body, q, t, true, connected);
            };
            then(bodies[0], one, one_after, own, from); then(bodies[1], one, one_after, own, to); then(bodies[2], other, other_after, others, from); then(bodies[3], other, other_after, others, to);
            const double over = to-from; double first = FAR;
            for (int i = 0; i < bodies[0].many; i++) {
                const int name = name_of(i, connected);
                if (!(shoulder ? trunk(name) : sliding ? leg(name) : name == foot_of(Side(int(c.sweeps[0].limb))))) continue;
                const Moving a(bodies[0].rod[i], bodies[1].rod[i]);
                for (int j = 0; j < bodies[2].many; j++) if (const int hit = name_of(j, connected); shoulder ? trunk(hit) : leg(hit)) {
                    const Moving b(bodies[2].rod[j], bodies[3].rod[j]); double f = 0, s = 0, t = 0;
                    if (a.misses(b)) continue;
                    if (connected && !parts_meet(a, b, f, s, t)) continue;
                    const V3 p = a.from->at(s)-b.from->at(t), q = a.to->at(s)-b.to->at(t);
                    if (!connected && (dot(q-p, p) >= 0 || !given(f = sweep(p, q, {}, a.from->radius+b.from->radius)))) continue;
                    const V3 gap = p+f*(q-p); const double far = size(gap), closing = far ? -dot(q-p, gap)/over/far : 0, at = from+f*over;
                    if (closing <= 0 || at >= first) continue;
                    first = at; const V2 faces = heading(other.at.facing);
                    out = {at, double(hit), size(q-p)/over, closing, b.from->at(t)+f*(b.to->at(t)-b.from->at(t)), (1/far)*gap, ready, size(flat(gap)) ? std::abs(faces.x*gap.y-faces.y*gap.x)/size(flat(gap)) : 0};
                }
            }
        }
    } catch (Trouble trouble) { return trouble; }
    return FINE;
}
