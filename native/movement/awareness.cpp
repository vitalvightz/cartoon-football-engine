// What a player sees, knows and steers clear of.
#include "movement/player.hpp"

bool sees(const Player &p, V2 at) { const V2 ahead = at-p.place(); return dot(ahead, heading(p.at.facing)) > size(ahead)*std::cos(FIELD_OF_VIEW); }

// Seen or felt just now.
void notices(Player &p, double who, double time)
{
    double since = time; int n = 0;
    for (const Known &one : p.aware) if (one.who == who && time-one.last < MEMORY) { since = one.since; break; }
    for (const Known &one : p.aware) if (given(one.who) && one.who != who && time-one.last < MEMORY) p.aware[n++] = one;
    if (n == KNOWN) std::copy(p.aware+1, p.aware+n--, p.aware);     // (the one longest ago)
    p.aware[n++] = {who, since, time};
    while (n < KNOWN) p.aware[n++] = {NONE, NONE, NONE};
}

// How surely (0-1) it knows, unseen, where somebody is: what it saw or felt takes its reaction time to tell it anything, and fades.
double sure_of(const Player &p, double who, double time)
{
    for (const Known &one : p.aware) if (one.who == who && time-one.since >= p.reaction) return std::max(0., 1-(time-one.last)/MEMORY);
    return 0;
}

// The push it gets ready for if it knows they are about to collide (Santos et al. 2010): how ``sure`` it is of the other, certain if it sees them
// too. One it has not noticed yet (sure_of) takes it unawares.
bool foresees(const Player &p, const Player &other, double sure, V2 &push)
{
    const V2 gap = other.place()-p.place(); V2 travel = other.velocity()-p.velocity(); const double far = size(gap); double speed = size(travel);
    if (given(p.swerve.arrival[0]) && far > STEP_TIME*speed) {
        // Going round something, it is where that takes it that counts, while a step can still change it.
        travel = other.velocity()-V2{p.swerve.arrival[0], p.swerve.arrival[1]}; speed = size(travel);
    }
    if ((p.sway.given() && size(p.sway.off) > LIGHT_TOUCH) || p.dive.given() || !far || !speed) return false;
    double until = -dot(gap, travel)/square(speed); const double miss = std::abs(cross(gap, travel))/speed;
    if (until <= 0 || miss >= BODY_WIDTH) return false;
    until -= std::sqrt(square(BODY_WIDTH)-square(miss))/speed;
    if (sure && sees(p, other.place())) sure = 1;       // in view, but only once it has noticed them
    // It has the time a step takes to set its feet, too.
    if (!sure || until > READY+STEP_TIME*p.slowness()+.28-p.reaction) return false;
    // Along the line between them when they meet.
    const V2 meet = -1*(gap+std::max(0., until)*travel); const double long_ = size(meet), closing = dot(meet, travel)/long_;
    // Standing off its feet by v*sqrt(l/g), it would be balanced once the hit has changed its speed by v: what a lasting v*sqrt(g/l) asks.
    const double knock = closing*other.mass/(p.mass+other.mass);
    push = (sure*std::min(p.bracing(), knock*std::sqrt(GRAVITY/p.centre()))/long_)*meet;
    return true;
}

Lies boot(V2 at, double yaw, double height)
{
    const double length = FOOT*height, wide = BALL_BREADTH*length/2; const V2 way = heading(yaw);
    return {at+(wide-ANKLE_FROM_HEEL*length)*way, at+((1-ANKLE_FROM_HEEL)*length-wide)*way, wide};
}

namespace {

// How far a turf point is from the line between two others.
double off(V2 point, V2 a, V2 b)
{
    const V2 along = b-a; const double length = dot(along, along);
    return size(point-a-(length ? share(dot(point-a, along)/length) : 0)*along);
}

}

bool clear_of(const Player &p, V2 place, const Lies *things, int many)
{
    const Lies own = boot(place, p.at.facing, p.height);
    for (int i = 0; i < many; i++) for (V2 at : {own.one, .5*(own.one+own.other), own.other}) if (off(at, things[i].one, things[i].other) < own.radius+things[i].radius) return false;
    return true;
}

// Whether it is free to swerve or hop at all.
bool may_avoid(const Player &p, double since, double time)
{
    return p.rises() && !p.gait.hops() && !p.dive.given() && !p.jump.given() && !p.command.given()
        && time-since >= p.reaction && imbalance(p) <= HOP_BALANCE && !(given(p.swerve.x) && time < p.swerves_until);
}

namespace {

constexpr int AHEAD = 40; constexpr double EVERY = .02;     // how far ahead it looks, and how closely

// The intent, until when, of the least change of velocity that keeps it clear of what is ``under`` its path, no more than ``most``.
template<class Under> bool goes_aside(Player &p, Under under, double first, double last, double time, const Limits &l, double most)
{
    const V2 velocity = p.velocity(); const double speed = size(velocity); const Timing t = timing(speed, p.height, p.gait.style);
    const auto pushes = [&](Side side) {
        // When that foot can next push: a step is steered as it lands.
        const Foot &foot = p.gait.feet[side]; const bool down = foot.planted();
        if (!speed || (down && part(BEATS[side]+t.duty-p.gait.phase) > t.duty/2)) return 0.;
        const double land = down ? BEATS[side]+std::ceil(p.gait.phase-BEATS[side]) : foot.land;
        return std::max(0., land-p.gait.phase)*t.period;
    };
    const double when[2] = {pushes(LEFT), pushes(RIGHT)}; const V2 forward = heading(p.at.facing), rightward = rightwards(forward);
    // On and back come to mind first, then to the side it can go sooner.
    static const int left_first[] = {0, 4, 2, 6, 1, 3, 7, 5}, right_first[] = {0, 4, 6, 2, 7, 5, 1, 3};
    const int *thinks = when[LEFT] <= when[RIGHT] ? left_first : right_first; const int many = std::min(8, 2+int(std::nearbyint(6*p.judgement)));
    const double aside = given(l.lateral_accel) && l.lateral_accel ? std::min(l.accel, l.lateral_accel) : l.accel;
    for (double change : SWERVES) {
        if (change > most) break;
        double best = NONE, goes = 0; V2 went = {0, 0};
        for (int i = 0; i < many; i++) {
            const int n = thinks[i]; const double ahead = std::cos(n*PI/4), right = std::sin(n*PI/4), along = dot(velocity, forward);
            // Holding back it stops at the most, unless it stood already.
            const double by = n == 4 && along > 1 ? std::min(change, along) : change;
            const V2 way = ahead*forward+right*rightward, then = velocity+by*way; const double fast = size(then);
            if (fast > l.top) continue;
            // Off the right foot to the left, off the left foot to the right.
            const double delay = right > .1 ? when[LEFT] : right < -.1 ? when[RIGHT] : std::min(when[LEFT], when[RIGHT]);
            if (delay >= first) continue;
            const double brake = l.brake*(1-(given(l.brake_taper) ? l.brake_taper : 0)*square(std::min(1., speed/l.top)));
            const double drive = l.accel*std::max(.05, 1-std::pow(speed/l.top, given(l.falloff) && l.falloff ? l.falloff : 2.));
            const double back = along > -by*ahead-1e-9 ? brake : l.accel*BACK_ACCEL_SHARE, hard = 1/size(V2{ahead/(ahead > 0 ? drive : back), right/aside});
            bool clear = true;
            for (int k = 1; k <= AHEAD && clear; k++) {
                const double at = k*EVERY, gone = std::max(0., at-delay), took = std::min(gone, by/hard);
                clear = !under(at, SWERVE_BERTH, (hard*took*took/2+by*(gone-took))*way);
            }
            // Of those that do, the soonest begun.
            if (clear && !(delay >= best)) { best = delay; went = then; goes = fast; }
        }
        if (!given(best)) continue;
        const bool moves = goes > .3; const V2 to = p.place()+(moves ? 2. : 0.)*went;
        p.swerve = {to.x, to.y, p.at.facing, time+best, time, NONE, {moves ? went.x : NONE, moves ? went.y : NONE}, {NONE, NONE}, 0};
        p.swerves_until = time+last+.02;
        return true;
    }
    return false;
}

struct Over { double up = FAR; bool clears = false, now = false; Hop hop = {}; };

// The speed it must leave the turf with to go over what is ``high`` in its way, whether that clears it, and whether it is time yet.
Over goes_over(const Player &p, const double high[AHEAD], double first, double last)
{
    const Moment m = here(p); const int down = planted(p.gait);
    if (!down) return {};
    // Standing or walking, it dips and springs, as long as that takes.
    double left = stance_left(m), leaves = left; const bool springs = !given(left);
    const auto takes = [&](double up) { return spring_time(up, down, p.height, m.speed); };
    if (!springs && first <= leaves) return {};
    // There is another step to take first. That one leaves the turf last before it.
    bool waits = !springs && leaves+m.time.period/2 < first-.06;
    if (waits) left = leaves = leaves+std::floor((first-.02-leaves)/(m.time.period/2))*m.time.period/2;
    double most = spring_speed(p, down), tall = 0, end = last;
    // What its leg can still give before that foot leaves (a half sine's mean).
    if (!springs) most = std::min(most, p.gait.rise.v+(LEG_FORCE*2/PI-1)*GRAVITY*leaves);
    if (most <= .3) return {};
    for (int k = AHEAD; k >= 1; k--) { tall = std::max(tall, high[k-1]); if (k*EVERY > first && !high[k-1]) end = k*EVERY; }
    tall += .03;
    Over out; out.up = most; double clear = (HIP-SHIN*std::sin(KNEE_FLEXION))*p.height; const double meets = meeting_rise(m, LEFT)-p.gait.rise.z;
    for (int n = 4; n <= int(most*10); n++) {
        // How far its feet are up then.
        const double rises = n/10./GRAVITY, off = springs ? takes(rises*GRAVITY) : left, flight = rises+std::sqrt(2*std::max(0., GRAVITY*square(rises)/2-meets)/GRAVITY);
        const double share = std::min(hop_share(first-off, off+flight-first), hop_share(end-off, off+flight-end));
        // As low as it can, its feet drawn up no more than is easy.
        if (share > 0 && tall/share <= HOP_TUCK*p.height+n*n/200./GRAVITY) { out.up = n/10.; clear = tall/share; out.clears = true; break; }
    }
    if (springs) {
        if (takes(out.up) >= first) return {};
        waits = takes(out.up) < first-HOP_SPARE;
    }
    // One that will not clear it is a last resort.
    out.now = !waits; out.hop = {out.up, clear, NONE};
    return out;
}

}

// Set to keep clear of ``other``, who is in its way and whom it has seen there. It goes round, speeds up, holds back or hops over: whichever
// changes its velocity least of those it thinks of and that the foot it is on and the time left allow. If that is more than its bravery grants
// the hit it sees coming, it takes the hit. ``shapes``: the other laid out as it will be in .1, .3 and .6 s, as this one reads it.
bool avoids(Player &p, const Player &other, const Shape shapes[3], double time, const Limits &limits)
{
    const V2 at = p.place(), velocity = p.velocity(), way = other.velocity(); const double pace = size(way), decel = other.dive.given() ? other.dive.slides : 0;
    // How high what lies under it then is. Read badly, a slide goes on as it is now: as fast and no more laid out.
    const auto under = [&](double t, double berth, V2 off) {
        double gone = t, high = 0;
        if (pace && decel) { const double slows = std::min(t, pace/decel); gone = t-p.reading*(t-slows+decel*square(slows)/2/pace); }
        const V2 there = at+t*velocity+off-gone*way; const Shape &shape = shapes[(t > .2)+(t > .45)];
        for (int i = 0; i < shape.many; i++) {
            const auto &one = shape.part[i]; const V2 v = there-flat(one.at);
            if (dot(v, v) < square(one.radius+berth*p.height)) high = std::max(high, one.at.z+one.radius);
        }
        return high;
    };
    double high[AHEAD], first = 0, last = 0;
    for (int k = 1; k <= AHEAD; k++) { high[k-1] = under(k*EVERY, HOP_BERTH, {0, 0}); if (high[k-1]) { last = k*EVERY; if (!first) first = last; } }
    if (!first) return false;
    const double hit = size(velocity-(pace ? std::max(0., 1-p.reading*decel*first/pace) : 0)*way), most = hit*(DREAD[0]+(DREAD[1]-DREAD[0])*p.bravery);
    const Over over = other.dive.given() ? goes_over(p, high, first, last) : Over();
    if (goes_aside(p, under, first, last, time, limits, over.clears ? std::min(most, over.up) : most)) return true;
    if (!(over.up <= most) || !over.now) return false;
    p.gait.hop = over.hop;
    return true;
}

// Set to keep clear of ``others`` on the way to where it is going. It takes the velocity nearest the one it wants that its feet can bring
// it to in time to pass them all, or else the one that keeps it furthest from them, and looks again a step later.
void goes_round(Player &p, const Other *others, int many, double time, const Limits &l)
{
    if (!p.strides() || p.gait.hops() || p.dive.given() || p.jump.given() || p.command.given() || imbalance(p) > HOP_BALANCE || (given(p.swerve.x) && time < p.swerves_until)) return;
    const V2 at = p.place(), velocity = p.velocity(), to = V2{p.active.x, p.active.y}-at; const double speed = size(velocity), far = size(to);
    if (far < .1 || p.active.ready_at > time) return;
    const double pace = std::min(std::max(speed, 1.), far/STEP_TIME), duty = timing(speed, p.height, p.gait.style).duty; const V2 wants = (pace/far)*to;
    // Its feet push only while they are down, and to the side only the outer one does.
    const double aside = (given(l.lateral_accel) && l.lateral_accel ? std::min(l.accel, l.lateral_accel) : l.accel)*std::min(1., duty), along = l.brake*std::min(1., 2*duty);
    const V2 unit = speed > .3 ? (1/speed)*velocity : (1/far)*to; const int steps = int(std::nearbyint(std::min(ROUND_AHEAD, far/pace)*10));
    const auto spare = [&](V2 goes) {
        // The least it passes them by, past what it means to.
        const V2 change = goes-velocity; const double takes = std::max(1e-6, size(V2{dot(change, unit)/along, cross(change, unit)/aside})); double least = FAR;
        for (int n = 1; n <= steps; n++) {
            const double t = n*.1, gone = t < takes ? t*t/2/takes : t-takes/2; const V2 there = at+t*velocity+gone*change;
            for (int i = 0; i < many; i++)
                least = std::min(least, size(others[i].at+t*others[i].velocity-there)-std::min(ROUND_BERTH*p.height, size(others[i].at-at)-.02));
        }
        return least;
    };
    if (spare(wants) >= 0) { p.swerve = none<Intent>(); p.swerves_until = NONE; return; }
    struct Way { double off; V2 goes; } ways[1+2*(sizeof ROUND_SPEEDS)*(sizeof ROUND_WAYS)/sizeof(double)/sizeof(double)]; int n = 0;
    ways[n++] = {pace, {0, 0}};
    for (double slower : ROUND_SPEEDS) for (double round : ROUND_WAYS) for (double sign : {1., -1.}) {
        if (!round && sign < 0) continue;
        const V2 turned = heading(sign*round*PI/180), goes = slower*(wants.x*turned+wants.y*leftwards(turned)); ways[n++] = {std::hypot(goes.x-wants.x, goes.y-wants.y), goes};
    }
    std::stable_sort(ways, ways+n, [](const Way &a, const Way &b) { return a.off < b.off; });
    double best = NONE; V2 goes = {0, 0};
    for (int i = 0; i < n; i++) {
        const double room = spare(ways[i].goes);
        if (!(room <= best)) { best = room; goes = ways[i].goes; }
        if (room >= 0) break;
    }
    // Running on, it curves round; sideways on or going back it stays so.
    const double fast = size(goes); const V2 target = at+(fast ? 2 : speed/2/along)*(fast ? goes : velocity);
    p.swerve = {std::clamp(target.x, 0., 105.), std::clamp(target.y, 0., 68.), fast && dot(goes, heading(p.at.facing)) > .5*fast ? std::atan2(goes.y, goes.x) : p.at.facing,
                time, time, NONE, {fast ? goes.x : NONE, fast ? goes.y : NONE}, {NONE, NONE}, 0};
    p.swerves_until = time+ROUND_AGAIN;
}

extern "C" double movement_sure_of(const Player &p, double who, double time) { return sure_of(p, who, time); }
extern "C" bool movement_foresees(const Player &p, const Player &other, double sure, V2 *push) { return foresees(p, other, sure, *push); }
// ``things``: [from (x, y), to (x, y), radius] of what lies there whenever its foot comes.
extern "C" int movement_steps_clear(const Player &p, int many, const Lies *things, Player *out)
{
    *out = p; steps_clear(*out, [&](double, V2, Lies *there) { std::copy_n(things, many, there); return many; });
    return 0;
}
