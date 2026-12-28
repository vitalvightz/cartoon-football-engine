// A prototype, used by nothing in the engine: a pushed limb that swings back by its own mass and tension.
//
//     limb_spring PLAYERS TICKS          times it; limb_spring.py holds the same code against MuJoCo
//
// The engine keeps of a pushed limb how far its end is from where the pose has it (Player.aside). This adds how fast that changes, and lets the end go as a
// mass on a spring, both as the end feels them through the joints: 1/(J M^-1 J') and the like (Khatib 1987, the operational space). The spring is taken at the
// end of the tick, so it can add no energy however long the tick (Baraff & Witkin 1998; Catto 2011; Jolt's SpringPart.h).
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
struct M3 { V row[3]; };
static V operator*(const M3 &m, V v) { return {dot(m.row[0], v), dot(m.row[1], v), dot(m.row[2], v)}; }
static M3 plus(const M3 &a, double s, const M3 &b) { return {{a.row[0]+s*b.row[0], a.row[1]+s*b.row[1], a.row[2]+s*b.row[2]}}; }
static M3 inverse(const M3 &m) { const V a = cross(m.row[1], m.row[2]), b = cross(m.row[2], m.row[0]), c = cross(m.row[0], m.row[1]); const double s = 1/dot(m.row[0], a); return {{{s*a.x, s*b.x, s*c.x}, {s*a.y, s*b.y, s*c.y}, {s*a.z, s*b.z, s*c.z}}}; }

struct Bone { double mass; V centre; double across, along; V axis; };       // kg, m, kg m^2 about its centre across and along itself, its way (a unit)
struct Limb { V root, middle, end, hinge; Bone upper, lower; double root_holds, middle_holds, damped; };      // the hinge's axis; N m/rad; share of critical
struct End { M3 mass, damping, stiffness, carries, turns; };       // as the limb's end feels them; and the limb's momentum, and its turning about the root, for the end's speed

// What the end of a limb feels of it, in the pose it is in. Joints: the root about x, y and z, then the hinge.
static End felt(const Limb &l)
{
    const V axis[4] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, l.hinge}, at[4] = {l.root, l.root, l.root, l.middle}; double mass[4][4] = {}, weight[4][4] = {}; V carried[4] = {}, turning[4] = {}, moves[4];
    for (const Bone *b : {&l.upper, &l.lower}) {
        V goes[4], spins[4];
        for (int i = 0; i < 4; i++) {
            const bool still = i == 3 && b == &l.upper; goes[i] = still ? V{} : cross(axis[i], b->centre-at[i]); const V w = still ? V{} : axis[i];
            spins[i] = b->across*w+((b->along-b->across)*dot(b->axis, w))*b->axis;
            carried[i] = carried[i]+b->mass*goes[i]; turning[i] = turning[i]+spins[i]+b->mass*cross(b->centre-l.root, goes[i]);
            for (int j = 0; j <= i; j++) { mass[i][j] += b->mass*dot(goes[i], goes[j])+(still ? 0 : dot(axis[j], spins[i])); const double below = cross(axis[j], goes[i]).z; weight[i][j] += b->mass*9.81*(i == 3 ? below : .5*(cross(axis[i], goes[j]).z+below)); }
        }
    }
    for (int i = 0; i < 4; i++) moves[i] = cross(axis[i], l.end-at[i]);
    // J A^-1 J' and its inverse, for a joint-by-joint A; the little added keeps a straight limb, which cannot give along itself, from dividing by nothing.
    double root[4][4]; V half[4];
    const auto seen = [&](const auto &entry) {
        for (int j = 0; j < 4; j++) for (int i = j; i < 4; i++) { double v = entry(i, j); for (int k = 0; k < j; k++) v -= root[i][k]*root[j][k]; root[i][j] = i == j ? std::sqrt(v) : v/root[j][j]; }
        M3 give = {}; double most = 0;
        for (int i = 0; i < 4; i++) { half[i] = moves[i]; for (int k = 0; k < i; k++) half[i] = half[i]-root[i][k]*half[k]; half[i] = (1/root[i][i])*half[i]; most += dot(half[i], half[i]); }
        for (const V &h : half) { give.row[0] = give.row[0]+h.x*h; give.row[1] = give.row[1]+h.y*h; give.row[2] = give.row[2]+h.z*h; }
        give.row[0].x += 1e-3*most; give.row[1].y += 1e-3*most; give.row[2].z += 1e-3*most; return inverse(give);
    };
    const auto holds = [&](int i) { return i < 3 ? l.root_holds : l.middle_holds; }; End e;
    e.stiffness = seen([&](int i, int j) { return weight[i][j]+(i == j ? holds(i) : 0); });
    e.damping = seen([&](int i, int j) { return i == j ? 2*l.damped*std::sqrt(holds(i)*mass[i][i]) : 0; });
    e.mass = seen([&](int i, int j) { return mass[i][j]; });
    // The joints' speeds for the end's are M^-1 J' (the end's mass): so what the whole limb carries.
    M3 all = {}, round = {};
    for (int i = 3; i >= 0; i--) { for (int k = i+1; k < 4; k++) half[i] = half[i]-root[k][i]*half[k]; half[i] = (1/root[i][i])*half[i]; }
    for (int i = 0; i < 4; i++) { const V by = e.mass*half[i]; const V &p = carried[i], &h = turning[i]; all.row[0] = all.row[0]+p.x*by; all.row[1] = all.row[1]+p.y*by; all.row[2] = all.row[2]+p.z*by; round.row[0] = round.row[0]+h.x*by; round.row[1] = round.row[1]+h.y*by; round.row[2] = round.row[2]+h.z*by; }
    e.carries = all; e.turns = round; return e;
}

// One tick of the end's offset and its rate.
static void swing(const End &e, V &off, V &rate, double dt)
{
    rate = inverse(plus(plus(e.mass, dt, e.damping), dt*dt, e.stiffness))*(e.mass*rate-dt*(e.stiffness*off)); off = off+dt*rate;
}

#ifdef _WIN32
#define SHARED extern "C" __declspec(dllexport)
#else
#define SHARED extern "C"
#endif
// A blow (N s) on the end and what follows, tick by tick: offset, rate, energy, and what of the blow the body has had by then, as a push and as a turn about the root.
SHARED void limb_spring_run(const Limb *limb, const V *blow, const V *start, double dt, int ticks, double *out)
{
    const End e = felt(*limb); V off = *start, rate = inverse(e.mass)**blow; const V turn = cross(limb->end-limb->root, *blow);
    for (int n = 0; n < ticks; n++, out += 13) {
        const V push = *blow-e.carries*rate, round = turn-e.turns*rate; const double energy = .5*dot(rate, e.mass*rate)+.5*dot(off, e.stiffness*off);
        const double row[13] = {off.x, off.y, off.z, rate.x, rate.y, rate.z, energy, push.x, push.y, push.z, round.x, round.y, round.z};
        for (int i = 0; i < 13; i++) out[i] = row[i];
        swing(e, off, rate, dt);
    }
}

int main(int argc, char **argv)
{
    const int limbs = 4*(argc > 1 ? atoi(argv[1]) : 22), ticks = argc > 2 ? atoi(argv[2]) : 20000; const double dt = 1./240; std::vector<Limb> all; std::vector<V> off(limbs), rate(limbs); std::vector<End> kept(limbs);
    for (int n = 0; n < limbs; n++) { const double m = 1+.01*(n%20); all.push_back({{0, 0, 1.48}, {0, .02, 1.14}, {.15, .01, .93}, {0, 1, 0}, {2.06*m, {0, .01, 1.28}, .02, .002, {0, 0, 1}}, {1.69*m, {.09, .01, 1.0}, .015, .001, {.58, 0, -.81}}, 45, 10, .3}); }
    const auto timed = [&](int part) {      // 0: the pose moving and nothing else, 1: with what the end feels, 2: the tick as well
        for (V &v : off) v = {}; for (V &v : rate) v = {};
        const auto began = std::chrono::steady_clock::now(); double sum = 0;
        for (int t = 0; t < ticks; t++) for (int n = 0; n < limbs; n++) {
            Limb &l = all[n]; l.end.x = .15+.1*((t+n)%50)/50.; l.lower.centre.x = .6*l.end.x;
            if (part) kept[n] = felt(l);
            if (part > 1) { if (t%60 == n%60) rate[n] = rate[n]+V{1, .5, 0}; swing(kept[n], off[n], rate[n], dt); sum += off[n].x; } else sum += l.end.x+kept[n].mass.row[0].x;
        }
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now()-began).count()/ticks; if (!std::isfinite(sum)) exit(1); return std::pair<double, double>(ms, sum);
    };
    const auto pose = timed(0), arm = timed(1), whole = timed(2);
    printf("{\"limbs\":%d,\"ticks\":%d,\"pose_ms\":%.6f,\"limb_mass_ms\":%.6f,\"spring_ms\":%.6f,\"whole_ms\":%.6f,\"end\":\"%a\"}\n", limbs, ticks, pose.first, arm.first-pose.first, whole.first-arm.first, whole.first, whole.second);
}
