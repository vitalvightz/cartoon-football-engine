// Player against player: pushes, trips and knocks.
#include "physics/press.hpp"

// Where two parts are within ``margin`` of touching: at the ends of bones, so that two lying along each other press all along, and where they
// cross, which counts for less the nearer that is to an end.
int meeting(const Rod &a, const Rod &b, double margin, Meets out[5])
{
    const V3 d = a.centre-b.centre; double where[5][3]; int many = 0, n = 0;
    if (dot(d, d) >= square(a.span+b.span+margin)) return 0;
    const auto add = [&](double s, double t, double counts) { where[many][0] = s; where[many][1] = t; where[many++][2] = counts; };
    if (!a.square || !b.square) add(a.along(b.centre), b.along(a.centre), 1);      // a ball
    else {
        for (double s : {1., -1.}) add(s, b.along(a.at(s)), 1);
        for (double t : {1., -1.}) add(a.along(b.at(t)), t, 1);
        const double aa = a.square, bb = b.square, ab = dot(a.axis, b.axis), sq = aa*bb-ab*ab;
        if (sq > 1e-9*aa*bb) {
            const double da = dot(d, a.axis), db = dot(d, b.axis), s = (ab*db-bb*da)/sq, t = (aa*db-ab*da)/sq;
            if (-1 < s && s < 1 && -1 < t && t < 1) add(s, t, (1-std::abs(s))*(1-std::abs(t)));
        }
    }
    for (int i = 0; i < many; i++) {
        const double s = where[i][0], t = where[i][1]; const V3 line = a.at(s)-b.at(t); const double far = size(line);
        if (0 < far && far < a.thick(s)+b.thick(t)+margin) out[n++] = {s, t, line, far, where[i][2]};
    }
    return n;
}

Press::Press(int many, Player *players, const Player *before, const Limits *limits, const double *who, const double *rank, const double *heedless, double time, double dt, V3 ball, V3 flies, const double *grips)
    : many(many), players(players), before(before), limits(limits), who(who), rank(rank), heedless(heedless), time(time), dt(dt), ball(ball), flies(flies), grips(grips),
      now(many), was(many), posed(many), parts(many), pushes(many), caught(many), near(many), swung(many, Danger{NONE, {}, {}}), awaited(many), ready(many), bent(many), turned(many),
      awaits(many), sets(many), turns(many), bears(many), known(many*many) {}

int Press::find(double number) const { for (int i = 0; i < many; i++) if (who[i] == number) return i; return -1; }
void Press::notice(int one, int other) { if (!known[one*many+other]) { known[one*many+other] = true; noticed.push_back({one, other}); } }
std::vector<Held> &Press::holds(int a, int b)
{
    for (Pair &pair : held) if (pair.a == a && pair.b == b) return pair.held;
    held.push_back({a, b, {}}); return held.back().held;
}
const Body &Press::earlier(int i) { if (!was[i].made) { Player p = before[i]; p.bent = {0, 0}; pose(was[i], p, time-dt); } return was[i]; }
V3 Press::motion(int i, int bone, double s) { const Rod &one = earlier(i).rod[bone], &two = now[i].rod[bone]; return (1/dt)*(two.at(s)-one.at(s)); }
bool Press::sweeps(int one, int bone, int rival) const
{
    if (!of_half(bone) || within(bone) > 0 || !players[rival].dive.given() || !players[rival].dive.slide()) return false;
    for (const Caught &leg : caught[one]) if (leg.right == side_of(bone)) return true;
    return false;
}

namespace {

// How deep two groups of parts overlap at most, along which horizontal direction (from second to first), about which point, how fast they close
// there, how much of it is skin on cloth, and which two parts meet deepest, where along each.
struct Pressed { double depth = 0; V2 normal = {}; V3 point = {}; double closing = 0, skin = 0; int one = 0; double s = 0; int other = 0; double t = 0; };
bool bare(int bone) { return !of_leg(bone) && bone < TRUNK_FROM; }     // heads, arms and hands

struct Ball { V3 at; double span; };                    // round all of some parts
Ball round_all(const Body &a, const Group &parts)
{
    V3 at = {0, 0, 0}; double far = 0;
    for (int i = 0; i < parts.many; i++) at = at+a.rod[parts.at[i]].centre;
    at = (1./parts.many)*at;
    for (int i = 0; i < parts.many; i++) far = std::max(far, apart(at, a.rod[parts.at[i]].centre)+a.rod[parts.at[i]].span);
    return {at, far};
}
// Those near enough to touch any of the others.
Group in_reach(const Body &a, const Group &parts, const Body &b, const Group &others)
{
    Group out;
    if (!parts.many) return out;
    const Ball ball = round_all(a, parts);
    for (int i = 0; i < others.many; i++) { const Rod &r = b.rod[others.at[i]]; const V3 d = r.centre-ball.at; if (dot(d, d) < square(ball.span+r.span)) out.add(others.at[i]); }
    return out;
}

bool pressing(Press &press, int i, const Group &firsts, int j, const Group &seconds, bool moves, Pressed &out)
{
    const Body &a = press.body(i), &b = press.body(j); const Group two = in_reach(a, firsts, b, seconds), one = in_reach(b, two, a, firsts);
    V2 way = {0, 0}, closing = {0, 0}; V3 point = {0, 0, 0}; double total = 0, skin = 0; out.depth = 0;
    for (int m = 0; m < one.many; m++) for (int n = 0; n < two.many; n++) {
        const int x = one.at[m], y = two.at[n]; const Rod &r = a.rod[x], &q = b.rod[y]; Meets meets[5];
        for (int k = 0, found = meeting(r, q, 0, meets); k < found; k++) {
            const Meets &at = meets[k]; double depth = r.thick(at.s)+q.thick(at.t)-at.apart;
            if (depth > out.depth) { out.depth = depth; out.one = x; out.s = at.s; out.other = y; out.t = at.t; }
            depth *= at.counts; total += depth; way = way+(depth/at.apart)*flat(at.line); point = point+(depth/2)*(r.at(at.s)+q.at(at.t));
            if (bare(x) != bare(y)) skin += depth;
            if (moves) closing = closing+depth*flat(press.motion(j, y, at.t)-press.motion(i, x, at.s));
        }
    }
    if (!total) return false;
    out.normal = (1/total)*way; out.point = (1/total)*point; out.closing = dot(closing, way)/square(total); out.skin = skin/total;
    return true;
}

// What stands firm, and limbs that give way: trunk, shoulders and the thighs it stands on; head, arms and other legs.
const Parts &parts_of(Press &press, int i)
{
    Parts &parts = press.parts[i];
    if (parts.made) return parts;
    parts.made = true; const Player &p = press.players[i]; const bool down = p.dive.given();
    for (int bone = 0; bone < BONES; bone++) {
        const bool leg = of_leg(bone);
        if (bone >= TRUNK_FROM || (leg && (down || (zone_of(bone) == AT_THIGH && p.gait.feet[side_of(bone)].planted())))) { parts.firm.add(bone); continue; }
        parts.limbs.add(bone); (leg ? parts.legs : parts.upper).add(bone);
    }
    return parts;
}
Group both(const Group &a, const Group &b) { Group out = a; for (int i = 0; i < b.many; i++) out.add(b.at[i]); return out; }

// Whether a leg is in the air: in its stride, or by a foot action.
bool acting(const Player &p, Side side, double time) { return p.command.kind != LEAN && p.command.at(time) && p.command.sweeps[0].limb == side; }
bool leg_swings(const Player &p, Side side, double time) { return acting(p, side, time) || !p.gait.feet[side].planted(); }

// Whether a planted foot hit by another's swinging leg at ``speed`` slides more than half its boot before the turf stops it: the two legs share the
// speed, and only the weight on the foot holds it.
bool swept_away(const Player &p, double speed) { return square(speed/2) > p.grip*GRAVITY*p.gait.rise.force/std::max(1, planted(p.gait))/SWEPT_MASS*FOOT*p.height; }

// An upright player's lower leg that swings into another's planted leg, is kicked from under it by the other's swinging one, or that the other's
// fallen body runs into and, for as long as it is in the way, takes along by ``swept``.
struct Leg_ { Side side; V2 normal; double height, speed, swept; };
bool caught_leg(Press &press, int i, const Group &limbs, int j, const Group &others, Leg_ &out)
{
    const Player &p = press.players[i], &other = press.players[j]; const bool down = other.dive.given();
    if (p.jump.given() || p.dive.given()) return false;
    Group lower; for (int n = 0; n < limbs.many; n++) if (zone_of(limbs.at[n]) == AT_FOOT || zone_of(limbs.at[n]) == AT_SHIN) lower.add(limbs.at[n]);
    const Body &a = press.body(i), &b = press.body(j); const Group blocks = in_reach(a, lower, b, others), own = in_reach(b, blocks, a, lower);
    for (int m = 0; m < own.many; m++) for (int n = 0; n < blocks.many; n++) {
        const int zone = own.at[m], block = blocks.at[n]; const Rod &x = a.rod[zone], &y = b.rod[block]; Meets meets[5]; const Side side = side_of(zone);
        const int found = meeting(x, y, -CAUGHT, meets);
        if (!found) continue;
        const auto gap = [&](const Meets &at) { return at.apart-x.thick(at.s)-y.thick(at.t); };
        const Meets &at = *std::min_element(meets, meets+found, [&](const Meets &u, const Meets &v) { return gap(u) < gap(v); });
        const double far = size(flat(at.line));
        if (!far) continue;
        const V2 normal = (1/far)*flat(at.line); const double closing = dot(flat(press.motion(j, block, at.t)-press.motion(i, zone, at.s)), normal);
        if (closing <= 0) continue;
        if (!down) {
            if ((zone_of(block) != AT_FOOT && zone_of(block) != AT_SHIN) || other.jump.given()) continue;
            const bool swinging = leg_swings(p, side, press.time), struck = leg_swings(other, side_of(block), press.time);
            // Of two swinging legs neither is stopped, of two planted neither moved.
            if (swinging == struck || (struck && !swept_away(p, closing))) continue;
            // Kicking the other away, a leg keeps half its speed: enough to go on if that still carries it ahead of its own body.
            if (swinging && closing/2 > -dot(p.velocity()-other.velocity(), normal) && swept_away(other, closing)) continue;
        }
        out = {side, normal, x.at(at.s).z, closing, down ? std::min(-CAUGHT-gap(at), 2*closing/240) : NONE};
        return true;
    }
    return false;
}

// Of two knocks the harder is the one it holds. Holding one hurt already, it does not let go for the next.
void feel(Player &p, double time, int bone, double speed)
{
    const double hard = share((speed-HURTFUL[0])/(HURTFUL[1]-HURTFUL[0]));
    if (!hard || (given(p.hurt.part) && time-p.hurt.at <= HURTS && hard <= p.hurt.hard) || nursing(Person(p, time, true))) return;
    p.hurt = {double(zone_of(bone)), of_half(bone) ? double(side_of(bone)) : NONE, hard, time};
}
// The speed (m/s) at which two bodies as firm as most would press as hard as two spots (N/m) do at ``speed``: the push grows with the speed and the
// root of how hard both are.
double hurts_like(double speed, double one, double other) { return speed*std::sqrt(one*other/(one+other)/CONTACT_STIFFNESS); }

double firm_at(const Press &press, int i, int bone, V3 point)
{
    const Player &p = press.players[i];
    return firmness(press.body(i).solid, p.height, heading(p.at.facing), heading(p.at.facing+look_round(p)), bone, point);
}

double level(const Player &p) { return p.height*(p.dive.given() ? 1.1 : .5); }      // how far from its middle its body goes

// Falling with no foot down, it has nothing to swing its limbs against but itself.
void turn_in_the_air(Press &press)
{
    for (int i = 0; i < press.many; i++) {
        Player &p = press.players[i]; const Player &was = press.before[i]; const Dive &d = p.dive;
        if (!d.given() || !given(d.feet[0].x) || !was.dive.given() || press.time >= d.landing_at || !given(d.feet[1].x) || !given(d.feet[3].x)) continue;
        Body from, to; double turn = 0; const double facing = p.at.facing; Player turned = p;
        pose(from, was, press.time-press.dt, false);
        for (int n = 0; n < 3; n++) {       // hands and feet on their way somewhere move on it again as it turns
            turned.at.facing = facing+turn; pose(to, turned, press.time, false);
            turn = swung(from.solid, to.solid, p.height, facing+turn-was.at.facing);
        }
        p.at.facing = wrapped(facing+turn);
    }
}

// What two players see coming of each other: a push to get ready for, a body to go round or over.
void watch_out(Press &press, int i, int j)
{
    Player &one = press.players[i]; const Player &other = press.players[j]; const double rival = press.who[j]; V2 push;
    if (sees(one, other.place())) press.notice(i, j);
    const int heedless = int(press.heedless[i]);
    if (!(heedless&1) && foresees(one, other, sure_of(one, rival, press.time), push) && size(push) > size(press.awaited[i])) { press.awaited[i] = push; press.awaits[i] = true; }
    if (heedless&2 || !other.dive.given() || other.dive.launched_at > press.time || one.dive.given() || size(other.place()-one.place()) >= HOP_SIGHT) return;
    // One on the ground in its way it goes round or over, if it saw them in time.
    for (const Known &known : one.aware) if (known.who == rival && press.time-known.last < .1) {
        if (!may_avoid(one, std::max(known.since, other.dive.launched_at), press.time)) return;
        Shape shapes[3]; const double ahead[] = {.1, .3, .6};
        for (int n = 0; n < 3; n++) {
            Body laid; pose(laid, other, press.time+one.reading*ahead[n]); shapes[n].many = 0;
            for (const Rod &bone : laid.rod) for (double s : {-1., -.5, 0., .5, 1.}) shapes[n].part[shapes[n].many++] = {bone.at(s), bone.thick(s)};
        }
        avoids(one, other, shapes, press.time, press.limits[i]);
        return;
    }
}

// Legs caught on the other body.
void catch_legs(Press &press, int i, int j)
{
    const Parts &mine = parts_of(press, i), &theirs = parts_of(press, j); Player &p = press.players[i]; const Player &other = press.players[j]; const bool down = other.dive.given();
    const Group blocks = both(theirs.firm, theirs.limbs);
    // A body on the ground can take both legs at once, a leg only one.
    for (Side only : {LEFT, RIGHT}) {
        if (!down && only == RIGHT) break;
        Group own = mine.legs; Leg_ leg;
        if (down) { own.many = 0; for (int n = 0; n < mine.legs.many; n++) if (side_of(mine.legs.at[n]) == only) own.add(mine.legs.at[n]); }
        if ((!down && !press.caught[i].empty()) || !caught_leg(press, i, own, j, blocks, leg)) continue;
        if (acting(p, leg.side, press.time)) {
            // The action goes no further: the foot is drawn back the way it came.
            const double gone = press.time-p.command.ready_at, back = p.command.sweeps[0].lasts-2*gone;
            if (back > 0) { p.command.ready_at -= back; p.command.end_at -= back; }
            continue;
        }
        press.caught[i].push_back({double(leg.side), leg.normal, leg.swept});
        if (!down) continue;
        feel(p, press.time, bone_of(leg.side, 0), leg.speed);
        const Foot &foot = p.gait.feet[leg.side];
        if (given(foot.caught)) continue;
        // A planted leg is swept along by the body that hits it; a swinging one stops, and its hip takes the jolt.
        const double speed = foot.planted() ? dot(other.velocity()-p.velocity(), leg.normal) : leg.speed; const V2 impulse = (SWEPT_MASS*p.mass*speed)*leg.normal;
        const double out = foot.planted() ? 0 : -sign(leg.side)*HIP_JOINT*p.height;
        press.pushes[i].push_back({impulse, leg.height, out*cross(rightwards(heading(p.at.facing)), impulse)});
        press.pushes[j].push_back({-1*impulse, leg.height, 0});
    }
}

// Bodies pressed into each other push back.
void push_apart(Press &press, int a, int b)
{
    const Parts &mine = parts_of(press, a), &theirs = parts_of(press, b); const Player &first = press.players[a], &second = press.players[b]; const V2 closes = second.velocity()-first.velocity();
    const Group others = both(theirs.firm, theirs.upper);
    const struct { const Group *one, *other; } groups[] = {{&mine.firm, &theirs.firm}, {&mine.limbs, &others}, {&mine.firm, &theirs.limbs}, {&mine.upper, &theirs.legs}, {&mine.legs, &theirs.legs}};
    for (int g = 0; g < 5; g++) {
        const bool trunks = g == 0, legs = g == 4; Pressed touch; double stiffness = trunks ? CONTACT_STIFFNESS : LIMB_STIFFNESS;
        if (!pressing(press, a, *groups[g].one, b, *groups[g].other, legs, touch)) continue;
        // Straight locked legs do not give: the whole body is behind them.
        const auto locked = [](const Player &p) { return p.dive.given() && p.dive.slide() && !p.dive.folds(); };
        if (legs && (locked(first) || locked(second))) stiffness = CONTACT_STIFFNESS;
        if (stiffness == LIMB_STIFFNESS && !first.dive.given() && !second.dive.given()) {
            // A swinging thigh gives at the hip, and next to that it cannot (nor can it go round): met there it holds as firm as the trunk, further
            // out as the square of the lever.
            const auto lever = [](const Player &p, int bone, double s) { return zone_of(bone) == AT_THIGH && !p.gait.feet[side_of(bone)].planted() ? (1-s)/2 : FAR; };
            if (const double far = std::min(lever(first, touch.one, touch.s), lever(second, touch.other, touch.t)); far < FAR) stiffness = std::min(CONTACT_STIFFNESS, LIMB_STIFFNESS/square(std::max(far, .1)));
        }
        // An arm is let in by its flesh alone, its joint moving it aside (solid.cpp), so flesh is what pushes.
        const auto of_arm = [](int bone) { return zone_of(bone) == AT_ARM || zone_of(bone) == AT_HAND; };
        if (stiffness == LIMB_STIFFNESS && !legs && (of_arm(touch.one) || of_arm(touch.other)) && on_feet(first) && on_feet(second)) stiffness = ARM_FLESH;
        press.notice(a, b); press.notice(b, a);
        // How far the push passes to the left of each body's long axis.
        const double arm = cross(flat(touch.point)-first.middle(), touch.normal), other = cross(flat(touch.point)-second.middle(), touch.normal);
        // Legs swing far faster than the bodies they belong to.
        const double speed = legs ? touch.closing : dot(closes, touch.normal)+second.spin*other-first.spin*arm;
        // An arm, head or leg strikes as fast as it is itself swung.
        const double strikes = trunks ? speed : std::max(speed, dot(flat(press.motion(b, touch.other, touch.t)-press.motion(a, touch.one, touch.s)), touch.normal));
        // Below this no two spots hurt: the hardest two press as HURTFUL's slowest at it.
        static const double least = HURTFUL[0]/hurts_like(1, BONE, BONE);
        if (strikes > least) {
            // A sharp elbow or a head hurts where a shoulder would not.
            const V3 one = press.body(a).rod[touch.one].at(touch.s), two = press.body(b).rod[touch.other].at(touch.t);
            const double hurts = hurts_like(strikes, firm_at(press, a, touch.one, two), firm_at(press, b, touch.other, one));
            feel(press.players[a], press.time, touch.one, hurts); feel(press.players[b], press.time, touch.other, hurts);
        }
        const double force = stiffness*std::max(0., touch.depth+CONTACT_DAMPING/CONTACT_STIFFNESS*speed*std::min(1., touch.depth/SETTLED_DEPTH)); const V2 impulse = (force*press.dt)*touch.normal;
        if (trunks) { press.turned[a] = force*arm; press.turned[b] = -force*other; press.turns[a] = press.turns[b] = true; }
        press.pushes[a].push_back({impulse, touch.point.z, force*press.dt*arm}); press.pushes[b].push_back({-1*impulse, touch.point.z, -force*press.dt*other});
        if (!legs) press.holds(a, b).push_back({force*press.dt, touch.normal, flat(touch.point), touch.point.z, touch.skin});
    }
}

// Every two bodies: what they see coming, legs caught, and pushes and friction between them.
void press_pairs(Press &press)
{
    Group trunk; trunk.add(0); for (int bone = TRUNK_FROM; bone < BONES; bone++) trunk.add(bone);
    for (int a = 0; a < press.many; a++) for (int b = a+1; b < press.many; b++) {
        watch_out(press, a, b); watch_out(press, b, a);
        const Player &first = press.players[a], &second = press.players[b];
        if (size(second.place()-first.place()) > level(first)+level(second)) continue;
        for (const auto &[one, other] : {std::array<int, 2>{a, b}, std::array<int, 2>{b, a}}) { if (press.near[one].empty()) press.met.push_back(one); press.near[one].push_back(other); }
        // How far their chests are driven back where the two trunks are deeper in each other than flesh gives.
        if (Pressed touch; pressing(press, a, trunk, b, trunk, false, touch) && touch.depth > 2*FLESH[AT_CHEST]) {
            const V2 driven = std::min(BENDS[0], touch.depth/2-FLESH[AT_CHEST])*touch.normal;
            press.bent[a] = press.bent[a]+driven; press.bent[b] = press.bent[b]-driven;
        }
        catch_legs(press, a, b); catch_legs(press, b, a);
        push_apart(press, a, b);
    }
}

// Those not out to challenge anyone keep clear of all they have seen on their feet.
void go_round(Press &press)
{
    std::vector<Other> others;
    for (int i = 0; i < press.many; i++) {
        Player &p = press.players[i]; others.clear();
        if (!p.active.yields || p.dive.given()) continue;
        for (const Known &known : p.aware) if (given(known.who) && press.time-known.since >= p.reaction) if (const int k = press.find(known.who); k >= 0) {
            const Player &other = press.players[k];
            if (!other.dive.given() && size(other.place()-p.place()) < HOP_SIGHT) others.push_back({other.place(), other.velocity()});
        }
        if (!others.empty()) goes_round(p, others.data(), int(others.size()), press.time, press.limits[i]);
    }
}

// Nobody sets a foot down on a body, a boot or a post they see there, if they can help it.
void mind_feet(Press &press)
{
    std::vector<int> knows; std::vector<Body> laid;
    for (int i = 0; i < press.many; i++) {
        Player &one = press.players[i]; knows.clear();
        if (one.dive.given() || planted(one.gait) == 2) continue;
        for (const Known &known : one.aware) if (given(known.who)) if (const int k = press.find(known.who); k >= 0 && k != i && sure_of(one, known.who, press.time) > .5) knows.push_back(k);
        steps_clear(one, [&](double ahead, V2 at, Lies *things) {
            int many = 0; const auto add = [&](Lies thing) { if (many < UNDER) things[many++] = thing; };
            for (int k : knows) {
                const Player &other = press.players[k]; const V2 way = other.velocity();
                if (size(at-other.place()-ahead*way) > 2) continue;
                if (!other.dive.given()) {
                    const Moment m = here(other);
                    for (Side side : {LEFT, RIGHT}) {
                        const Foot &foot = other.gait.feet[side]; Gait gait;
                        add(boot(foot.planted() ? foot.anchor : steer(gait, m, side, foot.aside).to, given(foot.yaw) ? foot.yaw : other.at.facing, other.height));
                    }
                } else {
                    if (laid.empty()) laid.resize(press.many);
                    pose(laid[k], other, press.time); const V2 gone = (one.reading*ahead)*way;
                    for (const Rod &bone : laid[k].rod) { const V3 low = bone.at(-1), high = bone.at(1); if (std::min(low.z, high.z)-bone.radius < UNDERFOOT) add({flat(low)+gone, flat(high)+gone, bone.radius}); }
                }
            }
            for (double x : {0., 105.}) if (const Post &posts = goal(x); std::min(at.x, 105-at.x) < 2 && std::abs(at.x-posts.part[0].centre.x) < 2)
                for (int n : {0, 1}) add({flat(posts.part[n].centre), flat(posts.part[n].centre), posts.part[n].radius});
            return many;
        });
    }
}

// Turn waist and hips to bar a body behind.
void turn_side_on(Press &press)
{
    for (int i = 0; i < press.many; i++) {
        Player &p = press.players[i]; Gait &gait = p.gait; double waist, hips; turns_to_bar(press, p, waist, hips);
        if (!waist && !hips && !p.side_on && !gait.guard) continue;
        const Settling left = settle(gait.guard-waist, gait.guard_rate, press.dt, 3.89/SIDE_ON_TIME);
        p.side_on = hips; gait.guard = !waist && std::abs(left.offset) < 1e-4 ? 0 : waist+left.offset; gait.guard_rate = left.rate;
    }
}

// What others pushed aside, on its way back.
void swing_back(Player &p, double dt)
{
    const double left = std::exp(-dt/GIVE_BACK);
    for (int n = 0; n < 4; n++) if (V3 &v = p.aside[n]; given(v.x)) { v = left*v; if (!(size(v) > 1e-3)) v = n < 2 ? V3{NONE, NONE, NONE} : V3{0, 0, 0}; }
    p.bent = left*p.bent;
    if (!(size(p.bent) > 1e-3)) p.bent = {0, 0};
    if (Dive &d = p.dive; d.given() && d.over) {
        // Lying on another, it comes down as it is let.
        const double rate = d.over_rate-GRAVITY*dt, over = d.over+rate*dt;
        d.over = std::max(0., over); d.over_rate = over > 0 ? rate : 0;
    }
}

// Friction wherever bodies press, by all that presses them there, no more than would stop the two sliding past each other. ``speeds`` are as the
// presses leave them, ``middles`` as they were before.
void rub(Press &press, const std::vector<Speeds> &speeds, const std::vector<V2> &middles)
{
    for (const Pair &pair : press.held) {
        const Player &first = press.players[pair.a], &second = press.players[pair.b]; double total = 0;
        for (const Held &one : pair.held) total += one.pressed;
        if (total) for (const Held &one : pair.held) {
            const double level = size(one.normal);
            if (!level) continue;
            const V2 n = (1/level)*one.normal, left = leftwards(n); const double out = dot(one.point-middles[pair.a], n), across = dot(one.point-middles[pair.b], n);
            const double *a = speeds[pair.a].v, *b = speeds[pair.b].v, slip = dot(V2{b[0]-a[0], b[1]-a[1]}, left)+b[3]*across-a[3]*out;
            const double gives = (1+out*out/first.turn_inertia())/first.mass+(1+across*across/second.turn_inertia())/second.mass, wet = (first.wet+second.wet)/2;
            const double *g = press.grips, rough = one.skin*(g[0]+(g[1]-g[0])*wet)+(1-one.skin)*(g[2]+(g[3]-g[2])*wet);
            const double grip = std::copysign(std::min(rough*one.pressed, std::abs(slip)/gives*one.pressed/total), slip); const V2 impulse = grip*left;
            press.pushes[pair.a].push_back({impulse, one.height, grip*out}); press.pushes[pair.b].push_back({-1*impulse, one.height, -grip*across});
        }
    }
}

// Go no deeper into each other than flesh gives, and wait for one who lies on top.
void yield_ground(Press &press)
{
    const int many = press.many; std::vector<Speeds> speeds(many); std::vector<V2> middles(many); std::vector<bool> fallen(many); std::vector<Given> pressed;
    for (int i = 0; i < many; i++) {
        Player &p = press.players[i]; swing_back(p, press.dt);
        if (size(press.bent[i]) > size(p.bent)) p.bent = press.bent[i];
        V2 v = p.velocity(); double turn = 0;
        for (const Push &push : press.pushes[i]) { v = v+(1/p.mass)*push.impulse; turn += push.turn; }
        fallen[i] = p.dive.given() && p.dive.falls; middles[i] = p.middle();
        speeds[i] = {{v.x, v.y, off_feet(p, press.time) ? p.gait.rise.v : 0, (fallen[i] ? p.dive.turning : p.spin)+turn/(p.mass*p.turn_inertia())}};
    }
    keep_apart(press, speeds, pressed);
    for (const Given &push : pressed) {
        const double hard = size(push.impulse); const bool legs = of_leg(push.parts[0]) && of_leg(push.parts[1]);
        if (push.other >= 0 && hard && !legs) {
            const auto skin = [](int bone) { const Zone z = zone_of(bone); return z == AT_ARM || z == AT_HAND || z == AT_HEAD; };
            const auto has = [&](int a, int b) { for (const Pair &pair : press.held) if (pair.a == a && pair.b == b) return true; return false; };
            const bool turned = !has(push.one, push.other) && has(push.other, push.one);
            press.holds(turned ? push.other : push.one, turned ? push.one : push.other).push_back({hard, ((turned ? -1 : 1)/hard)*flat(push.impulse), flat(push.at), push.at.z, double(skin(push.parts[0]) != skin(push.parts[1]))});
        }
        for (int n : {0, 1}) {
            const int key = n ? push.other : push.one, rival = n ? push.one : push.other;
            if (key < 0) continue;
            const double sign = n ? -1 : 1; Player &p = press.players[key]; const Zone part = zone_of(push.parts[n]);
            press.pushes[key].push_back({sign*flat(push.impulse), push.at.z, push.turns[n]});
            if (!of_leg(push.parts[n])) { press.turned[key] += push.turns[n]/press.dt; press.turns[key] = true; }
            // A body that comes down with no foot under it over one on the ground goes over it.
            if (sign*push.impulse.z > 0 && (part == AT_TORSO || part == AT_CHEST) && rival >= 0 && fallen[rival] && !p.dive.given() && !p.jump.given() && p.gait.airborne()) fall(p, p.velocity(), press.time);
        }
    }
    rub(press, speeds, middles);
    for (int i = 0; i < many; i++) {
        // The one underneath, fallen or from a slide, gets up when the other is off. Caught half up it sinks back, as fast as it rose. Pinned, it
        // rolls on no further for show.
        if (Dive &d = press.players[i].dive; press.bears[i] && d.given() && (d.falls || d.slide())) {
            d.recovery += press.dt*(press.time < d.rising_at() ? 1 : 2);
            if (d.falls) d.acts = 0;
        }
    }
}

// Keep in mind who was seen or felt, and tense for a hit that is coming.
void take_notice(Press &press)
{
    for (const auto &[i, k] : press.noticed) {
        // Looked at again often enough to stay in mind.
        Player &p = press.players[i]; bool fresh = false;
        for (const Known &known : p.aware) fresh |= known.who == press.who[k] && press.time-known.last < .1;
        if (!fresh) notices(p, press.who[k], press.time);
    }
    // Touched lightly, it still tenses for the hit it knows is coming.
    for (int i = 0; i < press.many; i++) if (Sway &sway = press.players[i].sway; press.awaits[i] && sway.given() && !press.sets[i] && size(press.awaited[i]) > size(sway.push)) sway.push = press.awaited[i];
}

// Each body answers all its pushes at once.
void take_pushes(Press &press)
{
    const double dt = press.dt;
    for (int i = 0; i < press.many; i++) leans_in(press, i);
    for (int i = 0; i < press.many; i++) {
        Player &p = press.players[i]; const auto &pushes = press.pushes[i]; const auto &caught = press.caught[i];
        if (!pushes.empty() || !caught.empty() || p.sway.given()) { push(p, pushes.data(), int(pushes.size()), press.time, dt, caught.data(), int(caught.size())); p.awaited = press.ready[i]; }
        else p.awaited = press.awaited[i];
        if (press.turns[i] || p.squared) {
            // A twisted trunk is turned back by a push that meets one shoulder first.
            const double turned = press.turned[i], against = -std::copysign(turned, turned*shoulders_turn(p.gait, p.height, look_round(p)));
            p.squared += std::clamp(share(against/TWIST_HOLDS)-p.squared, -dt/LEAN_TIME, dt/TWIST_GIVES);
        }
        use_neck(press, i);
        use_wrists(p, press.body(i).solid, press.time, dt, given(press.ball.x) && size(flat(press.ball)-p.place()) < ON_BALL);
    }
}

}

void Press::run()
{
    // One whose eyes this tick opens (use_neck) has been watching whoever is before it: only someone who comes into view later is news to it.
    for (int i = 0; i < many; i++) if (Player &p = players[i]; !given(p.gaze.heading))
        for (int k = 0; k < many; k++) if (k != i && sees(p, players[k].place())) notices(p, who[k], time-2*p.reaction);
    for (int i = 0; i < many; i++) {
        // Each as its pose weighs up now: what the pushes on it turn and tip. What turns it is not lost as its limbs come in or go out: it turns
        // faster or slower.
        Player &p = players[i]; const V2 back = p.bent;
        p.bent = {0, 0}; pose(now[i], p, time); p.bent = back;
        if (p.dive.given() && !p.dive.falls) continue;
        const double was = p.turn_inertia(); p.weight = weigh(now[i].solid, p.height); p.weight.centre = p.weight.centre-raised(p.place(), 0);
        if (p.spin && !p.dive.given()) p.spin *= was/p.turn_inertia();
    }
    turn_in_the_air(*this);
    press_pairs(*this);
    go_round(*this);
    mind_feet(*this);
    use_arms(*this);
    turn_side_on(*this);
    yield_ground(*this);
    take_notice(*this);
    take_pushes(*this);
}

namespace {

struct Told { double who, x, y, height, turn; };
thread_local std::vector<Told> told;        // every push of the last press

}
void tell(const Press &press)
{
    told.clear();
    for (int i = 0; i < press.many; i++) for (const Push &push : press.pushes[i]) told.push_back({double(i), push.impulse.x, push.impulse.y, push.height, push.turn});
}

// ``heedless``: 1 for one that gets ready for no hit, 2 for one that gets out of nobody's way, 4 for one that flinches from nothing,
// 8 for one that keeps its hands down, 16 for one no rival's limbs scare, or their sum.
// ``ball``: where it is, and how fast it goes.
extern "C" int physics_press(int many, const Player *const *players, const Player *const *before, const double *who, Player *out, const Limits *const *limits, const double *rank,
                             const double *heedless, double time, double dt, const double *ball, const double *grips)
{
    std::vector<Player> was(many); std::vector<Limits> own(many);
    for (int i = 0; i < many; i++) { out[i] = *players[i]; was[i] = *before[i]; own[i] = *limits[i]; }
    Press press(many, out, was.data(), own.data(), who, rank, heedless, time, dt, {ball[0], ball[1], ball[2]}, {ball[3], ball[4], ball[5]}, grips);
    press.run(); tell(press);
    return 0;
}

// The pushes of the last press, as many as there is room for, and how many there were.
extern "C" int physics_pushes(int room, Told *out) { std::copy_n(told.begin(), std::min<size_t>(room, told.size()), out); return int(told.size()); }

extern "C" int physics_meeting(const double *a, const double *b, double margin, Meets *out)
{
    const auto part = [](const double *v) { return rod({v[0], v[1], v[2]}, {v[3], v[4], v[5]}, v[6], v[7]); };
    return meeting(part(a), part(b), margin, out);
}

extern "C" double physics_firmness(const Player &p, double time, int bone, const double *point)
{
    static thread_local Body body; pose(body, p, time);
    return firmness(body.solid, p.height, heading(p.at.facing), heading(p.at.facing+look_round(p)), bone, {point[0], point[1], point[2]});
}
extern "C" double physics_hurts_like(double speed, double one, double other) { return hurts_like(speed, one, other); }
extern "C" double physics_swung(const Player &was, double then, const Player &now, double time, double turned)
{
    Body from, to; pose(from, was, then, false); pose(to, now, time, false);
    return swung(from.solid, to.solid, now.height, turned);
}
extern "C" void physics_feel(const Player &p, double time, int bone, double speed, Player *out) { *out = p; feel(*out, time, bone, speed); }
