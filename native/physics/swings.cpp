// Arms that something knocks: they swing by their own mass, held by shoulder and elbow. What pushes an arm pushes its player, whose speed is that of all of it.
//
// The four joints of an arm (its shoulder one turn, its elbow a hinge) are masses on springs, solved together with the spring taken at the end of the tick, so
// that in a still pose it adds no energy however long the tick (Baraff & Witkin 1998, doi 10.1145/280814.280821; Catto 2011, Soft Constraints). Each bone is two
// points, as heavy to push and to turn as it is. All that touches an arm, rubs on it, or ends the range of its joints is a push solved with them, itself a spring
// and damper at the end of the tick (projected Gauss-Seidel; Coulomb). Posing against MuJoCo in docs/PHYSICS_LIBRARY_INVESTIGATION.md, 3.8 and 3.9.
#include "physics/press.hpp"

namespace {

using Four = double[4];
V3 along(const V3 (&of)[4], const Four &by) { return by[0]*of[0]+by[1]*of[1]+by[2]*of[2]+by[3]*of[3]; }

struct Bones { V3 at[4], axis; };                       // shoulder, elbow, wrist, end of the hand; what the elbow bends about
Bones between(const Bones &a, const Bones &b, double share) { Bones out; for (int k = 0; k < 4; k++) out.at[k] = between(a.at[k], b.at[k], share); out.axis = unit(between(a.axis, b.axis, share)); return out; }

// An arm knocked that far out of a pose, and the axes its joints now turn about: the shoulder's are how its one turn changes with each part of it (the left
// Jacobian of SO(3): Sola 2018, arXiv 1812.01537, eq. 145).
struct Shape {
    V3 at[4], axis[4];
    Shape() = default;
    Shape(const Bones &pose, const Four &off)
    {
        const V3 by = {off[0], off[1], off[2]}, bend = off[3]*pose.axis, e[] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
        const double q = dot(by, by), r = std::sqrt(q), one = r > 1e-3 ? (1-std::cos(r))/q : .5-q/24, two = r > 1e-3 ? (1-std::sin(r)/r)/q : 1./6;
        for (int i = 0; i < 3; i++) { const V3 x = cross(by, e[i]); axis[i] = e[i]+one*x+two*cross(by, x); }
        axis[3] = turned(by, pose.axis); at[0] = pose.at[0]; at[1] = at[0]+turned(by, pose.at[1]-pose.at[0]);
        for (int k : {2, 3}) at[k] = at[k-1]+turned(by, turned(bend, pose.at[k]-pose.at[k-1]));
    }
    // How fast each joint's speed has a point of a bone go.
    void moves(int bone, V3 point, V3 (&out)[4]) const { for (int i = 0; i < 3; i++) out[i] = cross(axis[i], point-at[0]); out[3] = bone ? cross(axis[3], point-at[1]) : V3{0, 0, 0}; }
};

// The two points of the upper arm and the two of forearm and hand, as shares of the way along the bone: where its mass is and how that is spread (body.LIMBS; the
// hand .18 of a forearm past the wrist).
struct Lumps { double mass[2], at[4], about[2]; };     // of the body's mass; of the bone's length; its inertia about itself, of the body's mass and its length squared
const Lumps &lumps()
{
    static const Lumps made = [] {
        const double *upper = LIMBS, *fore = LIMBS+4, past = 1.18, both = fore[0]+HAND_MASS, mid = (fore[0]*fore[1]+HAND_MASS*past)/both, out = std::sqrt(fore[0]*(square(fore[2])+HAND_MASS/both*square(past-fore[1]))/both);
        return Lumps{{upper[0], both}, {upper[1]-upper[2], upper[1]+upper[2], mid-out, mid+out}, {upper[0]*square(upper[3]), fore[0]*square(fore[3])}};
    }();
    return made;
}
template <class Of> V3 point(const Of &of, int n) { return between(of.at[n/2], of.at[n/2+1], lumps().at[n]); }

struct Knocked {
    int who; Side side; bool was; Bones from, to, last;     // was: knocked already; its pose a tick ago, now, and a step ago
    V3 went; Four off, rate, next; double weighs[2], spins[2], shoulder, elbow, strong[2];       // went: how its shoulder moved; next: where its joints are to be
    V3 pace[4], spun[2];                                // how fast its points go round the shoulder beside its pose, and what each bone's turning about itself holds
    Shape shape; Bones pose; V3 by[4][4], way[2], moved[4]; double holds[4][4];      // of this step. by: what each joint does to each point; moved: how fast it goes with its pose

    void settle_in(const Bones &in, const Four &with)
    {
        pose = in; shape = Shape(in, with);
        for (int n = 0; n < 4; n++) shape.moves(n/2, point(shape, n), by[n]);
        for (int b : {0, 1}) way[b] = unit(shape.at[b+1]-shape.at[b]);
    }
    // What it carries on from a step: how fast each point went as that was solved, straight on and not along its arc (measured along the arc, half of what turning
    // in a circle takes is lost, however short the tick).
    void carry()
    {
        for (int n = 0; n < 4; n++) pace[n] = along(by[n], rate);
        for (int b : {0, 1}) { double fast = 0; for (int i = 0; i < 3+b; i++) fast += rate[i]*dot(way[b], shape.axis[i]); spun[b] = spins[b]*fast*way[b]; }
    }
    // Faster than any limb goes, its pose did not take it there but is drawn anew.
    void follow(double dt)
    {
        const Shape old(last, off);
        for (int k = 0; k < 4; k++) { moved[k] = (1/dt)*(shape.at[k]-old.at[k]); if (apart(moved[k], moved[0]) > LIMB_FASTEST) moved[k] = moved[0]; }
    }
    void feel(const Bones &in, double dt);
    void step(double dt);
};

// a x = b by Cholesky, from a's lower half: a is made its own root, its diagonal turned over (false if it is not positive), and then b, x.
bool root(double (&a)[4][4])
{
    for (int j = 0; j < 4; j++) for (int i = j; i < 4; i++) {
        double v = a[i][j]; for (int k = 0; k < j; k++) v -= a[i][k]*a[j][k];
        if (i == j && !(v > 0)) return false;
        a[i][j] = i == j ? 1/std::sqrt(v) : v*a[j][j];
    }
    return true;
}
void through(const double (&a)[4][4], Four &b)
{
    for (int i = 0; i < 4; i++) { for (int k = 0; k < i; k++) b[i] -= a[i][k]*b[k]; b[i] *= a[i][i]; }
    for (int i = 3; i >= 0; i--) { for (int k = i+1; k < 4; k++) b[i] -= a[k][i]*b[k]; b[i] *= a[i][i]; }
}

// What the arm is to its joints in this step's pose, and where they go with nothing in the way. Its pose's own movement takes it along; it is no longer in it to be
// swung by it.
void Knocked::feel(const Bones &in, double dt)
{
    settle_in(in, off); follow(dt); const V3 *axis = shape.axis; double (&a)[4][4] = holds, mass[4][4] = {}, eases[4][4] = {}, load[4] = {}, folds = 0; V3 posed = {0, 0, 0};
    const V3 goes = (1/dt)*(in.at[0]-last.at[0]), lags = V3{0, 0, GRAVITY}+(1/dt)*(was ? goes-went : V3{0, 0, 0}); went = goes; was = true;
    for (int n = 0; n < 4; n++) {
        const int b = n/2; const double m = weighs[b]; const V3 pull = m*lags, held = point(in, n), arm = point(shape, n)-in.at[0];
        double out[3], up[3];
        for (int i = 0; i < 3; i++) { out[i] = dot(axis[i], arm); up[i] = dot(axis[i], pull); load[i] -= dot(by[n][i], pull); }
        for (int i = 0; i < 3; i++) for (int j = 0; j <= i; j++) { mass[i][j] += m*dot(by[n][i], by[n][j]); eases[i][j] += .5*(out[i]*up[j]+out[j]*up[i])-dot(axis[i], axis[j])*dot(arm, pull); }
        posed = posed+cross(held-in.at[0], pull);
        if (!b) continue;
        const V3 lifts = cross(by[n][3], pull); load[3] -= dot(by[n][3], pull); folds += dot(cross(in.axis, held-in.at[1]), pull);
        for (int j = 0; j < 4; j++) { mass[3][j] += m*dot(by[n][3], by[n][j]); eases[3][j] += dot(axis[j], lifts); }
    }
    for (int b : {0, 1}) for (int i = 0; i < 3+b; i++) for (int j = 0; j <= i; j++) mass[i][j] += spins[b]*dot(axis[i], way[b])*dot(axis[j], way[b]);
    for (int i = 0; i < 4; i++) for (int j = 0; j < i; j++) { mass[j][i] = mass[i][j]; eases[j][i] = eases[i][j]; }
    // Its muscles hold it up as posed, and pull it back there, no harder than they can.
    posed = std::min(1., strong[0]/std::max(1e-9, size(posed)))*posed; load[3] += std::clamp(folds, -strong[1], strong[1]);
    const double most[] = {strong[0]/std::max(1e-9, size(V3{off[0], off[1], off[2]})), strong[1]/std::max(1e-9, std::abs(off[3]))};
    V3 left[2]; for (int b : {0, 1}) { double fast = 0; for (int i = 0; i < 3+b; i++) fast += rate[i]*dot(way[b], axis[i]); left[b] = spun[b]-spins[b]*fast*way[b]; }
    // Jerked too hard for how that pull changes to be solved for, it is taken to stay as it is.
    for (double part = dt*dt; ; part = 0) {
        for (int i = 0; i < 4; i++) {
            const double k = i < 3 ? shoulder : elbow, damp = 2*ARM_DAMPED*std::sqrt(k*mass[i][i]);
            next[i] = dt*damp*off[i]+dt*dt*(load[i]+(i < 3 ? dot(axis[i], posed) : 0))+dt*((i < 3 ? dot(axis[i], left[0]) : 0)+dot(axis[i], left[1]));
            for (int n = 0; n < 4; n++) next[i] += dt*weighs[n/2]*dot(by[n][i], pace[n]);
            for (int j = 0; j < 4; j++) { next[i] += (mass[i][j]+part*eases[i][j])*off[j]; a[i][j] = mass[i][j]+part*eases[i][j]; }
            for (int b = 0; b < 2; b++) if (i < 3+b) for (int j = 0; j < 3+b; j++) next[i] += dt*spins[b]*dot(axis[i], way[b])*dot(axis[j], way[b])*rate[j];
            a[i][i] += dt*damp+dt*dt*std::min(k, most[i/3]);
        }
        if (root(a) || !part) break;
    }
    through(a, next);
}

// On to where its joints were found to go.
void Knocked::step(double dt)
{
    for (int i = 0; i < 4; i++) { rate[i] = (next[i]-off[i])/dt; off[i] = next[i]; }
    carry(); last = pose; shape = Shape(pose, off);
}

// Two parts that may touch: a bone of an arm, and one of another body, of another arm, of its own body or (rival -1) of a goal.
struct Near { int who, bone, rival, other; };
// One push along what it does to each side: up to two arms' joints, or an arm's and a body. closes: how fast they come together but for that.
struct Row { V3 way; Four moves[2], gives[2]; double body[4], closes, light, impulse; };
// both: what a rub one way does the other way; slips: how far from holding the rub is; quick, hard: how fast one goes past the other, and at it.
// Flesh is soft at first and hard once it is pressed in: two springs, of which the harder pushing one counts.
struct Spring { double depth = 0, stiffness = 0, damping = 0; };
struct Touch { int arm[2] = {-1, -1}, body = -1; Near near = {}; Spring soft = {}, firm = {}; double settled = 0, grip = 0, both = 0, slips = 0, quick = 0, hard = 0; Row push = {}, rub[2] = {}; V3 at = {}, spots[2] = {}; };

struct Swings {
    Press &press; std::vector<Knocked> arms; std::vector<std::array<int, 2>> which; std::vector<Near> near; std::vector<Touch> touches; std::vector<std::array<double, 4>> fast, by;       // fast: how much faster each body goes; by: how readily

    Swings(Press &press) : press(press), which(press.many, {-1, -1}), fast(press.many, {0, 0, 0, 0}), by(press.many) {}
    void run();
    void look();
    void knock(int who, Side side);
    int arm(int who, int bone) const { return who >= 0 && of_arm(bone) ? which[who][side_of(bone)] : -1; }
    Rod part(int who, int bone, double share, int beside);
    V3 speed(int who, int bone, double s);
    bool touch(const Near &n, double share, double dt, Touch &out);
    void ends(int n);
    void meet(double share, double dt);
    void solve(double dt);
    void tell(const Touch &t);
};

Bones held(const Body &body, Side side, const Four &off)
{
    // Its hand as it would lie on the arm in its pose.
    const Posing &h = body.held[side]; const V3 hand = body.solid.side[side].hand.other-body.solid.side[side].hand.one;
    return {{h.arm.shoulder, h.arm.elbow, h.arm.wrist, h.arm.wrist+turned(-off[3]*h.axis, turned({-off[0], -off[1], -off[2]}, hand))}, h.axis};
}

// Takes one arm up: from its last tick, or at rest in its pose.
void Swings::knock(int who, Side side)
{
    const Player &p = press.players[who]; const Swung &s = p.swung[side]; const Body &now = press.now[who], &before = press.earlier(who); Knocked k = {}; k.who = who; k.side = side; k.was = s.given();
    const double upper = UPPER_ARM*p.height, fore = FOREARM*p.height; const Lumps &l = lumps(); Four then = {};
    for (int b : {0, 1}) { k.weighs[b] = .5*l.mass[b]*p.mass; k.spins[b] = l.about[b]*square(b ? fore : upper)*p.mass; }
    // Set for a push, or at work, shoulder and elbow hold harder, as soon as its wrist does; thrown up or swung along, an arm is loose.
    const double works = p.dive.given() ? (p.dive.falls ? p.dive.saves(press.time) : p.dive.laid_out(press.time)) : p.hands[side].given() ? p.hands[side].arm.share : 0;
    const double tense = std::min(share(p.wrists[side].tense), std::max(braces(p), share(works))), strong = p.bracing()/(BRACE[0]+BRACE[1]*STRENGTH);
    k.shoulder = ARM_HOLDS[0]+tense*(ARM_HOLDS[1]*strong-ARM_HOLDS[0]); k.elbow = ARM_HOLDS[2]+tense*(ARM_HOLDS[3]*strong-ARM_HOLDS[2]); k.strong[0] = ARM_STRENGTH[0]*strong; k.strong[1] = ARM_STRENGTH[1]*strong;
    if (k.was) {
        const auto world = [&](const Body &body, V3 v) { const Posed as(body.person); return as.laid_down(as.own(v)); };
        const auto four = [](V3 v, double w, Four &to) { to[0] = v.x; to[1] = v.y; to[2] = v.z; to[3] = w; };
        four(world(now, s.turn), s.bend, k.off); four(world(before, s.turn), s.bend, then); four(world(now, s.turning), s.bending, k.rate); k.went = s.went;
    }
    k.from = k.last = held(before, side, then); k.to = held(now, side, k.off);
    if (k.was) { for (int i = 0; i < 4; i++) then[i] -= press.dt*k.rate[i]; k.settle_in(k.from, then); k.carry(); }
    k.settle_in(k.to, k.off); k.follow(press.dt);
    which[who][side] = int(arms.size()); arms.push_back(k);
}

// A bone that share of the way through the tick; an arm's as its joints now have it.
Rod Swings::part(int who, int bone, double share, int beside)
{
    if (who < 0) return goal(press.players[beside].at.x).part[bone-BONES];
    const Rod &now = press.now[who].rod[bone];
    if (const int n = arm(who, bone); n >= 0) { const V3 *at = arms[n].shape.at+within(bone)-2; return rod(middle(at[0], at[1]), .5*(at[0]-at[1]), now.radius, now.taper); }
    if (share == 1) return now;
    const Rod &was = press.earlier(who).rod[bone]; return rod(between(was.centre, now.centre, share), between(was.axis, now.axis, share), now.radius, now.taper);
}
// How fast its body and pose have a spot of it go.
V3 Swings::speed(int who, int bone, double s)
{
    if (who < 0) return {0, 0, 0};
    if (const int n = arm(who, bone); n >= 0) { const V3 *moved = arms[n].moved+within(bone)-2; return between(moved[1], moved[0], .5+.5*s); }
    // Faster than any limb goes, it did not go there: its pose is drawn anew.
    const V3 goes = press.motion(who, bone, s), body = raised(press.players[who].velocity(), 0); return apart(goes, body) < LIMB_FASTEST ? goes : body;
}

bool Swings::touch(const Near &n, double share, double dt, Touch &out)
{
    const Rod x = part(n.who, n.bone, share, n.who), y = part(n.rival, n.other, share, n.who);
    if (x.radius == STUD_TIP || y.radius == STUD_TIP) return false;
    // What it strikes may leave at twice its speed, and further out at more.
    const V3 comes = speed(n.rival, n.other, 0)-speed(n.who, n.bone, 0); const double reach = 1.2*dt*(4*size(comes)+5); Meets meets[5];
    if (!nearest(x, y, reach, meets) || !meets[0].apart) return false;
    const Meets &m = meets[0]; Touch t; t.near = n; t.arm[0] = arm(n.who, n.bone); t.arm[1] = arm(n.rival, n.other); const bool own = n.who == n.rival;
    // A hand on the body it goes for, or a forearm that bars it, presses as its muscles have it (use_arms): only what goes deeper than flesh gives knocks it.
    const auto uses = [&](int one, int bone, int other) { return one >= 0 && other >= 0 && of_arm(bone) && press.players[one].hands[side_of(bone)].given() && press.players[one].hands[side_of(bone)].who == press.who[other]; };
    const bool gives = own || uses(n.who, n.bone, n.rival) || uses(n.rival, n.other, n.who);
    t.settled = SETTLED_DEPTH;
    const double depth = x.thick(m.s)+y.thick(m.t)-m.apart, flesh = FLESH[zone_of(n.bone)]+FLESH[zone_of(n.other)], soft = gives ? 0 : LIMB_STIFFNESS;
    t.soft = {depth, soft}; t.firm = {depth-flesh*(1-soft/ARM_FLESH), ARM_FLESH};
    t.spots[0] = x.at(m.s); t.spots[1] = y.at(m.t);
    const V3 normal = (1/m.apart)*m.line, square_ = across(std::abs(normal.z) < .7 ? V3{0, 0, 1} : V3{1, 0, 0}, normal), first = unit(square_), ways[] = {normal, first, cross(normal, first)}, goes = speed(n.rival, n.other, m.t)-speed(n.who, n.bone, m.s);
    t.at = t.spots[1]+y.thick(m.t)*normal;
    const bool bared = bare(n.bone) != (n.rival >= 0 && bare(n.other)); const double wet = n.rival < 0 ? press.players[n.who].wet : (press.players[n.who].wet+press.players[n.rival].wet)/2, *g = press.grips+(bared ? 0 : 2);
    t.grip = g[0]+(g[1]-g[0])*wet;
    if (n.rival >= 0 && !own && t.arm[1] < 0) t.body = n.rival;
    double sum = 0;
    for (int k = 0; k < 3; k++) {
        Row &r = k ? t.rub[k-1] : t.push; r.way = ways[k]; r.closes = dot(r.way, goes); double v = r.closes;
        for (int side : {0, 1}) if (t.arm[side] >= 0) {
            const Knocked &a = arms[t.arm[side]]; V3 moves[4]; a.shape.moves(within(side ? n.other : n.bone)-2, t.spots[side], moves);
            for (int i = 0; i < 4; i++) { r.moves[side][i] = (side ? -1 : 1)*dot(r.way, moves[i]); v -= r.moves[side][i]*a.rate[i]; }
        }
        if (t.body >= 0) { const double way[] = {r.way.x, r.way.y, r.way.z, cross(flat(t.at)-press.players[t.body].middle(), flat(r.way))}; for (int i = 0; i < 4; i++) { r.body[i] = way[i]; v += way[i]*fast[t.body][i]; } }
        sum += v*v; if (!k) t.hard = v;
    }
    t.quick = std::sqrt(sum); out = t; return true;
}

// Every arm that is knocked already, or about to be, and all it may touch.
void Swings::look()
{
    static const auto own = [] { std::vector<std::array<int, 2>> arms; for (const auto &[m, n] : own_pairs()) if (of_arm(m) || of_arm(n)) arms.push_back({m, n}); return arms; }();
    for (int i = 0; i < press.many; i++) for (Side side : {LEFT, RIGHT}) if (press.players[i].swung[side].given()) knock(i, side);
    std::vector<double> reach(press.many, 0.);          // of a ball round all of a body, from its place on the turf
    for (int i = 0; i < press.many; i++) {
        const Player &p = press.players[i]; const V3 place = raised(p.place(), 0); by[i] = {1/p.mass, 1/p.mass, (p.dive.given() && p.dive.falls) || off_feet(p, press.time) ? 1/p.mass : 0, 1/(p.mass*p.turn_inertia())};
        if (!press.near[i].empty()) for (const Rod &rod : press.now[i].rod) reach[i] = std::max(reach[i], apart(rod.centre, place)+rod.span);
    }
    // All within ``room`` of one arm. Of two arms that both ask, the first has it.
    const auto beside = [&](int i, Side side, double room, auto asks, auto take) {
        const Player &p = press.players[i]; const Rod *rods = press.now[i].rod; const int first = bone_of(side, 2); const V3 middle = rods[first+1].centre; double wide = room;
        const auto close = [&](const Rod &x, const Rod &y) { const V3 d = x.centre-y.centre; return dot(d, d) < square(x.span+y.span+room); };
        const auto mine = [&](int j, int other) { return !of_arm(other) || !asks(j, side_of(other)) || i < j || (i == j && side < side_of(other)); };
        for (int k : {0, 1, 2}) wide = std::max(wide, apart(rods[first+k].centre, middle)+rods[first+k].span+room);
        for (int j : press.near[i]) if (apart(middle, raised(press.players[j].place(), 0)) < wide+reach[j]) for (int other = 0; other < BONES; other++) {
            // First, what the arm as a whole is near.
            const Rod &y = press.now[j].rod[other]; const V3 d = middle-y.centre;
            if (dot(d, d) < square(wide+y.span) && mine(j, other)) for (int k : {0, 1, 2}) if (close(rods[first+k], y)) take(Near{i, first+k, j, other});
        }
        if (const Post &posts = goal(p.at.x); std::abs(p.at.x-posts.part[0].centre.x) < 1.5 && std::abs(p.at.y-34) < 5.5)
            for (int k : {0, 1, 2}) for (int post = 0; post < 3; post++) if (close(rods[first+k], posts.part[post])) take(Near{i, first+k, -1, BONES+post});
        for (const auto &[m, n] : own) for (const auto &[one, other] : {std::array<int, 2>{m, n}, std::array<int, 2>{n, m}})
            if (of_arm(one) && side_of(one) == side && close(rods[one], rods[other]) && mine(i, other)) take(Near{i, one, i, other});
    };
    // Only of an arm that is on its own body, or all but on something else, is it asked how it moves.
    const auto still = [&](int i, int side) { return which[i][side] < 0; }; std::vector<Near> may;
    for (int i = 0; i < press.many; i++) {
        const Player &p = press.players[i]; const double x = goal(p.at.x).part[0].centre.x;
        // (An arm its pose alone has deep in its own body is let be, but by one lying or beside others.)
        if (!press.near[i].empty() || (std::abs(p.at.x-x) < 1.5 && std::abs(p.at.y-34) < 5.5) || (p.dive.given() && p.dive.falls) || !still(i, LEFT) || !still(i, RIGHT))
            for (Side side : {LEFT, RIGHT}) if (still(i, side)) beside(i, side, .05, still, [&](const Near &n) { Meets meets[5]; if (nearest(part(n.who, n.bone, 1, n.who), part(n.rival, n.other, 1, n.who), n.who == n.rival ? 0 : .05, meets)) may.push_back(n); });
    }
    for (const Near &n : may) if (Touch t; touch(n, 1, press.dt, t) && (t.soft.stiffness ? t.soft : t.firm).depth+press.dt*std::max(0., t.hard) > 0) {
        if (t.arm[0] < 0) knock(n.who, side_of(n.bone));
        if (t.arm[1] < 0 && n.rival >= 0 && of_arm(n.other)) knock(n.rival, side_of(n.other));
    }
    const auto swings = [&](int i, int side) { return which[i][side] >= 0; };
    for (int i = 0; i < press.many; i++) for (Side side : {LEFT, RIGHT}) if (swings(i, side)) beside(i, side, .3, swings, [&](const Near &n) { Meets meets[5]; if (nearest(part(n.who, n.bone, 1, n.who), part(n.rival, n.other, 1, n.who), .2, meets)) near.push_back(n); });
}

// Where the joints end, as pushes on them.
void Swings::ends(int n)
{
    const Knocked &a = arms[n]; const Posing &h = press.now[a.who].held[a.side]; const V3 way = unit(a.shape.at[1]-a.shape.at[0]), was = unit(a.pose.at[1]-a.pose.at[0]), out = sign(a.side)*cross(h.up, h.ahead);
    double turns = .2; for (int i = 0; i < 4; i++) turns += std::abs(a.next[i]-a.off[i]);
    const auto add = [&](double depth, const Four &moves) {
        if (depth < -turns) return;
        Touch t; t.arm[0] = n; t.firm = {depth, JOINT_STOPS}; t.settled = .05; std::copy_n(moves, 4, t.push.moves[0]); touches.push_back(t);
    };
    // The shoulder's range is over half a turn round from back to front, so being on the right side of either edge will do.
    const V3 edges[] = {std::cos(SHOULDER_FLEXION[0])*h.ahead+std::sin(SHOULDER_FLEXION[0])*h.up, -std::cos(SHOULDER_FLEXION[1])*h.ahead-std::sin(SHOULDER_FLEXION[1])*h.up, out}; const double least[] = {0, 0, std::sin(SHOULDER_ABDUCTION)}; double deep[3];
    for (int e = 0; e < 3; e++) deep[e] = std::asin(std::clamp(std::min(least[e], dot(was, edges[e])), -1., 1.))-std::asin(std::clamp(dot(way, edges[e]), -1., 1.));
    for (int e : {deep[0] < deep[1] ? 0 : 1, 2}) { Four moves = {}; const V3 round = cross(way, edges[e]); for (int i = 0; i < 3; i++) moves[i] = dot(a.shape.axis[i], round)/std::max(.01, size(round)); add(deep[e], moves); }
    const double folded = std::acos(std::clamp(dot(was, unit(a.pose.at[2]-a.pose.at[1])), -1., 1.));
    add(-folded-a.off[3], {0, 0, 0, 1}); add(a.off[3]-std::max(0., ELBOW_FLEXION-folded), {0, 0, 0, -1});
}

// All that touches the arms: of what is one piece (a trunk, a leg, an arm) only the part that is deepest.
void Swings::meet(double share, double dt)
{
    touches.clear(); const auto piece = [](int bone) { return bone < 2 ? 0 : bone >= BONES ? bone : bone >= TRUNK_FROM ? 1 : 2+2*side_of(bone)+of_arm(bone); };
    for (const Near &n : near) if (Touch t; touch(n, share, dt, t)) {
        const auto same = std::find_if(touches.begin(), touches.end(), [&](const Touch &u) { return u.near.who == n.who && u.near.bone == n.bone && u.near.rival == n.rival && piece(u.near.other) == piece(n.other); });
        if (same == touches.end()) touches.push_back(t); else if (t.firm.depth > same->firm.depth) *same = t;
    }
    for (size_t n = 0; n < arms.size(); n++) ends(int(n));
}

// Every push at once with the joints' springs, none ever pulling. What rubs stops the slip, by no more than its grip on what presses.
void Swings::solve(double dt)
{
    const auto speed = [&](const Touch &t, const Row &r) {
        double v = r.closes; if (t.body >= 0) for (int i = 0; i < 4; i++) v += r.body[i]*fast[t.body][i];
        for (int side : {0, 1}) if (t.arm[side] >= 0) { const Knocked &a = arms[t.arm[side]]; for (int i = 0; i < 4; i++) v -= r.moves[side][i]*(a.next[i]-a.off[i])/dt; }
        return v;
    };
    const auto give = [&](const Touch &t, Row &r, double more) {
        r.impulse += more; if (t.body >= 0) for (int i = 0; i < 4; i++) fast[t.body][i] -= more*by[t.body][i]*r.body[i];
        for (int side : {0, 1}) if (t.arm[side] >= 0) for (int i = 0; i < 4; i++) arms[t.arm[side]].next[i] += dt*more*r.gives[side][i];
    };
    const auto ready = [&](const Touch &t, Row &r) {
        r.light = r.impulse = 0; if (t.body >= 0) for (int i = 0; i < 4; i++) r.light += square(r.body[i])*by[t.body][i];
        for (int side : {0, 1}) if (t.arm[side] >= 0) { std::copy_n(r.moves[side], 4, r.gives[side]); through(arms[t.arm[side]].holds, r.gives[side]); for (int i = 0; i < 4; i++) r.light += r.moves[side][i]*r.gives[side][i]; }
    };
    for (Touch &t : touches) {
        ready(t, t.push); const double comes = speed(t, t.push);
        for (Spring *s : {&t.soft, &t.firm}) s->damping = s->stiffness*CONTACT_DAMPING/CONTACT_STIFFNESS*std::clamp((s->depth+.5*dt*comes)/t.settled, 0., 1.);
        if (!t.grip) continue;
        for (Row &r : t.rub) ready(t, r);
        t.both = 0; if (t.body >= 0) for (int i = 0; i < 4; i++) t.both += t.rub[0].body[i]*by[t.body][i]*t.rub[1].body[i];
        for (int side : {0, 1}) if (t.arm[side] >= 0) for (int i = 0; i < 4; i++) t.both += t.rub[0].moves[side][i]*t.rub[1].gives[side][i];
    }
    // Until they agree: a light arm between two bodies takes many rounds, and left short of it the bodies come through.
    double most = 1, change = 1;
    for (int round = 0; round < 500 && change > 1e-4*most; round++) {
        most = change = 0;
        for (Touch &t : touches) {
            Row &p = t.push; const double v = speed(t, p); double more = -p.impulse;
            for (const Spring &s : {t.soft, t.firm}) more = std::max(more, (dt*(s.stiffness*(s.depth+dt*v)+s.damping*v)-p.impulse)/(1+dt*(dt*s.stiffness+s.damping)*p.light));
            // Two that a pose has put deep in each other come apart no faster than limbs are pushed.
            if (t.near.who != t.near.rival || t.near.bone) more = std::max(-p.impulse, std::min(more, (v+std::max(GIVE_SPEED, t.hard))/p.light));
            give(t, p, more);
            if (!more && !p.impulse && (!t.grip || (!t.rub[0].impulse && !t.rub[1].impulse))) continue;
            most = std::max(most, p.impulse); change = std::max(change, std::abs(more));
            if (!t.grip) continue;
            // What is left to stop is x, y; rubs stop it all if they can, and else are as hard as they may be and straight against the slip that is left: (what they do + slips) rubs = x, y for
            // the slips that make them so (Newton, a step a round).
            Row &one = t.rub[0], &two = t.rub[1]; const double x = speed(t, one)+one.light*one.impulse+t.both*two.impulse, y = speed(t, two)+two.light*two.impulse+t.both*one.impulse, limit = t.grip*p.impulse; double u = 0, w = 0;
            if (limit > 0) {
                const double least = 1e-9*(1+one.light+two.light), A = one.light+least+t.slips, C = two.light+least+t.slips, D = A*C-t.both*t.both; u = (C*x-t.both*y)/D; w = (A*y-t.both*x)/D;       // (a little: nothing gives along a straight arm, or at two shoulders)
                const double size = std::sqrt(u*u+w*w); if (size > 0) t.slips = std::max(0., t.slips+size*size*D/(C*u*u-2*t.both*u*w+A*w*w)*(size/limit-1));
                if (size > limit) { u *= limit/size; w *= limit/size; }
            }
            for (int k : {0, 1}) { const double add = (k ? w : u)-t.rub[k].impulse; give(t, t.rub[k], add); change = std::max(change, std::abs(add)); }
        }
    }
}

// What a touch did to the two bodies.
void Swings::tell(const Touch &t)
{
    const int a = t.near.who, b = t.near.rival;
    if (!t.push.impulse || t.near.bone == 0 || a == b) return;
    const V2 impulse = flat(t.push.impulse*t.push.way+t.rub[0].impulse*t.rub[0].way+t.rub[1].impulse*t.rub[1].way);
    for (int n : {0, 1}) if (const int key = n ? b : a; key >= 0) { const V2 own = (n ? -1. : 1.)*impulse; press.pushes[key].push_back({own, t.at.z, cross(flat(t.at)-press.players[key].middle(), own)}); }
    if (b < 0) return;
    press.notice(a, b); press.notice(b, a); hurt(press, a, t.near.bone, t.spots[0], b, t.near.other, t.spots[1], t.hard);
}

void Swings::run()
{
    look();
    if (arms.empty()) return;
    // A tick in which something goes by fast is taken in two: a brush is over in two or three (small steps, not more rounds: Macklin et al. 2019, doi 10.1145/3309486.3340247).
    meet(1, press.dt); int steps = 1; for (const Touch &t : touches) if (t.quick*press.dt > .005) steps = 2;
    const double dt = press.dt/steps;
    for (int n = 1; n <= steps; n++) {
        for (Knocked &a : arms) a.feel(between(a.from, a.to, double(n)/steps), dt);
        meet(double(n)/steps, dt); solve(dt);
        for (Knocked &a : arms) a.step(dt);
        for (const Touch &t : touches) tell(t);
    }
    for (Knocked &a : arms) {
        Player &p = press.players[a.who]; Swung &s = p.swung[a.side]; const Posed as(press.now[a.who].person); double still = 0; bool touched = false;
        for (int i = 0; i < 4; i++) still = std::max({still, std::abs(a.off[i])/.005, std::abs(a.rate[i])/.05});
        for (const Touch &t : touches) touched |= t.push.impulse && (t.arm[0] >= 0 && &arms[t.arm[0]] == &a);
        if (still < 1 && !touched) { s = none<Swung>(); continue; }
        const auto own = [&](const Four &v) { const V3 w = as.laid_down({v[0], v[1], v[2]}, true); return V3{dot(flat(w), as.forward), cross(as.forward, flat(w)), w.z}; };
        s = {own(a.off), a.off[3], own(a.rate), a.rate[3], a.went};
    }
}

}

void swing_arms(Press &press) { Swings(press).run(); }
