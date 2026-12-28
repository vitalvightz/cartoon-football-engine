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
struct Limb { V root, middle, end, hinge; Bone upper, lower; double root_holds, middle_holds, damped; };      // the hinge's axis; N m/rad; share of critical
struct Whole { double mass; V centre, turns_by[3]; };      // the whole body with its limb: kg, m, and its inertia's inverse, by rows
struct Swing { double off[4], rate[4]; V at[4], going[4], from[4], pace[4]; };        // the joints' offsets and speeds; where the pose has the four points and how they go; how far off it they are, and how fast that changes
struct Feel { V at[4], goes[4][4], moves[4], struck[4], twists[4]; double weighs[4], mass[4][4], holds[4][4], damps[4]; };      // goes, moves: what a point, or the end, does for each joint's speed

// What a limb is to its joints in the pose it is in: the root about x, y and z, then the hinge. The pose has been followed for some ticks, or has just been taken up.
static Feel felt(const Limb &l, Swing &s, bool followed, double gravity, double dt)
{
    const V axis[4] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, l.hinge}, at[4] = {l.root, l.root, l.root, l.middle}; Feel f = {};
    for (int i = 0; i < 4; i++) { f.moves[i] = f.struck[i] = cross(axis[i], l.end-at[i]); f.holds[i][i] = i < 3 ? l.root_holds : l.middle_holds; }
    for (int p = 0; p < 4; p++) {
        const Bone &b = p < 2 ? l.upper : l.lower; const int joints = p < 2 ? 3 : 4; const double m = f.weighs[p] = .5*b.mass;
        f.at[p] = b.centre+(p%2 ? 1 : -1)*std::sqrt(b.across/b.mass)*b.axis; const V going = followed ? (1/dt)*(f.at[p]-s.at[p]) : V{}, pull = V{0, 0, gravity}+(followed ? (1/dt)*(going-s.going[p]) : V{}); s.at[p] = f.at[p]; s.going[p] = going;
        V lifts[4]; double along[4];
        for (int i = 0; i < joints; i++) {
            const V goes = f.goes[p][i] = cross(axis[i], f.at[p]-at[i]); lifts[i] = m*cross(goes, pull); along[i] = dot(b.axis, axis[i]); f.twists[i] = f.twists[i]+.5*b.along*along[i]*b.axis;
            for (int j = 0; j <= i; j++) { f.mass[i][j] += m*dot(goes, f.goes[p][j])+.5*b.along*along[i]*along[j]; f.holds[i][j] += i == 3 ? dot(axis[j], lifts[i]) : .5*(dot(axis[j], lifts[i])+dot(axis[i], lifts[j])); }
        }
    }
    for (int i = 0; i < 4; i++) { f.damps[i] = 2*l.damped*std::sqrt((i < 3 ? l.root_holds : l.middle_holds)*f.mass[i][i]); for (int j = 0; j < i; j++) { f.mass[j][i] = f.mass[i][j]; f.holds[j][i] = f.holds[i][j]; } }
    return f;
}

// The same in the air, where the limb moves the body: what the body takes up, the joints need not (the rest of the whole's mass matrix, reduced).
static void let_go(Feel &f, const Limb &l, const Whole &w)
{
    V carries[4] = {}, round[4], by[4];
    for (int i = 0; i < 4; i++) { round[i] = f.twists[i]; for (int p = 0; p < 4; p++) { carries[i] = carries[i]+f.weighs[p]*f.goes[p][i]; round[i] = round[i]+f.weighs[p]*cross(f.at[p]-w.centre, f.goes[p][i]); } by[i] = {dot(w.turns_by[0], round[i]), dot(w.turns_by[1], round[i]), dot(w.turns_by[2], round[i])}; }
    for (int i = 0; i < 4; i++) { f.struck[i] = f.moves[i]-(1/w.mass)*carries[i]-cross(by[i], l.end-w.centre); for (int j = 0; j < 4; j++) f.mass[i][j] -= dot(carries[i], carries[j])/w.mass+dot(round[i], by[j]); }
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
struct Flesh { double stiffness, damping, settled, allows; };       // N/m; N s/m once this deep (m), less before, as the engine's push_apart has it; what is let be (m)
struct Touch { Presser *by; V normal; double depth, closes, moves[4], gives[4], light, impulse; };      // normal: the way the limb is pushed; closes: how fast the presser comes at where the pose has the limb; gives: what the joints do for a push

// Every push at once with the joints' springs, none ever pulling (projected Gauss-Seidel), each a spring and damper taken at the end of the tick: Catto's soft contact.
static void press(const Swing &s, const double (&a)[4][4], double (&off)[4], Touch *touches, int many, const Flesh &flesh, double dt)
{
    double damps[4];
    const auto speed = [&](const Touch &t) { double v = t.closes+dot(t.by->goes, t.normal); for (int i = 0; i < 4; i++) v -= t.moves[i]*(off[i]-s.off[i])/dt; return v; };
    for (int n = 0; n < many; n++) {
        Touch &t = touches[n]; for (int i = 0; i < 4; i++) t.gives[i] = t.moves[i]; through(a, t.gives);
        t.light = t.by->mass ? 1/t.by->mass : 0; for (int i = 0; i < 4; i++) t.light += t.moves[i]*t.gives[i];
        damps[n] = flesh.damping*std::clamp((t.depth+.5*dt*speed(t))/flesh.settled, 0., 1.); t.impulse = 0;
    }
    // Until they agree: a light arm between two bodies takes many rounds, and left short of it the bodies come through (seen: energy up 70% at 240 Hz after 12).
    double most = 1, change = 1;
    for (int round = 0; round < 500 && change > 1e-5*most; round++) { most = change = 0; for (int n = 0; n < many; n++) {
        Touch &t = touches[n]; const double v = speed(t), holds = dt*(flesh.stiffness*(t.depth-flesh.allows+dt*v)+damps[n]*v);
        const double more = std::max(0., t.impulse+(holds-t.impulse)/(1+dt*(dt*flesh.stiffness+damps[n])*t.light))-t.impulse; t.impulse += more;
        for (int i = 0; i < 4; i++) off[i] += dt*more*t.gives[i];
        if (t.by->mass) t.by->goes = t.by->goes-(more/t.by->mass)*t.normal;
        most = std::max(most, t.impulse); change = std::max(change, std::abs(more));
    } }
}

// One tick, with a blow (N s) on the end, and what presses on it. False, and nothing done, if the joints cannot hold the limb.
static bool swing(const Feel &f, Swing &s, V blow, double dt, Touch *touches = nullptr, int many = 0, const Flesh &flesh = {})
{
    double a[4][4], b[4], ahead[4]; V drift[4];
    for (int i = 0; i < 4; i++) ahead[i] = s.off[i]+dt*s.rate[i];
    for (int p = 0; p < 4; p++) drift[p] = f.weighs[p]*(s.from[p]+dt*s.pace[p]-total(f.goes[p], ahead));       // nothing in a still pose
    for (int i = 0; i < 4; i++) {
        b[i] = dt*dot(f.struck[i], blow)+dt*f.damps[i]*s.off[i];
        for (int j = 0; j < 4; j++) { b[i] += f.mass[i][j]*ahead[j]+dot(f.goes[j][i], drift[j]); a[i][j] = f.mass[i][j]+dt*dt*f.holds[i][j]; }
        a[i][i] += dt*f.damps[i];
    }
    if (!solve(a, b)) return false;
    if (many) press(s, a, b, touches, many, flesh, dt);
    for (int i = 0; i < 4; i++) { s.rate[i] = (b[i]-s.off[i])/dt; s.off[i] = b[i]; }
    for (int p = 0; p < 4; p++) { const V now = total(f.goes[p], s.off); s.pace[p] = (1/dt)*(now-s.from[p]); s.from[p] = now; }
    return true;
}

// Where a ball meets the limb's two bones, displaced as they are: at most two touches. ``going``: how fast the pose itself moves its joints (root, middle, end).
static int meets(const Limb &l, const V (&going)[3], const Swing &s, const double (&radii)[2], Presser &by, double near, Touch *out)
{
    const V axis[4] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, l.hinge}, posed[3] = {l.root, l.middle, l.end}; V now[3] = {l.root, l.middle, l.end}; int many = 0;
    for (int i = 0; i < 4; i++) { if (i < 3) now[1] = now[1]+s.off[i]*cross(axis[i], l.middle-l.root); now[2] = now[2]+s.off[i]*cross(axis[i], l.end-(i < 3 ? l.root : l.middle)); }
    for (int bone = 0; bone < 2; bone++) {
        const V along = now[bone+1]-now[bone]; const double t = std::clamp(dot(by.at-now[bone], along)/dot(along, along), 0., 1.); const V line = now[bone]+t*along-by.at; const double far = std::sqrt(dot(line, line));
        Touch touch = {}; touch.by = &by; touch.depth = radii[bone]+by.radius-far;
        if (touch.depth < -near || far < 1e-9) continue;
        touch.normal = (1/far)*line; const V at = posed[bone]+t*(posed[bone+1]-posed[bone]); touch.closes = -dot(touch.normal, going[bone]+t*(going[bone+1]-going[bone]));
        for (int i = 0; i < 3+bone; i++) touch.moves[i] = dot(touch.normal, cross(axis[i], at-(i < 3 ? l.root : l.middle)));
        out[many++] = touch;
    }
    return many;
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
    if (moving) { felt(limb[0], s, false, gravity, dt); felt(limb[1], s, true, gravity, dt); limb += 2; }
    Feel f = felt(*limb, s, moving, gravity, dt); if (whole) let_go(f, *limb, *whole); const V turn = cross(limb->end-limb->root, *blow);
    double m[4][4], k[4][4], none[4] = {}; for (int i = 0; i < 4; i++) { s.off[i] = (*start)[i]; s.rate[i] = dot(f.struck[i], *blow); for (int j = 0; j < 4; j++) { m[i][j] = f.mass[i][j]; k[i][j] = f.holds[i][j]; } }
    if (!solve(m, s.rate) || (!moving && !solve(k, none))) return 0;
    for (int p = 0; p < 4; p++) { s.from[p] = total(f.goes[p], s.off); s.pace[p] = total(f.goes[p], s.rate); }
    for (int n = 0; n < ticks; n++, out += 13) {
        if (n && moving) { f = felt(*++limb, s, true, gravity, dt); if (whole) let_go(f, *limb, *whole); }
        if (n && !swing(f, s, {}, dt)) return n;
        double energy = 0; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) energy += .5*(s.rate[i]*f.mass[i][j]*s.rate[j]+s.off[i]*f.holds[i][j]*s.off[j]);
        V push = *blow, round = turn-total(f.twists, s.rate); for (int p = 0; p < 4; p++) { const double w = f.weighs[p]; push = push-w*s.pace[p]; round = round-w*(cross(f.at[p]-limb->root, s.pace[p])+cross(s.from[p], s.going[p])); }
        const V o = total(f.moves, s.off), r = total(f.moves, s.rate); const double row[13] = {o.x, o.y, o.z, r.x, r.y, r.z, energy, push.x, push.y, push.z, round.x, round.y, round.z}; for (int i = 0; i < 13; i++) out[i] = row[i];
    }
    return ticks;
}

// A ball pressed on the limb, and its own trunk behind it (another ball, or none, of no radius). Tick by tick: the end's offset, the ball's speed, what push the limb's body
// has had, the deepest overlap with the ball, energy, and the force on the ball. ``today``: as the engine has it, moved out of the way with no speed, and back by a fixed rate.
SHARED int limb_contact_run(const Limb *limb, int poses, const double *radii, Presser by, Presser trunk, const Flesh *flesh, int today, double dt, int ticks, double *out)
{
    Swing s = {}; const bool moving = poses > 1; const double thick[2] = {radii[0], radii[1]}; V body = {0, 0, 0}, going[3] = {};
    const auto pace = [&] { going[0] = (1/dt)*(limb->root-limb[-1].root); going[1] = (1/dt)*(limb->middle-limb[-1].middle); going[2] = (1/dt)*(limb->end-limb[-1].end); };
    if (moving) { felt(limb[0], s, false, 9.81, dt); felt(limb[1], s, true, 9.81, dt); limb += 2; }
    Feel f = felt(*limb, s, moving, 9.81, dt);
    for (int n = 0; n < ticks; n++, out += 12) {
        if (n && moving) f = felt(*++limb, s, true, 9.81, dt);
        if (moving) pace();
        Touch touches[4]; const double near = 1.2*dt*(std::sqrt(dot(by.goes, by.goes))+5); int many = meets(*limb, going, s, thick, by, near, touches); const int hits = many; if (trunk.radius) many += meets(*limb, going, s, thick, trunk, near, touches+many);
        if (today) {
            const double left = std::exp(-dt/.15); for (int i = 0; i < 4; i++) { s.off[i] *= left; s.rate[i] = 0; s.from[i] = total(f.goes[i], s.off); s.pace[i] = {}; f.damps[i] = 0; for (double &k : f.holds[i]) k = 0; }
        }
        if (!swing(f, s, {}, dt, touches, many, *flesh)) return n;
        double force = 0, deep = 0, energy = .5*by.mass*dot(by.goes, by.goes); V carried = {0, 0, 0};
        for (int t = 0; t < hits; t++) { body = body+touches[t].impulse*touches[t].normal; force += touches[t].impulse/dt; }
        by.at = by.at+dt*by.goes;
        many = meets(*limb, going, s, thick, by, 0, touches); for (int t = 0; t < many; t++) deep = std::max(deep, touches[t].depth);
        if (trunk.radius) many += meets(*limb, going, s, thick, trunk, 0, touches+many);
        if (!flesh->allows) for (int t = 0; t < many; t++) energy += .5*flesh->stiffness*touches[t].depth*touches[t].depth;       // (what is let be holds none)
        for (int p = 0; p < 4; p++) carried = carried+f.weighs[p]*s.pace[p];
        for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) energy += .5*(s.rate[i]*f.mass[i][j]*s.rate[j]+s.off[i]*f.holds[i][j]*s.off[j]);
        const V o = total(f.moves, s.off), push = body-carried; const double row[12] = {o.x, o.y, o.z, by.goes.x, by.goes.y, by.goes.z, push.x, push.y, push.z, deep, energy, force}; for (int i = 0; i < 12; i++) out[i] = row[i];
    }
    return ticks;
}

int main(int argc, char **argv)
{
    const int limbs = 4*(argc > 1 ? atoi(argv[1]) : 22), ticks = std::max(50, argc > 2 ? atoi(argv[2]) : 20000); const double dt = 1./240; std::vector<Limb> all; std::vector<Swing> swings(limbs); std::vector<Feel> kept(limbs); const Whole body = {76, {0, 0, 1}, {{.08, 0, 0}, {0, .085, 0}, {0, 0, .8}}};
    for (int n = 0; n < limbs; n++) { const double m = 1+.01*(n%20); all.push_back({{0, 0, 1.48}, {0, .02, 1.14}, {.15, .01, .93}, {0, 1, 0}, {2.06*m, {0, .01, 1.28}, .02, .002, {0, 0, 1}}, {1.69*m, {.09, .01, 1.0}, .015, .001, {.58, 0, -.81}}, 45, 10, .3}); }
    const Flesh flesh = {20000, 933, .03, 0}; const double radii[2] = {.05, .04}; const V still[3] = {};
    const auto timed = [&](int part) {      // 0: the pose moving and nothing else, 1: with what the end feels, 2: the tick as well, 3: with a ball pressed on it all the time, 4: and its trunk behind it
        for (Swing &s : swings) s = {};
        std::vector<double> took; auto began = std::chrono::steady_clock::now(); double sum = 0;
        for (int t = 0; t < ticks; t++) { for (int n = 0; n < limbs; n++) {
            Limb &l = all[n]; l.end.x = .15+.05*std::sin(.037*(t+n)); l.lower.centre.x = .6*l.end.x;
            if (part) { kept[n] = felt(l, swings[n], t > 0, 9.81, dt); let_go(kept[n], l, body); }
            if (part > 1) {
                Presser by = {{.06, .16-.01*std::sin(.05*(t+n)), 1.1}, {0, -1, 0}, 60, .12}, trunk = {{.06, -1.03, 1.1}, {}, 0, 1}; Touch touches[4]; int many = part > 2 ? meets(l, still, swings[n], radii, by, .03, touches) : 0; if (part > 3) many += meets(l, still, swings[n], radii, trunk, .03, touches+many);
                if (!swing(kept[n], swings[n], t%60 == n%60 && part < 3 ? V{1, .5, 0} : V{}, dt, touches, many, flesh)) exit(1);
                sum += total(kept[n].moves, swings[n].off).x; } else sum += l.end.x+kept[n].mass[3][0];
        }
        if (t%50 == 49) { const auto now = std::chrono::steady_clock::now(); took.push_back(std::chrono::duration<double, std::milli>(now-began).count()/50); began = now; } }
        std::sort(took.begin(), took.end()); const double ms = took[took.size()/2]; if (!std::isfinite(sum)) exit(1); return std::pair<double, double>(ms, sum);
    };
    const auto pose = timed(0), arm = timed(1), whole = timed(2), pressed = timed(3), trapped = timed(4);
    printf("{\"limbs\":%d,\"ticks\":%d,\"pose_ms\":%.6f,\"limb_mass_ms\":%.6f,\"spring_ms\":%.6f,\"whole_ms\":%.6f,\"pressed_ms\":%.6f,\"trapped_ms\":%.6f,\"end\":\"%a\"}\n", limbs, ticks, pose.first, arm.first-pose.first, whole.first-arm.first, whole.first, pressed.first, trapped.first, whole.second+pressed.second+trapped.second);
}
