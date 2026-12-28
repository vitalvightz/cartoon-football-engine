// A prototype, used by nothing in the engine: a pushed limb that swings back by its own mass and tension.
//
//     limb_spring PLAYERS TICKS          times it; limb_spring.py holds the same code against MuJoCo
//
// The limb's four joints (three at its root, one hinge) are masses on springs, solved together, with the spring taken at the end of the tick: so in a still pose it
// can add no energy however long the tick (Baraff & Witkin 1998; Catto 2011; Jolt's SpringPart.h). Each bone is two points, as heavy to push and to turn as it is;
// stepping the points and not the joints' speeds takes in what the pose's own movement does to the limb. What of a blow the limb does not carry, the body has.
// Two simpler forms were tried and do not pass (docs/PHYSICS_LIBRARY_INVESTIGATION.md, 3.8): the end alone on a spring, and joints that know only the pose.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>

struct V { double x, y, z; };
static V operator+(V a, V b) { return {a.x+b.x, a.y+b.y, a.z+b.z}; }
static V operator-(V a, V b) { return {a.x-b.x, a.y-b.y, a.z-b.z}; }
static V operator*(double s, V a) { return {s*a.x, s*a.y, s*a.z}; }
static double dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static V cross(V a, V b) { return {a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
struct Bone { double mass; V centre; double across, along; V axis; };       // kg, m, kg m^2 about its centre across and along itself, its way (a unit)
struct Limb
{
    V root, middle, end, hinge; Bone upper, lower; double root_holds, middle_holds, damped;       // the hinge's axis; N m/rad; share of critical
    V edge[4]; double least[4]; int either; double bends[2], stops;     // where its joints end: the upper bone's way along each edge no less than this (of the first two either will do, where they are over half a turn apart); how far the hinge may still turn each way; N m/rad past it (0: they do not end)
};
struct Whole { double mass; V centre, turns_by[3]; };      // the whole body with its limb: kg, m, and its inertia's inverse, by rows
struct Swing { double off[4], rate[4]; V at[4], going[4], from[4], pace[4], spun[2]; };        // the joints' offsets and speeds; where the pose has the four points and how they go; how far off it they are, and how fast that changes; what each bone's turning about itself carries (a way of its own, that turns with the bone)
struct Feel { V at[4], set[4], goes[4][4], moves[4], struck[4], twists[4]; double weighs[4], mass[4][4], holds[4][4], damps[4], load[4]; V axis[4], way[2]; double spins[2]; };      // goes, moves: what a point, or the end, does for each joint's speed

// The limb turned out of its pose by its joints: its three ends, and the axes its joints now turn about. The root's offset is one turn (its way the axis, its length the
// angle); its axes are how that turn changes with each part of it (the left Jacobian of SO(3): Sola 2018, arXiv 1812.01537, eq. 145), so a push does the work the shape shows.
struct Shape { V at[3], axis[4]; double c[5]; V by; };
static V turned(V w, V a, double c1, double c2) { const V x = cross(w, a); return a+c1*x+c2*cross(w, x); }
static V upper(const Shape &s, V a) { return turned(s.by, a, s.c[0], s.c[1]); }
static V lower(const Shape &s, V a) { return turned(s.axis[3], upper(s, a), s.c[3], s.c[4]); }
static Shape shape(const Limb &l, const double (&off)[4])
{
    Shape s; s.by = {off[0], off[1], off[2]}; const double q = dot(s.by, s.by), r = std::sqrt(q); const bool some = r > 1e-3;
    s.c[0] = some ? std::sin(r)/r : 1-q/6; s.c[1] = some ? (1-std::cos(r))/q : .5-q/24; s.c[2] = some ? (1-s.c[0])/q : 1./6; s.c[3] = std::sin(off[3]); s.c[4] = 1-std::cos(off[3]);
    const V e[3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}; for (int i = 0; i < 3; i++) s.axis[i] = turned(s.by, e[i], s.c[1], s.c[2]);
    s.axis[3] = upper(s, l.hinge); s.at[0] = l.root; s.at[1] = l.root+upper(s, l.middle-l.root); s.at[2] = s.at[1]+lower(s, l.end-l.middle); return s;
}

// What a limb is to its joints in the pose it is in: the root about x, y and z, then the hinge. The pose has been followed for some ticks, or has just been taken up.
static Feel felt(const Limb &l, Swing &s, bool followed, double gravity, double dt)
{
    const Shape now = shape(l, s.off); const V axis[4] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, l.hinge}; Feel f = {};
    for (int i = 0; i < 4; i++) { f.axis[i] = now.axis[i]; f.moves[i] = f.struck[i] = cross(now.axis[i], now.at[2]-now.at[i/3]); f.holds[i][i] = i < 3 ? l.root_holds : l.middle_holds; }
    for (int p = 0; p < 4; p++) {
        const Bone &b = p < 2 ? l.upper : l.lower; const int joints = p < 2 ? 3 : 4; const double m = f.weighs[p] = .5*b.mass; const V posed = b.centre+(p%2 ? 1 : -1)*std::sqrt(b.across/b.mass)*b.axis;
        f.at[p] = p < 2 ? l.root+upper(now, posed-l.root) : now.at[1]+lower(now, posed-l.middle); f.set[p] = f.at[p]-posed; const V way = f.way[p/2] = p < 2 ? upper(now, b.axis) : lower(now, b.axis); f.spins[p/2] = b.along;
        const V going = followed ? (1/dt)*(posed-s.at[p]) : V{}, pull = V{0, 0, gravity}+(followed ? (1/dt)*(going-s.going[p]) : V{}); s.at[p] = posed; s.going[p] = going;
        V lifts[4]; double along[4];
        for (int i = 0; i < joints; i++) {
            const V goes = f.goes[p][i] = cross(now.axis[i], f.at[p]-now.at[i/3]); lifts[i] = m*cross(goes, pull); along[i] = dot(way, now.axis[i]); f.twists[i] = f.twists[i]+.5*b.along*along[i]*way;
            f.load[i] -= m*dot(goes-cross(axis[i], posed-(i < 3 ? l.root : l.middle)), pull);        // the pose's own muscles hold the limb as posed; out of it, it is pulled by what they do not
            for (int j = 0; j <= i; j++) { const double pulls = i == 3 ? dot(now.axis[j], lifts[i]) : .5*(dot(now.axis[j], lifts[i])+dot(now.axis[i], lifts[j])); f.mass[i][j] += m*dot(goes, f.goes[p][j])+.5*b.along*along[i]*along[j]; f.holds[i][j] += pulls; f.load[i] += pulls*s.off[j]; if (i != j) f.load[j] += pulls*s.off[i]; }
        }
    }
    for (int i = 0; i < 4; i++) { f.damps[i] = 2*l.damped*std::sqrt((i < 3 ? l.root_holds : l.middle_holds)*f.mass[i][i]); for (int j = 0; j < i; j++) { f.mass[j][i] = f.mass[i][j]; f.holds[j][i] = f.holds[i][j]; } }
    return f;
}

// The same in the air, where the limb moves the body: what the body takes up, the joints need not (the rest of the whole's mass matrix, reduced).
static void let_go(Feel &f, const Limb &l, const double (&off)[4], const Whole &w)
{
    V carries[4] = {}, round[4], by[4];
    for (int i = 0; i < 4; i++) { round[i] = f.twists[i]; for (int p = 0; p < 4; p++) { carries[i] = carries[i]+f.weighs[p]*f.goes[p][i]; round[i] = round[i]+f.weighs[p]*cross(f.at[p]-w.centre, f.goes[p][i]); } by[i] = {dot(w.turns_by[0], round[i]), dot(w.turns_by[1], round[i]), dot(w.turns_by[2], round[i])}; }
    for (int i = 0; i < 4; i++) { f.struck[i] = f.moves[i]-(1/w.mass)*carries[i]-cross(by[i], shape(l, off).at[2]-w.centre); for (int j = 0; j < 4; j++) f.mass[i][j] -= dot(carries[i], carries[j])/w.mass+dot(round[i], by[j]); }
}

// a x = b by Cholesky, from a's lower half: a is made its own root (false if it is not positive), and then b, x.
static bool root(double (&a)[4][4])
{
    for (int j = 0; j < 4; j++) for (int i = j; i < 4; i++) { double v = a[i][j]; for (int k = 0; k < j; k++) v -= a[i][k]*a[j][k]; if (i == j && !(v > 0)) return false; a[i][j] = i == j ? std::sqrt(v) : v/a[j][j]; }
    return true;
}
static void through(const double (&a)[4][4], double (&b)[4])
{
    for (int i = 0; i < 4; i++) { for (int k = 0; k < i; k++) b[i] -= a[i][k]*b[k]; b[i] /= a[i][i]; }
    for (int i = 3; i >= 0; i--) { for (int k = i+1; k < 4; k++) b[i] -= a[k][i]*b[k]; b[i] /= a[i][i]; }
}
static bool solve(double (&a)[4][4], double (&b)[4]) { if (!root(a)) return false; through(a, b); return true; }
static V total(const V (&of)[4], const double (&j)[4]) { return j[0]*of[0]+j[1]*of[1]+j[2]*of[2]+j[3]*of[3]; }

// What presses on the limb: a ball, that goes its way but for that (or, without mass, stays: its own trunk).
struct Presser { V at, goes; double mass, radius; };
struct Flesh { double stiffness, damping, settled, allows, grip; };       // N/m; N s/m once this deep (m), less before, as the engine's push_apart has it; what is let be (m); how it holds sideways, of what presses
// One push, along what each joint does for it: a presser's on the flesh, or the end of a joint's range (then by is none, and it is N m, rad). normal: the way the limb is pushed; closes: how fast the
// presser comes at where the pose has the limb; gives: what the joints do for a push; then the same across it, two ways, for what rubs.
struct Row { double moves[4], gives[4], closes, light, impulse; V way; };
struct Touch { Presser *by; Flesh flesh; double depth; Row push, rub[2]; double both; };      // both: what a rub one way does the other way
constexpr int TOUCHES = 9;

// Every push at once with the joints' springs, none ever pulling (projected Gauss-Seidel), each a spring and damper taken at the end of the tick: Catto's soft contact. What rubs
// stops the slip, by no more than its grip on what presses (Coulomb).
static void press(const Swing &s, const double (&a)[4][4], double (&off)[4], Touch *touches, int many, double dt)
{
    double damps[TOUCHES];
    const auto speed = [&](const Touch &t, const Row &r) { double v = r.closes+(t.by ? dot(t.by->goes, r.way) : 0); for (int i = 0; i < 4; i++) v -= r.moves[i]*(off[i]-s.off[i])/dt; return v; };
    const auto give = [&](Touch &t, Row &r, double more) { r.impulse += more; for (int i = 0; i < 4; i++) off[i] += dt*more*r.gives[i]; if (t.by && t.by->mass) t.by->goes = t.by->goes-(more/t.by->mass)*r.way; };
    const auto ready = [&](const Touch &t, Row &r) { for (int i = 0; i < 4; i++) r.gives[i] = r.moves[i]; through(a, r.gives); r.light = t.by && t.by->mass ? 1/t.by->mass : 0; for (int i = 0; i < 4; i++) r.light += r.moves[i]*r.gives[i]; r.impulse = 0; };
    for (int n = 0; n < many; n++) {
        Touch &t = touches[n]; ready(t, t.push); if (t.flesh.grip) { for (Row &r : t.rub) ready(t, r); t.both = 0; for (int i = 0; i < 4; i++) t.both += t.rub[0].moves[i]*t.rub[1].gives[i]; }
        damps[n] = t.flesh.damping*std::clamp((t.depth+.5*dt*speed(t, t.push))/t.flesh.settled, 0., 1.);
    }
    // Until they agree: a light arm between two bodies takes many rounds, and left short of it the bodies come through (seen: energy up 70% at 240 Hz after 12).
    double most = 1, change = 1;
    for (int round = 0; round < 500 && change > 1e-5*most; round++) { most = change = 0; for (int n = 0; n < many; n++) {
        Touch &t = touches[n]; Row &p = t.push; const double v = speed(t, p), k = t.flesh.stiffness, holds = dt*(k*(t.depth-t.flesh.allows+dt*v)+damps[n]*v);
        const double more = std::max(0., p.impulse+(holds-p.impulse)/(1+dt*(dt*k+damps[n])*p.light))-p.impulse; give(t, p, more);
        most = std::max(most, p.impulse); change = std::max(change, std::abs(more));
        if (!t.flesh.grip || (!p.impulse && !t.rub[0].impulse && !t.rub[1].impulse)) continue;
        // What is left to stop is x, y; rubs stop it all if they can, and else are as hard as they may be and straight against the slip that is left: (what they do + a) rubs = x, y for the a that makes them so (Newton).
        Row &one = t.rub[0], &two = t.rub[1]; const double x = speed(t, one)+one.light*one.impulse+t.both*two.impulse, y = speed(t, two)+two.light*two.impulse+t.both*one.impulse, limit = t.flesh.grip*p.impulse; double u = 0, w = 0;
        if (limit > 0) for (double slips = 0, turn = 0; turn < 8; turn++) {
            const double A = one.light+slips, C = two.light+slips, D = A*C-t.both*t.both; u = (C*x-t.both*y)/D; w = (A*y-t.both*x)/D; const double size = std::hypot(u, w);
            if (size <= limit*(1+1e-9)) break;
            slips += size*size*D/(C*u*u-2*t.both*u*w+A*w*w)*(size/limit-1);
        }
        for (const auto &[r, to] : {std::pair<Row *, double>{&one, u}, {&two, w}}) { const double more_ = to-r->impulse; give(t, *r, more_); change = std::max(change, std::abs(more_)); }
    } }
}

// Where the joints end, as pushes on them: those near it. ``turns``: how fast they may be going (rad a tick).
static int ends(const Limb &l, const Shape &now, const Swing &s, double turns, Touch *out)
{
    if (!l.stops) return 0;
    int many = 0; const Flesh stop = {l.stops, l.stops*(700./15000), .05, 0, 0};       // the damping in flesh's own proportion (ASSUMED)
    const auto add = [&](double depth, const double (&moves)[4]) { if (depth < -turns) return; Touch t = {}; t.flesh = stop; t.depth = depth; for (int i = 0; i < 4; i++) t.push.moves[i] = moves[i]; out[many++] = t; };
    const V along = now.at[1]-now.at[0], way = (1/std::sqrt(dot(along, along)))*along; double deep[4];
    for (int e = 0; e < 4; e++) deep[e] = std::asin(l.least[e])-std::asin(std::clamp(dot(way, l.edge[e]), -1., 1.));
    for (int e = 0; e < 4; e++) if (!l.either || e > 1 || deep[e] < deep[1-e]) { const double c = dot(way, l.edge[e]), across = std::sqrt(std::max(1e-4, 1-c*c)); double moves[4] = {}; for (int i = 0; i < 3; i++) moves[i] = dot(now.axis[i], cross(way, l.edge[e]))/across; add(deep[e], moves); }
    add(l.bends[0]-s.off[3], {0, 0, 0, 1}); add(s.off[3]-l.bends[1], {0, 0, 0, -1}); return many;
}

// How far out of the pose the four points are.
static void out(const Limb &l, const Swing &s, V (&far)[4])
{
    const Shape now = shape(l, s.off);
    for (int p = 0; p < 4; p++) far[p] = (p < 2 ? l.root+upper(now, s.at[p]-l.root) : now.at[1]+lower(now, s.at[p]-l.middle))-s.at[p];
}

static void spin(const Limb &l, Swing &s)
{
    const Shape now = shape(l, s.off);
    for (int n = 0; n < 2; n++) { const Bone &b = n ? l.lower : l.upper; const V way = n ? lower(now, b.axis) : upper(now, b.axis); double fast = 0; for (int i = 0; i < 3+n; i++) fast += s.rate[i]*dot(way, now.axis[i]); s.spun[n] = b.along*fast*way; }
}

// One tick, with a blow (N s) on the end, and what presses on it. False, and nothing done, if the joints cannot hold the limb.
static bool swing(const Limb &l, const Feel &f, Swing &s, V blow, double dt, Touch *touches, int many = 0)
{
    double a[4][4], b[4], ahead[4]; V drift[4];
    for (int i = 0; i < 4; i++) ahead[i] = s.off[i]+dt*s.rate[i];
    for (int p = 0; p < 4; p++) drift[p] = f.weighs[p]*(s.from[p]+dt*s.pace[p]-f.set[p]-dt*total(f.goes[p], s.rate));
    for (int i = 0; i < 4; i++) {
        b[i] = dt*dot(f.struck[i], blow)+dt*f.damps[i]*s.off[i]+dt*dt*f.load[i];
        for (int j = 0; j < 4; j++) { b[i] += f.mass[i][j]*ahead[j]+dot(f.goes[j][i], drift[j]); a[i][j] = f.mass[i][j]+dt*dt*f.holds[i][j]; }
        a[i][i] += dt*f.damps[i];
    }
    for (int n = 0; n < 2; n++) { V was = s.spun[n]; for (int i = 0; i < 3+n; i++) was = was-f.spins[n]*dot(f.way[n], f.axis[i])*s.rate[i]*f.way[n]; for (int i = 0; i < 3+n; i++) b[i] += dt*dot(f.axis[i], was); }
    if (!solve(a, b)) return false;
    double turns = .2; for (int i = 0; i < 4; i++) turns += std::abs(b[i]-s.off[i]);
    many += ends(l, shape(l, s.off), s, turns, touches+many); if (many) press(s, a, b, touches, many, dt);
    for (int i = 0; i < 4; i++) { s.rate[i] = (b[i]-s.off[i])/dt; s.off[i] = b[i]; }
    V now[4]; out(l, s, now); for (int p = 0; p < 4; p++) { s.pace[p] = (1/dt)*(now[p]-s.from[p]); s.from[p] = now[p]; }
    spin(l, s); return true;
}

static int meets(const Limb &l, const Limb *was, double dt, const Swing &s, const double (&radii)[2], Presser &by, const Flesh &flesh, double near, Touch *out)
{
    const Shape now = shape(l, s.off); V going[3] = {}; int many = 0;
    if (was) { const Shape old = shape(*was, s.off); for (int i = 0; i < 3; i++) going[i] = (1/dt)*(now.at[i]-old.at[i]); }
    for (int bone = 0; bone < 2; bone++) {
        const V along = now.at[bone+1]-now.at[bone]; const double t = std::clamp(dot(by.at-now.at[bone], along)/dot(along, along), 0., 1.); const V line = now.at[bone]+t*along-by.at; const double far = std::sqrt(dot(line, line));
        Touch touch = {}; touch.by = &by; touch.flesh = flesh; touch.depth = radii[bone]+by.radius-far;
        if (touch.depth < -near || far < 1e-9) continue;
        const V normal = (1/far)*line, one = cross(normal, along), first = (1/std::max(1e-9, std::sqrt(dot(one, one))))*one, ways[3] = {normal, first, cross(normal, first)}, went = going[bone]+t*(going[bone+1]-going[bone]);
        for (int k = 0; k < 3; k++) { Row &r = k ? touch.rub[k-1] : touch.push; r.way = ways[k]; r.closes = -dot(r.way, went); for (int i = 0; i < 3+bone; i++) r.moves[i] = dot(r.way, cross(now.axis[i], now.at[bone]+t*along-now.at[i/3])); }
        out[many++] = touch;
    }
    return many;
}

// The energy of being out of the pose, and of its change: the points', the springs', and the weight's, less what the pose's own muscles hold of it.
static double has(const Limb &l, const Swing &s, double gravity)
{
    const Shape now = shape(l, s.off); double sum = 0; const V axis[4] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, l.hinge};
    for (int i = 0; i < 4; i++) sum += .5*(i < 3 ? l.root_holds : l.middle_holds)*s.off[i]*s.off[i];
    for (int p = 0; p < 4; p++) {
        const Bone &b = p < 2 ? l.upper : l.lower; const double m = .5*b.mass; const V way = p < 2 ? upper(now, b.axis) : lower(now, b.axis); double spin = 0, held = 0;
        for (int i = 0; i < (p < 2 ? 3 : 4); i++) { spin += dot(way, now.axis[i])*s.rate[i]; held += s.off[i]*cross(axis[i], s.at[p]-(i < 3 ? l.root : l.middle)).z; }
        sum += .5*m*dot(s.pace[p], s.pace[p])+.25*b.along*spin*spin+m*gravity*(s.from[p].z-held);
    }
    Touch stops[TOUCHES]; for (int n = ends(l, now, s, 0, stops); n--;) sum += .5*l.stops*stops[n].depth*stops[n].depth;
    return sum;
}

#ifdef _WIN32
#define SHARED extern "C" __declspec(dllexport)
#else
#define SHARED extern "C"
#endif
// A blow (N s) on the end and what follows, tick by tick: the end's offset and speed, energy, and what the body has had of the blow by then, along and round the root.
// The limb as it is posed at each tick, from two ticks before the blow; or one pose, that stays. How many ticks went well; none if a still limb's joints do not hold its weight.
SHARED int limb_spring_run(const Limb *limb, int poses, const Whole *whole, const V *blow, const double (*start)[4], double dt, int ticks, double *out)
{
    Swing s = {}; const double gravity = whole ? 0 : 9.81; const bool moving = poses > 1;       // what falls has no weight to it
    for (int i = 0; i < 4; i++) s.off[i] = (*start)[i];
    if (moving) { felt(limb[0], s, false, gravity, dt); felt(limb[1], s, true, gravity, dt); limb += 2; }
    Feel f = felt(*limb, s, moving, gravity, dt); if (whole) let_go(f, *limb, s.off, *whole); const V turn = cross(limb->end-limb->root, *blow);
    double m[4][4], k[4][4], none[4] = {}; for (int i = 0; i < 4; i++) { s.rate[i] = dot(f.struck[i], *blow); for (int j = 0; j < 4; j++) { m[i][j] = f.mass[i][j]; k[i][j] = f.holds[i][j]; } }
    if (!solve(m, s.rate) || (!moving && !solve(k, none))) return 0;
    for (int p = 0; p < 4; p++) { s.from[p] = f.set[p]; s.pace[p] = total(f.goes[p], s.rate); }
    spin(*limb, s);
    for (int n = 0; n < ticks; n++, out += 13) {
        if (n) { f = felt(*(limb += moving), s, true, gravity, dt); if (whole) let_go(f, *limb, s.off, *whole); }
        Touch touches[TOUCHES]; if (n && !swing(*limb, f, s, {}, dt, touches)) return n;
        const double energy = has(*limb, s, gravity);
        V push = *blow, round = turn-total(f.twists, s.rate); for (int p = 0; p < 4; p++) { const double w = f.weighs[p]; push = push-w*s.pace[p]; round = round-w*(cross(s.at[p]+s.from[p]-limb->root, s.pace[p])+cross(s.from[p], s.going[p])); }
        const Shape now = shape(*limb, s.off); V o = now.at[2]-limb->end, r = {}; for (int i = 0; i < 4; i++) r = r+s.rate[i]*cross(now.axis[i], now.at[2]-now.at[i/3]); const double row[13] = {o.x, o.y, o.z, r.x, r.y, r.z, energy, push.x, push.y, push.z, round.x, round.y, round.z}; for (int i = 0; i < 13; i++) out[i] = row[i];
    }
    return ticks;
}

// A ball pressed on the limb, and its own trunk behind it (another ball, or none, of no radius). Tick by tick: the end's offset, the ball's speed, what push the limb's body
// has had, the deepest overlap with the ball, energy, and the force on the ball. ``today``: as the engine has it, moved out of the way with no speed, and back by a fixed rate.
SHARED int limb_contact_run(const Limb *limb, int poses, const double *radii, Presser by, Presser trunk, const Flesh *flesh, int today, double dt, int ticks, double *out)
{
    Swing s = {}; const bool moving = poses > 1; const double thick[2] = {radii[0], radii[1]}; V body = {0, 0, 0};
    if (moving) { felt(limb[0], s, false, 9.81, dt); felt(limb[1], s, true, 9.81, dt); limb += 2; }
    Feel f = felt(*limb, s, moving, 9.81, dt);
    for (int n = 0; n < ticks; n++, out += 12) {
        if (n) f = felt(*(limb += moving), s, true, 9.81, dt);
        const Limb *was = moving ? limb-1 : nullptr;
        Touch touches[TOUCHES]; const double near = 1.2*dt*(4*std::sqrt(dot(by.goes, by.goes))+5);       // what it strikes may leave at twice its speed, and further out at more
        int many = meets(*limb, was, dt, s, thick, by, *flesh, near, touches); const int hits = many; if (trunk.radius) many += meets(*limb, was, dt, s, thick, trunk, *flesh, near, touches+many);
        if (today) {
            const double left = std::exp(-dt/.15); for (int i = 0; i < 4; i++) { s.off[i] *= left; s.rate[i] = 0; s.pace[i] = {}; f.damps[i] = f.load[i] = 0; for (double &k : f.holds[i]) k = 0; }
            V far[4]; ::out(*limb, s, far); for (int p = 0; p < 4; p++) s.from[p] = f.set[p] = far[p];
        }
        if (!swing(*limb, f, s, {}, dt, touches, many)) return n;
        double force = 0, deep = 0, energy = .5*by.mass*dot(by.goes, by.goes); V carried = {0, 0, 0};
        for (int t = 0; t < hits; t++) { const Touch &on = touches[t]; body = body+on.push.impulse*on.push.way+on.rub[0].impulse*on.rub[0].way+on.rub[1].impulse*on.rub[1].way; force += on.push.impulse/dt; }
        by.at = by.at+dt*by.goes;
        many = meets(*limb, was, dt, s, thick, by, *flesh, 0, touches); for (int t = 0; t < many; t++) deep = std::max(deep, touches[t].depth);
        if (trunk.radius) many += meets(*limb, was, dt, s, thick, trunk, *flesh, 0, touches+many);
        if (!flesh->allows) for (int t = 0; t < many; t++) energy += .5*flesh->stiffness*touches[t].depth*touches[t].depth;       // (what is let be holds none)
        for (int p = 0; p < 4; p++) carried = carried+f.weighs[p]*s.pace[p];
        energy += has(*limb, s, 9.81);
        const V o = shape(*limb, s.off).at[2]-limb->end, push = body-carried; const double row[12] = {o.x, o.y, o.z, by.goes.x, by.goes.y, by.goes.z, push.x, push.y, push.z, deep, energy, force}; for (int i = 0; i < 12; i++) out[i] = row[i];
    }
    return ticks;
}

int main(int argc, char **argv)
{
    const int limbs = 4*(argc > 1 ? atoi(argv[1]) : 22), ticks = std::max(50, argc > 2 ? atoi(argv[2]) : 20000); const double dt = 1./240; std::vector<Limb> all; std::vector<Swing> swings(limbs); std::vector<Feel> kept(limbs); const Whole body = {76, {0, 0, 1}, {{.08, 0, 0}, {0, .085, 0}, {0, 0, .8}}};
    for (int n = 0; n < limbs; n++) { const double m = 1+.01*(n%20); all.push_back({{0, 0, 1.48}, {0, .02, 1.14}, {.15, .01, .93}, {0, 1, 0}, {2.06*m, {0, .01, 1.28}, .02, .002, {0, 0, 1}}, {1.69*m, {.09, .01, 1.0}, .015, .001, {.58, 0, -.81}}, 45, 10, .3, {{.5, 0, -.87}, {1, 0, 0}, {0, 1, 0}, {0, -1, 0}}, {0, 0, -.64, -1}, 1, {-.6, 2}, 250}); }
    const Flesh flesh = {20000, 933, .03, 0, .45}; const double radii[2] = {.05, .04};
    const auto timed = [&](int part) {      // 0: the pose moving and nothing else, 1: with what the end feels, 2: the tick as well, 3: with a ball pressed on it all the time, 4: and its trunk behind it
        for (Swing &s : swings) s = {};
        std::vector<double> took; auto began = std::chrono::steady_clock::now(); double sum = 0;
        for (int t = 0; t < ticks; t++) { for (int n = 0; n < limbs; n++) {
            Limb &l = all[n]; l.end.x = .15+.05*std::sin(.037*(t+n)); l.lower.centre.x = .6*l.end.x;
            if (part) { kept[n] = felt(l, swings[n], t > 0, 9.81, dt); let_go(kept[n], l, swings[n].off, body); }
            if (part > 1) {
                Presser by = {{.06, .16-.01*std::sin(.05*(t+n)), 1.1}, {0, -1, 0}, 60, .12}, trunk = {{.06, -1.03, 1.1}, {}, 0, 1}; Touch touches[TOUCHES]; int many = part > 2 ? meets(l, nullptr, dt, swings[n], radii, by, flesh, .03, touches) : 0; if (part > 3) many += meets(l, nullptr, dt, swings[n], radii, trunk, flesh, .03, touches+many);
                if (!swing(l, kept[n], swings[n], t%60 == n%60 && part < 3 ? V{1, .5, 0} : V{}, dt, touches, many)) exit(1);
                sum += total(kept[n].moves, swings[n].off).x; } else sum += l.end.x+kept[n].mass[3][0];
        }
        if (t%50 == 49) { const auto now = std::chrono::steady_clock::now(); took.push_back(std::chrono::duration<double, std::milli>(now-began).count()/50); began = now; } }
        std::sort(took.begin(), took.end()); const double ms = took[took.size()/2]; if (!std::isfinite(sum)) exit(1); return std::pair<double, double>(ms, sum);
    };
    const auto pose = timed(0), arm = timed(1), whole = timed(2), pressed = timed(3), trapped = timed(4);
    printf("{\"limbs\":%d,\"ticks\":%d,\"pose_ms\":%.6f,\"limb_mass_ms\":%.6f,\"spring_ms\":%.6f,\"whole_ms\":%.6f,\"pressed_ms\":%.6f,\"trapped_ms\":%.6f,\"end\":\"%a\"}\n", limbs, ticks, pose.first, arm.first-pose.first, whole.first-arm.first, whole.first, pressed.first, trapped.first, whole.second+pressed.second+trapped.second);
}
