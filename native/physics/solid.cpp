// No body goes deeper into another than flesh gives.
#include "physics/press.hpp"
#include <array>
#include <cstring>

double Rod::along(V3 point) const
{
    if (!square) return 0;
    const V3 d = point-centre; double s = dot(d, axis)/square;
    // A sloping side is met square to it, so nearer the thick end.
    if (taper) s += taper*std::sqrt(std::max(0., dot(d, d)-s*s*square)/(square*(square-taper*taper)));
    return std::clamp(s, -1., 1.);
}
Rod rod(V3 centre, V3 axis, double radius, double taper) { const double square = dot(axis, axis); return {centre, axis, radius, taper, square, radius+std::abs(taper)+std::sqrt(square)}; }

static_assert(sizeof(Person)%sizeof(double) == 0);
void pose(Body &body, const Player &p, double time, bool turned, bool connected, bool acting, Body *spare)
{
    const Person person(p, time, connected, acting); const auto same = [&](const Body &b) { return b.made && !std::memcmp(&person, &b.person, sizeof person); };
    if (same(body)) return;
    if (spare && same(*spare)) return std::swap(body, *spare);
    if (acting && !p.strides()) within_reach(p, time, connected);
    body.made = false; body.person = person; lay_out(body, turned); body.made = true;
}

// Whether it is in the air, and up as its gait has it.
bool off_feet(const Player &p, double time) { return !p.dive.given() && p.rises() && (p.airborne(time) || p.gait.airborne()); }

namespace {

constexpr int ROUNDS = 24; constexpr double NEAR = 1e-3;    // how often the contacts of a tick are gone over, and how near (m, or m/s) is near enough
constexpr int MOVES = 18;                               // hips across the turf (x, y), up, turned; chest bent back (x, y); each hand and foot
enum { LEFT_ARM, RIGHT_ARM, LEFT_LEG, RIGHT_LEG, LIMBS_ };
struct Term { int move; double share; };
struct Terms { int many = 0; Term at[7]; void add(int move, double share) { at[many++] = {move, share}; } };
struct Spot { double s, t; V3 line; double apart; };

// How much of a push at ``s`` along a limb moves it about its root: next to that (under GOES_ROUND) it cannot go round.
constexpr double GOES_ROUND = .35;
constexpr double swings(int bone, double s) { const int i = within(bone); return i < 0 || i == 4 ? 1 : i == 1 || i == 2 ? .25-.25*s : .75-.25*s; }
constexpr bool of_arm(int bone) { const Zone zone = zone_of(bone); return zone == AT_ARM || zone == AT_HAND; }

// Where two parts less than ``reach`` from touching are nearest, and the ends of either for two that lie along each other.
int nearest(const Rod &a, const Rod &b, double reach, Spot out[5])
{
    const V3 d = a.centre-b.centre;
    if (dot(d, d) >= square(a.span+b.span+reach)) return 0;
    const double aa = a.square, bb = b.square, ab = dot(a.axis, b.axis), da = dot(d, a.axis), db = dot(d, b.axis), sq = aa*bb-ab*ab;
    const auto on_a = [&](double t) { return std::clamp((ab*t-da)/aa, -1., 1.); }; const auto on_b = [&](double s) { return std::clamp((ab*s+db)/bb, -1., 1.); };
    double s = sq > 1e-9*aa*bb ? std::clamp((ab*db-bb*da)/sq, -1., 1.) : 0, t = 0;
    for (int i = 0; i < 2; i++) { t = on_b(s); s = on_a(t); }
    const double where[5][2] = {{s, t}, {1, on_b(1)}, {-1, on_b(-1)}, {on_a(1), 1}, {on_a(-1), -1}}; int n = 0;
    for (int i = 0; i < (ab*ab > .75*aa*bb ? 5 : 1); i++) {
        const double u = where[i][0], v = where[i][1]; const V3 line = d+u*a.axis-v*b.axis; const double far = size(line);
        if (0 < far && far < a.thick(u)+b.thick(v)+reach) out[n++] = {u, v, line, far};
    }
    return n;
}

// The ways one body can give this tick, and how far it has.
struct Moves {
    const Player &p; const Body &body; V2 middle; double go[MOVES] = {}, by[MOVES] = {}, by_hips[4], most, bends_left, stays[2]; const double *gone;
    bool fallen, flies, strides, stands[2], free[LIMBS_];

    // ``gone`` is how far it has been moved (as its first four moves) already this tick and ``most`` how far (m) that may be: what came together in a tick is undone, no more.
    Moves(const Player &player, const Body &body, double time, unsigned held, const double *went, double furthest)
        : p(player), body(body), middle(p.middle()), most(furthest), gone(went)
    {
        const bool down = p.dive.given(), jumps = p.airborne(time); const double m = p.mass;
        fallen = down && p.dive.falls; flies = off_feet(p, time); strides = !down && !jumps;
        by[0] = by[1] = 1/m; by[3] = 1/(m*p.turn_inertia()); by[4] = by[5] = 1/(BENDS[1]*m);
        by_hips[0] = by_hips[1] = by_hips[2] = 1/m; by_hips[3] = by[3];
        if (fallen || flies) by[2] = 1/m;
        for (Side side : {LEFT, RIGHT}) {
            stands[side] = strides && p.gait.feet[side].planted();
            stays[side] = stands[side] ? 1 : fallen ? 1-p.dive.loose(time) : 0;     // going down or getting up its feet are on the turf, however high it is held
            // An arm that presses on somebody has its chest behind it; a loose one goes round it.
            const Hand &hand = p.hands[side]; const double arm = hand.given() && hand.holds() ? BENDS[1] : LIMB_MASS[0];
            free[side] = !(held>>side&1); free[LEFT_LEG+side] = !(held>>(LEFT_LEG+side)&1) && !stands[side] && (!down || fallen);
            for (int k = 0; k < 3; k++) {
                if (free[side]) by[6+3*side+k] = 1/(arm*m);
                if (free[LEFT_LEG+side] && !(k == 2 && strides)) by[12+3*side+k] = 1/(LIMB_MASS[1]*m);      // a stride's foot is moved along the turf
            }
        }
        bends_left = std::max(0., BENDS[0]-size(p.bent));
    }

    // How much of each move goes into closing the gap at ``point``.
    Terms terms(int bone, double s, V3 point, V3 n) const
    {
        Terms out; const bool leg = of_leg(bone);
        if (of_half(bone)) {
            const int limb = (leg ? LEFT_LEG : LEFT_ARM)+side_of(bone), first = 6+3*limb; const double along = swings(bone, s);
            if (free[limb] && along >= GOES_ROUND) {
                const double way[] = {n.x, n.y, n.z};
                for (int k = 0; k < 3; k++) if (by[first+k]) out.add(first+k, along*way[k]);
                return out;
            }
        }
        const double share = leg ? 1-stays[side_of(bone)]*(1-::share(point.z/(.53*p.height))) : 1;     // its boot stays where it is
        const V2 off = flat(point)-middle; const double way[] = {n.x, n.y, n.z, cross(off, flat(n))};
        if (share > .15) for (int k = 0; k < 4; k++) if (by[k] && way[k]) out.add(k, share*way[k]);
        if (const double bends = bending(bone); bends && !fallen) { out.add(4, bends*n.x); out.add(5, bends*n.y); }
        return out;
    }

    // Hold every move within what joints allow; what is held gives no more.
    void limit()
    {
        const V2 now = {gone[0]+go[0], gone[1]+go[1]}, bent = {go[4]+p.bent.x, go[5]+p.bent.y};
        if (const double far = size(now); far > most) { go[0] = now.x*most/far-gone[0]; go[1] = now.y*most/far-gone[1]; by[0] = by[1] = 0; }
        if (const double far = size(bent); far > BENDS[0]) { go[4] = bent.x*BENDS[0]/far-p.bent.x; go[5] = bent.y*BENDS[0]/far-p.bent.y; by[4] = by[5] = 0; }
        const double turned = gone[3]+go[3], round = 2*most/p.height;       // its head and feet no further either
        if (std::abs(turned) > round) { go[3] = std::copysign(round, turned)-gone[3]; by[3] = 0; }
        if (const double up = gone[2]+go[2]; fallen && std::abs(up) > most) { go[2] = std::copysign(most, up)-gone[2]; by[2] = 0; }
        if (fallen && go[2] < -p.dive.over) { go[2] = -p.dive.over; by[2] = 0; }
    }
    bool any() const { for (double v : go) if (v) return true; return false; }
    V3 limb(int which) const { const double *v = go+6+3*which; return {v[0], v[1], v[2]}; }
    void move(Player &q, double time) const;            // where the moves so far have it
};

void Moves::move(Player &q, double time) const
{
    const Posed as(body.person); Dive &dive = q.dive; const V2 forward = heading(q.at.facing), centre = middle;
    for (int n = 0; n < LIMBS_; n++) {
        V3 v = limb(n);
        if (!free[n] || !(v.x || v.y || v.z)) continue;
        if (n >= LEFT_LEG && strides) { Foot &foot = q.gait.feet[n-LEFT_LEG]; foot.astray = foot.astray+std::min(1., GIVE_MOST*q.height/size(v))*flat(v); continue; }     // no further than any other limb
        if (fallen) v = as.rotated(v, time, true); else if (dive.given()) v = as.slid(v, true);
        v = {dot(flat(v), forward), cross(forward, flat(v)), v.z}; V3 &aside = q.aside[n];
        // From where the arm really is: a push its joints did not follow would add up until the hand is sent through its own shoulder.
        if (n < LEFT_LEG && given(aside.x)) aside = body.aside[n];
        if (given(aside.x)) v = v+aside;
        const double far = size(v);
        aside = std::min(1., GIVE_MOST*q.height/(far ? far : 1))*v;
    }
    q.bent = q.bent+V2{go[4], go[5]};
    if (go[2]) {
        if (fallen) { dive.over = std::max(0., dive.over+go[2]); if (go[2] > 0) dive.over_rate = std::max(dive.over_rate, 0.); }
        else if (flies) q.gait.rise.z += go[2];
    }
    if (go[3] && dive.given()) { const V2 turn = heading(go[3]); dive.direction = dive.direction.x*turn+dive.direction.y*leftwards(turn); }
    // It turns about its middle, not its hips.
    const V2 off = q.place()-centre; q.at.x += go[0]-go[3]*off.y; q.at.y += go[1]+go[3]*off.x;
    if (go[3]) q.at.facing = wrapped(q.at.facing+go[3]);
}

struct Contact { int one, other; double depth; V3 normal; int x; double s; int y; double t; double firm, loose, deeper; const Rod *at; };

// Where two bodies' parts touch, or a body and a post: the deepest the bodies may be let go, and the limbs. What is deeper already than flesh
// gives, as limbs a pose had put there, gets no deeper, and limbs come out of it by ``ease``.
template<class Skip> void touches(int one, const Rod *a, const Rod *was_a, int other, const Rod *b, const Rod *was_b, int parts, double ease, Skip skip, std::vector<Contact> &out)
{
    constexpr double reach = .06; V3 low = {FAR, FAR, FAR}, high = -low; const bool post = other < 0;
    for (int j = 0; j < parts; j++) {
        const V3 c = b[j].centre; const double r = b[j].span;
        low = {std::min(low.x, c.x-r), std::min(low.y, c.y-r), std::min(low.z, c.z-r)}; high = {std::max(high.x, c.x+r), std::max(high.y, c.y+r), std::max(high.z, c.z+r)};
    }
    for (int i = 0; i < BONES; i++) {
        const Rod &x = a[i]; const double r = x.span+reach;
        if (x.radius == STUD_TIP || x.centre.x+r < low.x || x.centre.x-r > high.x || x.centre.y+r < low.y || x.centre.y-r > high.y || x.centre.z+r < low.z || x.centre.z-r > high.z) continue;
        for (int j = 0; j < parts; j++) {
            const Rod &y = b[j]; Spot now[5], then[5]; int n;
            if (y.radius == STUD_TIP || !(n = nearest(x, y, reach, now)) || skip(i, j)) continue;
            const int m = nearest(was_a[i], was_b[j], reach, then); double was = 0;
            for (int k = 0; k < m; k++) was = std::max(was, was_a[i].thick(then[k].s)+was_b[j].thick(then[k].t)-then[k].apart);
            if (m && dot(then[0].line, now[0].line) < 0) {
                // Through each other since the last tick: back the way they came.
                const V3 way = (1/then[0].apart)*then[0].line;
                now[0].apart = dot(now[0].line, way); now[0].line = way; n = 1;
            }
            const double gives = FLESH[zone_of(i)]+FLESH[zone_of(post ? BONES : j)], firm = std::max(gives, was), loose = gives+(firm-gives)*ease;
            for (int k = 0; k < n; k++) {
                const Spot &spot = now[k]; const double depth = x.thick(spot.s)+y.thick(spot.t)-spot.apart;
                if (depth > std::min(firm, loose)-.03) out.push_back({one, other, depth, unit(spot.line), i, spot.s, post ? BONES : j, spot.t, firm, loose, m ? depth-was : 0, &x});
            }
        }
    }
}

// Which parts of one body can meet: not those joined, nor those that always lie together.
const std::vector<std::array<int, 2>> &own_pairs()
{
    static const std::vector<std::array<int, 2>> pairs = [] {
        const auto one_limb = [](int m, int n) {
            const bool thighs = zone_of(m) == AT_THIGH || zone_of(n) == AT_THIGH;
            if (of_half(m) && of_half(n) && (side_of(m) == side_of(n) || (zone_of(m) == AT_THIGH && zone_of(n) == AT_THIGH))) return true;
            return (thighs && (of_trunk(m) || of_trunk(n))) || (of_half(m) && within(m) == 2 && of_trunk(n));      // an upper arm
        };
        std::vector<std::array<int, 2>> out;
        for (int i = 2; i < TRUNK_FROM; i++) for (int j = 0; j < BONES; j++) if ((j < i || of_trunk(j)) && i != j && !one_limb(i, j)) out.push_back({i, j});
        return out;
    }();
    return pairs;
}

// What is wanted, what counts towards it (its value now, how readily that moves, how much of it counts), the most of it, how much was given so
// far, and whose joints are to be kept within what they allow.
struct Row {
    double want, most, given = 0; int many = 0; struct { double *go; const double *by; double share; } at[14]; Moves *after[2] = {};
    void add(double *go, const double *by, double share) { at[many++] = {go, by, share}; }
    double now() const { double sum = 0; for (int i = 0; i < many; i++) sum += at[i].share**at[i].go; return sum; }
};

// Go over every row until each has what it wants: shared by all that can give there, the lightest most, and what one has given the next takes
// into account (projected Gauss-Seidel). None ever pulls.
void relax(std::vector<Row> &rows)
{
    for (int round = 0; round < ROUNDS; round++) {
        double worst = 0;
        for (Row &row : rows) {
            double gives = 0;
            for (int i = 0; i < row.many; i++) gives += square(row.at[i].share)**row.at[i].by;
            if (gives < 1e-9) continue;
            const double more = std::clamp(row.given+(row.want-row.now())/gives, 0., row.most)-row.given;
            if (!more) continue;
            row.given += more; worst = std::max(worst, std::abs(more)*gives);
            for (int i = 0; i < row.many; i++) *row.at[i].go += more*row.at[i].share**row.at[i].by;
            for (Moves *moves : row.after) if (moves) moves->limit();
        }
        if (worst < NEAR) break;
    }
}

struct Solver {
    std::vector<Row> brakes, rows; std::vector<Given> braked; std::vector<int> limbs;       // limbs: of which contact each row is, or -1
    std::vector<Contact> contacts;
    void resolve(std::vector<Moves *> &bodies, std::vector<Speeds> &speeds, double dt, std::vector<unsigned> &stuck, std::vector<Given> &given);
};

// Settle every contact of the tick together; ``given``: what reached the hips.
void Solver::resolve(std::vector<Moves *> &bodies, std::vector<Speeds> &speeds, double dt, std::vector<unsigned> &stuck, std::vector<Given> &given)
{
    brakes.clear(); rows.clear(); braked.clear(); limbs.clear();
    for (int c = 0; c < int(contacts.size()); c++) {
        const Contact &k = contacts[c]; const V3 at = k.at->at(k.s); const double gives = FLESH[zone_of(k.x)]+FLESH[zone_of(k.y)];
        double room = gives-k.depth, light = 0, most = FAR, closing = 0; const int keys[] = {k.one, k.other}, bones[] = {k.x, k.y}; const double at_s[] = {k.s, k.t};
        Row row; bool limb = false, all_flat = true, across[2] = {false, false}; row.want = k.depth-k.firm; row.most = FAR;
        for (int n : {0, 1}) if (keys[n] >= 0) {
            Moves &body = *bodies[keys[n]]; const Terms terms = body.terms(bones[n], at_s[n], at, n ? -k.normal : k.normal);
            for (int i = 0; i < terms.many; i++) {
                const int move = terms.at[i].move;
                if (k.one == k.other && move <= 5) continue;
                row.add(body.go+move, body.by+move, terms.at[i].share); limb |= move > 5; across[n] |= move < 2; all_flat &= move < 2 || move == 3;
            }
            if (!n || k.one != k.other) row.after[n] = &body;
            room += body.bends_left*bending(bones[n])*!body.fallen; light += 1/body.p.mass;
        }
        Row hips; Given what = {k.one, k.other, k.normal, at, {k.x, k.y}, {0, 0}};
        if (k.one == k.other) across[0] = across[1] = false;
        for (int n : {0, 1}) if (keys[n] >= 0 && !limb && (across[0] || across[1])) {
            // (A limb with room to give is shoved aside, and what that takes is no push on the bodies: theirs is the spring's, push_apart.)
            // What presses up lifts, however little of it goes along the turf.
            const Moves &body = *bodies[keys[n]]; const double sign = n ? -1 : 1; V3 from = at;
            if (of_leg(bones[n])) {
                // Through a leg it comes at the hip, which swivels, and is no more than the hip's muscles hold.
                from = body.body.solid.side[side_of(bones[n])].thigh.one; most = std::min(most, HIP_HOLDS*body.p.mass*dt/std::max(apart(from, at), 1e-6));
            }
            what.turns[n] = sign*cross(flat(from)-body.middle, flat(k.normal));
            const double way[] = {sign*k.normal.x, sign*k.normal.y, sign*k.normal.z, what.turns[n]};
            for (int i = 0; i < 4; i++) hips.add(speeds[keys[n]].v+i, body.by_hips+i, way[i]);
        }
        closing = -hips.now();
        if (k.depth > 0 && closing > 0) {
            // What the spring between them (push_apart) will not stop in the room left, flesh and backs do, at the least force that does.
            const auto firm = [](int bone) { const Zone z = zone_of(bone); return z == AT_TORSO || z == AT_CHEST || z == AT_THIGH; };
            const double stops = (firm(k.x) && firm(k.y) ? CONTACT_STIFFNESS : LIMB_STIFFNESS)*std::max(0., gives*gives-k.depth*k.depth)*light;
            const double more = (closing*closing-stops)*dt/(2*std::max(room, 1e-4));
            if (more > 0) { hips.want = -std::max(0., closing-more/(1+more/closing)); hips.most = most; brakes.push_back(hips); braked.push_back(what); }
        }
        // (One on top of another's boot, neither of which can rise, stays on it.)
        if (hips.many && all_flat && size(flat(k.normal)) < .3) continue;
        rows.push_back(row); limbs.push_back(limb ? c : -1);
        if (k.loose < k.firm) { row.want = std::min(k.depth-k.loose, GIVE_SPEED*dt); rows.push_back(row); limbs.push_back(-1); }
    }
    const std::vector<Speeds> before = speeds;
    relax(brakes);
    for (size_t i = 0; i < bodies.size(); i++) if (bodies[i]) for (int k = 0; k < 4; k++) if (bodies[i]->by[k]) bodies[i]->go[k] += (speeds[i].v[k]-before[i].v[k])*dt;
    relax(rows);
    // A limb that is still pressed too deep has nowhere to go.
    for (size_t i = 0; i < rows.size(); i++) if (limbs[i] >= 0 && rows[i].want-rows[i].now() > 2*NEAR)
        for (int n = 0; n < rows[i].many; n++) for (int key : {contacts[limbs[i]].one, contacts[limbs[i]].other}) if (key >= 0)
            if (const auto move = rows[i].at[n].go-bodies[key]->go; move > 5 && move < MOVES) stuck[key] |= 1u<<(move-6)/3;
    for (size_t i = 0; i < brakes.size(); i++) if (const double much = brakes[i].given; much > 0) {
        Given what = braked[i]; what.impulse = much*what.impulse; what.turns[0] *= much; what.turns[1] *= much; given.push_back(what);
    }
}

}

// The two posts and the bar of the goal nearer to there.
const Post &goal(double x)
{
    const auto frame = [](double x) { const double r = POST_RADIUS; return Post{{rod({x, 34-3.66-r, 1.25}, {0, 0, 1.25}, r, 0), rod({x, 34+3.66+r, 1.25}, {0, 0, 1.25}, r, 0), rod({x, 34, 2.44+r}, {0, 3.66+2*r, 0}, r, 0)}}; };
    static const Post posts[] = {frame(-POST_RADIUS), frame(105+POST_RADIUS)};
    return posts[std::abs(x-posts[1].part[0].centre.x) < std::abs(x-posts[0].part[0].centre.x)];
}

// Flesh lets an arm in only as far as its shoulder presses it there (Hooke, two springs in a row): the shoulder, much the softer, gives the rest.
void let_in(const Press &press, const std::vector<Body> &posed, const std::vector<unsigned> &held, std::vector<Contact> &contacts)
{
    for (Contact &c : contacts) if (c.depth > 0) {
        const int keys[] = {c.one, c.other}, bones[] = {c.x, c.y}; const double at[] = {c.s, c.t}; double aside = 0, joint = FAR; bool gives = false;
        if (!on_feet(press.players[c.one]) || !on_feet(press.players[c.other])) continue;
        for (int n : {0, 1}) if (of_arm(bones[n])) {
            const Player &p = press.players[keys[n]]; const Side side = side_of(bones[n]); const V3 &gone = posed[keys[n]].aside[side]; const V2 forward = heading(p.at.facing);
            const double along = swings(bones[n], at[n]);
            if (along < GOES_ROUND) continue;
            // Nearer the shoulder it gives less, as the square of the lever.
            joint = std::min(joint, ARM_JOINT/square(along));
            gives |= !(held[keys[n]]>>side&1);
            if (given(gone.x)) aside += (n ? -along : along)*dot(raised(gone.x*forward+gone.y*leftwards(forward), gone.z), c.normal);
        }
        if (gives) c.loose = std::min(c.loose, joint/(joint+ARM_FLESH)*(c.depth+std::max(0., aside)));
    }
}

// Moves the players so that none is deeper in another, in a goalpost, or in itself than flesh gives. ``speeds`` are changed; ``pushes``: what did it.
// Their poses are where they mean to be; this is as far as the others let them. Limbs are moved first, then backs bend, then hips are held back:
// a limb at the end of its joints passes the push on.
void keep_apart(Press &press, std::vector<Speeds> &speeds, std::vector<Given> &pushes)
{
    const int many = press.many; const double dt = press.dt, time = press.time, ease = std::exp(-dt/GIVE_BACK);
    std::vector<std::array<int, 2>> pairs; std::vector<const Post *> goals(many, nullptr); std::vector<bool> takes(many, false); std::vector<double> most(many, 0.);
    for (int a : press.met) for (int b : press.near[a]) if (press.rank[a] < press.rank[b]) { pairs.push_back({a, b}); takes[a] = takes[b] = true; }
    bool some = false;
    for (int i = 0; i < many; i++) {
        const Player &p = press.players[i]; const Post &nearer = goal(p.at.x);
        if (std::abs(p.at.x-nearer.part[0].centre.x) < 1.5 && std::abs(p.at.y-34) < 5.5) goals[i] = &nearer;
        if (goals[i] || (p.dive.given() && p.dive.falls)) takes[i] = true;
        some |= takes[i];
    }
    if (!some) return;
    std::vector<Body> &posed = press.posed; std::vector<Body> was(many);
    const auto speed = [&](int i) { return V2{speeds[i].v[0], speeds[i].v[1]}; };
    for (int i = 0; i < many; i++) if (takes[i]) {
        if (any(press.before[i].bent)) pose(was[i], press.before[i], time-dt); else was[i] = press.earlier(i);
        most[i] = size(speed(i));
    }
    // What meets in a tick has come no further into each other than it closed.
    for (const auto &[a, b] : pairs) { const double closes = size(speed(a)-speed(b)); most[a] = std::max(most[a], closes); most[b] = std::max(most[b], closes); }
    for (double &far : most) far = (GIVE_SPEED+far)*dt;
    std::vector<unsigned> held(many, 0u); std::vector<std::array<double, 4>> gone(many, {0, 0, 0, 0}); std::vector<bool> flew(many, false); std::vector<Moves *> bodies(many, nullptr);
    std::vector<Moves> moves; Solver solver; std::vector<Contact> &contacts = solver.contacts;
    for (int i = 0; i < many; i++) if (takes[i]) { posed[i] = press.now[i]; pose(posed[i], press.players[i], time); }
    for (int tries = 0; tries < 8; tries++) {
        contacts.clear();
        for (const auto &[a, b] : pairs) {
            const int one = a, other = b;
            touches(a, posed[a].rod, was[a].rod, b, posed[b].rod, was[b].rod, BONES, ease, [&](int i, int j) { return press.sweeps(one, i, other) || press.sweeps(other, j, one); }, contacts);
        }
        let_in(press, posed, held, contacts);
        for (int i = 0; i < many; i++) if (goals[i]) touches(i, posed[i].rod, was[i].rod, -1, goals[i]->part, goals[i]->part, 3, ease, [](int, int) { return false; }, contacts);
        for (int i = 0; i < many; i++) if (takes[i]) for (const auto &[m, n] : own_pairs()) {
            const Rod &x = posed[i].rod[m], &y = posed[i].rod[n]; Spot spots[5];
            if (x.radius == STUD_TIP || y.radius == STUD_TIP) continue;
            const double gives = FLESH[zone_of(m)]+FLESH[zone_of(n)];
            for (int k = 0, found = nearest(x, y, 0, spots); k < found; k++)
                contacts.push_back({i, i, x.thick(spots[k].s)+y.thick(spots[k].t)-spots[k].apart, unit(spots[k].line), m, spots[k].s, n, spots[k].t, gives, gives, 0, &x});
        }
        if (!tries) for (const Contact &c : contacts) if (c.other >= 0 && c.one != c.other && c.depth > 0 && std::abs(c.normal.z) > .5) {
            // Whoever is held up by another weighs on it.
            const int up = c.normal.z > 0 ? c.one : c.other; const Dive &over = press.players[up].dive;
            if (over.given() && over.falls && over.over > std::max(CAUGHT, press.players[c.one+c.other-up].dive.over)) press.bears[c.one+c.other-up] = true;
        }
        if (std::none_of(contacts.begin(), contacts.end(), [](const Contact &c) { return c.depth > c.loose+NEAR; })) break;
        for (const Contact &c : contacts) if (c.one != c.other) for (int key : {c.one, c.other}) if (key >= 0) most[key] = std::max(most[key], GIVE_SPEED*dt+c.deeper);
        moves.clear(); moves.reserve(many);
        for (int i = 0; i < many; i++) if (takes[i]) { moves.emplace_back(press.players[i], posed[i], time, held[i], gone[i].data(), most[i]); bodies[i] = &moves.back(); if (bodies[i]->flies) flew[i] = true; }
        std::vector<unsigned> stuck(many, 0u);
        solver.resolve(bodies, speeds, dt, stuck, pushes);
        for (int i = 0; i < many; i++) held[i] |= stuck[i];
        for (int i = 0; i < many; i++) if (takes[i] && bodies[i]->any()) {
            const Moves &body = *bodies[i]; V3 ends[LIMBS_]; const auto end = [&](int limb) { return posed[i].rod[limb < LEFT_LEG ? bone_of(Side(limb), 4) : bone_of(Side(limb-LEFT_LEG), -BOOT_PARTS)].centre; };
            for (int n = 0; n < LIMBS_; n++) ends[n] = end(n);
            body.move(press.players[i], time); pose(posed[i], press.players[i], time);
            for (int k = 0; k < 4; k++) gone[i][k] += body.go[k];
            for (int n = 0; n < LIMBS_; n++) if (body.free[n]) {
                // One its joints did not let go where it was pushed is as good as fixed.
                const V3 way = body.limb(n); const double wanted = size(way);
                if (wanted < NEAR) continue;
                const V2 off = flat(ends[n])-body.middle; const V3 carried = {body.go[0]-body.go[3]*off.y, body.go[1]+body.go[3]*off.x, body.go[2]};
                if (dot(end(n)-ends[n]-carried, way)/wanted < wanted/2) held[i] |= 1u<<n;
            }
        }
    }
    for (int i = 0; i < many; i++) if (flew[i]) press.players[i].gait.rise.v = speeds[i].v[2];
}

// A player whose ``bone`` was pressed at ``s`` along it, ``by`` that way (m), and whether that moved the limb alone.
extern "C" bool physics_presses(const Player &p, double time, int bone, double s, const double *way, double by, Player *out)
{
    Body body; pose(body, p, time); const double gone[4] = {}; Moves moves(p, body, time, 0u, gone, 1); bool alone = true;
    const Terms terms = moves.terms(bone, s, body.rod[bone].at(s), {way[0], way[1], way[2]});
    for (int i = 0; i < terms.many; i++) { alone &= terms.at[i].move > 5; moves.go[terms.at[i].move] = by*terms.at[i].share; }
    *out = p; moves.move(*out, time);
    return alone;
}
