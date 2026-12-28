// What the boots can push and hold, and answering a push.
#include "movement/player.hpp"
#include <cstdio>

namespace {

std::uint32_t crc32(const char *text, int length)       // as zlib has it
{
    static constexpr std::uint32_t half[16] = {0, 0x1DB71064, 0x3B6E20C8, 0x26D930AC, 0x76DC4190, 0x6B6B51F4, 0x4DB26158, 0x5005713C,
        0xEDB88320, 0xF00F9344, 0xD6D6A3E8, 0xCB61B38C, 0x9B64C2B0, 0x86D3D2D4, 0xA00AE278, 0xBDBDF21C};
    std::uint32_t c = ~0u;
    for (int i = 0; i < length; i++) { c ^= std::uint8_t(text[i]); c = c>>4^half[c&15]; c = c>>4^half[c&15]; }
    return ~c;
}

const V2 *point(const V2 &centre) { return given(centre.x) ? &centre : nullptr; }

// The hardest its planted feet can push it back against going ``along``, m/s². ``trusts`` is the grip it goes by, if not what
// the turf there holds; ``flatter`` as in leg_gives.
double gives(const Player &p, const Moment &m, double load, V2 along, double trusts = 0, double flatter = 0)
{
    const double strong = p.freshness*(LEGS[0]+LEGS[1]*p.rated(p.strength, STRENGTH)); const V2 centre = p.offset(); double most = 0;
    for (Side side : {LEFT, RIGHT}) if (const Foot &foot = m.gait->feet[side]; foot.planted())
        most = std::max(most, leg_gives(m, side, along, load, trusts ? trusts : holds(p, foot), flatter, strong, point(centre)));
    return GRAVITY*most;
}

// Which way its feet answer its sway, how hard they mean to and how hard they can from where they stand, m/s².
struct Answer { V2 along; double wanted, most; };
Answer answer(const Player &p, const Moment *m, double load)
{
    const V2 r = p.sway.push+2*p.balance_rate()*p.sway.off; const double wanted = size(r);
    if (!wanted) return {{0, 0}, 0, 0};
    const V2 along = (1/wanted)*r; double most = p.bracing()*std::min(1., load);
    if (m) most = std::min(most, gives(p, *m, load, along));
    return {along, wanted, most};
}

}

// How hard the turf there holds a boot, over its load: ``grip`` on the whole, on a pitch so uneven. The same everywhere from
// one day to the next (movement/traits.py: PATCHES).
double turf_grip(V2 at, double grip, double uneven, double pitch)
{
    if (!uneven) return grip;
    double total = 0;
    for (double patch : PATCHES) {
        const double x = at.x/patch, y = at.y/patch, i = std::floor(x), j = std::floor(y), u = smooth(x-i), v = smooth(y-j); double corner[4];
        for (int n = 0; n < 4; n++) {
            char text[96];
            const int length = std::snprintf(text, sizeof text, "%lld,%lld,%lld,%lld", (long long)pitch, (long long)(patch*10), (long long)i+n%2, (long long)j+n/2);
            corner[n] = crc32(text, length)/4294967296.;
        }
        total += (corner[0]+(corner[1]-corner[0])*u)*(1-v)+(corner[2]+(corner[3]-corner[2])*u)*v;
    }
    return grip*(1+uneven*(total-1)/.3035);             // the two together have a mean of 1 and vary by .3035
}

bool slipping(const Foot &foot) { return foot.planted() && given(foot.slip_since); }
double holds(const Player &p, const Foot &foot) { return turf_grip(foot.anchor, p.grip, p.uneven, p.pitch)*(given(foot.slip_since) ? TORN : 1); }

// The lasting push of another body its feet mean to meet, over g: the next step goes where that can come from. (A knock is
// stepped under by the stride itself, at the velocity it gave.)
V2 met(const Player &p)
{
    V2 a = p.sway.given() && size(p.sway.push) >= size(p.awaited) ? p.sway.push : p.awaited;
    const V2 ahead = V2{p.active.x, p.active.y}-p.place(); const double hard = size(a), far = size(ahead);
    if (p.sway.given() && hard > 1 && far) {
        // Meaning to go through it, the feet go where its hardest push can come from.
        const double drive = std::max(0., -dot(ahead, a)/hard/std::max(far, .3));
        a = std::max(1., drive*EFFORT*p.bracing()/hard)*a;
    }
    const V2 meets = (-1/GRAVITY)*a;
    if (!p.sway.given() || !p.strides()) return meets;
    // Pressed from the side, it stays set as the push comes and goes, and eases off slowly.
    const V2 was = p.gait.brace; const double before = size(was);
    if (!before) return meets;
    const double kept = square(dot(was, leftwards(heading(p.at.facing)))/before)*std::exp(-TICK/EASES);
    return kept*before > size(meets) && dot(meets, was) >= 0 ? kept*was : meets;
}

// Of ``now``, ``was`` a tick on: pressing off a foot it is about to lift, it comes over the other.
void shift_weight(const Player &was, Player &now, double dt)
{
    if (!given(was.gait.shifts)) return;
    const Side side = was.gait.shifts ? RIGHT : LEFT;
    const V2 across = was.gait.feet[other(side)].anchor-was.gait.feet[side].anchor, way = (1/size(across))*across;
    const V2 v = (was.trusts()*GRAVITY*was.load()*dt-dot(now.velocity()-was.velocity(), way))*way;
    now.at.vx += v.x; now.at.vy += v.y;
}

// As it goes in to shove a body, it does not brake with its legs what it drives on with its hands.
void shove_on(const Player &was, Player &now, double dt)
{
    const double hard = size(was.awaited);
    if (was.shoves() <= 0 || !hard) return;
    const V2 way = (-1/hard)*was.awaited; const double slows = dot(now.velocity()-was.velocity(), way);
    if (slows < 0 && dot(was.velocity(), way) > 0) now.shove((-was.shoves()*slows)*way, dt);
}

// It moves no harder than the planted feet can push from where they stand: along its travel, and across it. (Whether the turf
// holds that, it finds out: ``slip``.) What they cannot give is not made up for later. Nor can feet that all stand to one side
// of it hold it still: it goes the other way (a stride's steps, one after the other, take that out of a body on the move).
void push_off(const Player &was, const Moment &m, Player &now, double dt)
{
    const Gait &gait = was.gait; const double load = was.load(); const V2 push = now.velocity()-was.velocity(), centre = was.offset();
    if (now.dive.given() || load <= 0) return;
    const double hard = size(push), stood = gait.airborne() ? 0 : on_the_spot(m.speed), high = HIP*was.height+gait.rise.z, most = TIPS*TRUNK_INERTIA*square(was.height);
    const V2 along = m.speed > 1 ? (1/m.speed)*m.velocity : hard ? (1/hard)*push : m.forward;
    const bool leans = was.leant_on(); V2 shorts = {0, 0}, tipping = leans ? V2{0, 0} : was.tipping;
    // Leaning the way it drives on, it has that much to come upright by over its next steps; slowing down there are none.
    // Only a clean drive off: free of other bodies, pushing the way it travels, and not leaning into a turn.
    const V2 over = std::tan(gait.lean.x)*m.forward-std::tan(gait.lean.y)*m.left;
    const double clean = was.sway.given() || !m.speed || !hard ? 0.
        : m.unpressed()*std::pow(share(dot(push, m.velocity)/(hard*m.speed)), 4)*share(1-std::abs(gait.lean.y)/.05);
    for (V2 axis : {along, leftwards(along)}) {
        double part = dot(push, axis); const V2 against = part > 0 ? -1*axis : axis;
        if (std::abs(part) > 1e-9) {
            const double rises = dot(m.velocity, against) < 0 ? clean*share(-dot(over, against)/std::tan(-BRAKING_LEAN)) : 0.;
            const double flatter = leans ? 0 : std::max(0., std::max(m.time.running, rises)*most-dot(tipping, against))/(high*load*GRAVITY*dt);
            const double lacks = std::abs(part)-gives(was, m, load, against, was.trusts(), flatter)*dt;
            if (lacks > 0) { shorts = shorts+lacks*against; part -= std::copysign(lacks, part); }
        }
        // The spot under its soles it presses on keeps it from tipping, as far as they reach.
        const V2 ways[2] = {axis, -1*axis}; double ends[2];
        for (int i : {0, 1}) ends[i] = std::max(foothold(m, LEFT, ways[i], point(centre)), foothold(m, RIGHT, ways[i], point(centre)));
        const double tips = dot(tipping, axis), even = (tips/(high*dt)-part/dt)/(load*GRAVITY);
        const double after = std::clamp(tips-dt*high*(load*GRAVITY*std::max(-ends[1], std::min(ends[0], even))+part/dt), -most, most);
        tipping = tipping+(after-tips)*axis;
        // How hard its own weight moves it a way its feet are all short of its centre of mass: below 0 they reach past it.
        if (stood) for (int i : {0, 1}) if (const double falls = -GRAVITY*load*ends[i], by = falls*stood*dt-(i ? -part : part); falls > 0 && by > 0) shorts = shorts+by*ways[i];
    }
    now.tipping = tipping;
    if (any(shorts)) now.shove(shorts, dt);
}

// Turning as a hit has it until its boots stop it.
void turn_on(const Player &was, Player &now, double dt)
{
    if (now.dive.given() && now.dive.falls) return;
    if (!was.spin || now.dive.given()) { if (was.spin) now.spin = 0; return; }
    const double slowed = std::copysign(std::max(0., std::abs(was.spin)-TURNING_GRIP*GRAVITY*was.load()/was.turn_inertia()*dt), was.spin);
    // Turning to bar the one who shoves it, it goes on turning as it is shoved.
    now.at.facing = wrapped((was.side_on ? now.at.facing : was.at.facing)+(was.spin+slowed)/2*dt); now.spin = slowed;
}

// No more push against its sway than its feet can give.
void brace(const Player &was, const Moment &m, Player &now, double time, double dt)
{
    if (now.dive.given() || was.airborne(time)) return;
    const double load = was.load(); const Answer a = answer(was, &m, load);
    V2 by = std::max(0., -dot(now.velocity()-was.velocity(), a.along)-a.most*dt)*a.along;
    const double turning = size(now.sway.turns);
    if (size(now.sway.push) > a.most && turning && !slipping(was.gait.feet[LEFT]) && !slipping(was.gait.feet[RIGHT])) {
        // Overpowered by the push itself, it gives ground: what its legs have left drives it the way it topples, back under its
        // trunk, and it topples that much less. (A leg that is all taken up with holding it up has none.)
        const double left = std::min(load*std::min(was.bracing(), GRAVITY*was.grip), GRAVITY*std::sqrt(std::max(0., square(LEG_FORCE)-load*load)));
        const double goes = std::min(turning, std::max(0., left-a.most)*dt)/turning;
        by = by+goes*now.sway.turns; now.sway.turns = (1-goes)*now.sway.turns;
    }
    if (any(by)) now.shove(by, dt);
}

// Its feet push no harder than the turf holds them. A foot asked for more slides away the way it pushes; the body gets only
// what is left of the push it was leaning on, and topples over the foot that went. ``was`` strides on from that foot.
void slip(Player &was, Player &now, double start, double dt)
{
    Gait &gait = was.gait; const double load = was.load(); const int down = planted(gait);
    if (now.dive.given() || !down || load <= 0 || dt < 1e-12) return;
    const V2 push = now.velocity()-was.velocity(); const double hard = size(push), full = GRAVITY*load*dt, want = hard/full;
    const bool sliding = slipping(gait.feet[LEFT]) || slipping(gait.feet[RIGHT]);
    // No turf holds less than this, so most steps need no look at it.
    if (!sliding && want < was.grip*(1-was.uneven/.3035)) return;
    double hold[2] = {0, 0};
    for (Side side : {LEFT, RIGHT}) if (gait.feet[side].planted()) hold[side] = holds(was, gait.feet[side]);
    const double have = (hold[LEFT]+hold[RIGHT])/down;
    if (!sliding && want <= have*(1+1e-9)) return;
    const V2 way = hard ? (1/hard)*push : V2{0, 0};
    for (Side side : {LEFT, RIGHT}) if (Foot &foot = gait.feet[side]; foot.planted()) {
        const bool slips = given(foot.slip_since); V2 v = slips ? foot.slip : V2{0, 0};
        if (!any(v) && want <= (slips ? hold[side] : std::max(hold[side], have))) continue;
        // The leg drives it one way and the turf drags on it the other.
        const double drives = want*std::max(0., 1-std::max(0., -dot(v, way))/SLIP_SPEED)*full/down/SWEPT_MASS, drags = hold[side]*full/down/SWEPT_MASS;
        v = v-drives*way; const double quick = size(v), left = quick ? std::max(0., 1-drags/quick) : 0;
        v = left*v; foot.slip = v; foot.anchor = foot.anchor+dt*v;
        if (left) {
            foot.slid = (slips ? foot.slid : 0)+size(v)*dt;
            if (!slips) foot.slip_since = start;
        } else {
            // A stopped boot can carry static traction again.
            foot.slip_since = NONE; foot.slid = 0;
        }
    }
    // The displaced anchor carries the changed support geometry into push_off. Only this tick's
    // missing ground impulse adds to the slip response.
    const double lacks = std::max(0., want-have)*full;
    if (!lacks || !any(way)) return;
    now.shove(-lacks*way, dt);
    if (!now.sway.given()) { now.sway = {{0, 0}, {0, 0}, was.awaited}; now.upset_at = start; }
    now.sway.off = now.sway.off+lacks*way; now.sway.turns = now.sway.turns+lacks*way;
    // The trunk goes over with the rest of the body.
    const V2 forward = heading(was.at.facing);
    gait.lean_rate = gait.lean_rate+(lacks/was.centre())*V2{dot(way, forward), dot(way, rightwards(forward))};
}

// After ``pushes`` over ``dt``: they change its velocity by impulse/mass. Its feet answer after a delay, as in balance
// experiments, so a brief knock is carried until they get under it, a steady push is leant into, and one harder than the
// player can push back at throws it further and further off, until it falls. ``caught``: each leg something stopped in its
// swing, or swept off the turf; the way from the obstacle, and how far it was taken along.
void push(Player &p, const Push *pushes, int many, double time, double dt, const Caught *caught, int legs)
{
    const bool strides = p.strides(), down = p.dive.given() && p.dive.launched_at <= time && time < p.dive.ready_at(), flies = p.jump.given() && time < p.jump.landing_at();
    V2 jolt = {0, 0}; double turns = 0;
    for (int i = 0; i < many; i++) { jolt = jolt+pushes[i].impulse; turns += pushes[i].turn; }
    jolt = (1/p.mass)*jolt; turns /= p.turn_inertia()*p.mass;
    const double centre = p.centre(), hard = size(jolt); const V2 forward = heading(p.at.facing), right = rightwards(forward), before = p.velocity(), v = before+jolt;
    // One it was ready for, it answers at once.
    Sway sway = p.sway.given() ? p.sway : Sway{{0, 0}, {0, 0}, p.awaited};
    if (!p.sway.given()) p.upset_at = time-(any(p.awaited) ? p.latency() : 0);
    if (strides && hard) {
        // As far as it leans into the push, its weight already meets it.
        const V2 along = (1/hard)*jolt; const double lean = -dot(p.gait.lean.x*forward+p.gait.lean.y*right, along);
        const double more = GRAVITY*std::tan(std::max(0., lean))-dot(sway.push, along);
        if (more > 0) sway.push = sway.push+more*along;
    }
    if (strides) for (int i = 0; i < legs; i++)
        p.gait = catch_foot(p.gait, here(p), caught[i].right ? RIGHT : LEFT, caught[i].from, time, given(caught[i].swept) ? &caught[i].swept : nullptr);
    // Its feet are already on their way for a push it feels coming on and for what it does itself: only the rest takes them
    // unawares.
    if (strides && !down) knock(p.gait, p.place(), before+dt*sway.push, v, p.at.facing, p.height);
    const double load = flies ? 0 : p.rises() ? p.load() : 1;
    // About the foot it stands or next lands on, a push above the centre of mass tips the body more, and one below it less.
    // With no foot down, one below it turns the body over its legs instead.
    const auto stands = [](const Foot &foot) { return foot.planted() && !given(foot.caught); };
    const bool stood = !strides || p.jump.given() || stands(p.gait.feet[LEFT]) || stands(p.gait.feet[RIGHT]);
    V2 tip = {0, 0}, bends = {0, 0};
    for (int i = 0; i < many; i++) {
        const double h = pushes[i].height;
        tip = tip+((stood || h >= centre ? h/centre : 1+(h-centre)*centre/p.tip_inertia())/p.mass)*pushes[i].impulse;
        bends = bends+(h-HIP_HEIGHT*p.height-p.lowered())*pushes[i].impulse;
    }
    if (strides && hard && !down) {
        // The arms stay behind as the body is knocked from under them, or round between them: turned to the left, its left arm
        // goes ahead.
        const V2 felt = jolt-dt*sway.push; const double rates[3] = {dot(felt, forward), dot(felt, right), turns*SHOULDER_JOINT*p.height};
        for (int i : {0, 1, 2}) p.gait.thrown_rate[i] += ARMS_LAG*rates[i];
    }
    // It meets the push it feels, up to what it can give, and what is left over.
    const double felt = std::min(1., p.bracing()*dt/std::max(1e-9, hard))/dt, answers = p.balance_rate()*dt;
    sway.push = sway.push+answers*(felt*jolt-sway.push);
    p.sway = sway;
    const Moment m = here(p); const Answer a = answer(p, strides ? &m : nullptr, load);
    sway.off = sway.off+tip; sway.turns = sway.turns+tip-jolt;
    const double off = size(sway.off);
    sway.off = sway.off-(std::min(a.wanted, a.most)*dt)*a.along;
    if (off) sway.turns = std::min(1., size(sway.off)/off)*sway.turns;
    const V2 goes = sway.off;
    // Halfway up, its feet are under it again: it keeps its balance on them or loses it.
    if ((down && time < p.dive.ready_at()-p.dive.rising()/2) || (!many && size(sway.off) < 1e-3 && size(sway.push) < 1e-2)) sway = none<Sway>();
    if (strides && many && !down) {
        // The ground did not give this push, so the trunk does not line up with it; it is turned by it, about the hips.
        const V2 turn = (1/(TRUNK_INERTIA*p.mass*square(p.height)))*bends;
        p.gait.velocity = p.gait.velocity+jolt; p.gait.lean_rate = p.gait.lean_rate+V2{dot(turn, forward), dot(turn, right)};
    }
    p.sway = sway; p.awaited = {0, 0}; p.at.vx = v.x; p.at.vy = v.y;
    if (!down) p.spin += turns;
    else if (p.dive.falls) p.dive.turning += turns;
    else p.spin = 0;
    // In the air, or going down already, it has no balance to lose.
    if (flies || (down && time < p.dive.rising_at())) return;
    if (const double far = imbalance(p); far > 1) fall(p, goes, time, size(goes)*(1-1/far)/centre);
}
