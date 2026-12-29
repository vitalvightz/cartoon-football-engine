// Weight, balance and how a player sets itself for a push.
#include "movement/player.hpp"

Topples topples(const Player &p)
{
    const double centre = p.centre(), length = centre+p.tip_inertia()/centre;
    return {std::sqrt(GRAVITY/length), std::sqrt(GRAVITY*length)/centre};
}

// How fast its own weight and speed take it past its planted feet: how far its extrapolated centre of mass is beyond them
// (Hof et al. 2005). A runner's always is, and its next step is already on its way.
V2 teeters(const Player &p, const Moment &m)
{
    const double stood = on_the_spot(m.speed);
    if (!p.poised() || !stood || p.gait.airborne()) return {0, 0};
    const double rate = topples(p).rate, hips = HIP*p.height+p.lowered(); const V2 to = p.offset()+(1/rate)*p.velocity();
    V2 past = {0, 0};
    for (V2 way : {m.forward, -1*m.forward, m.left, -1*m.left}) {
        const double over = -std::max(foothold(m, LEFT, way, &to), foothold(m, RIGHT, way, &to))*hips*rate*stood;
        if (over > 0) past = past+over*way;
    }
    return past;
}

// The sudden velocity ``way`` (m/s) its feet can still get under. ``m``: null without a gait.
double balance_limit(const Player &p, const Moment *m, V2 way)
{
    const double length = size(way); const V2 forward = heading(p.at.facing);
    double ahead = 0, across = 0, lean = 1;
    if (length) {
        ahead = dot(way, forward)/length; across = dot(way, rightwards(forward))/length;
        const double *furthest = RECOVERY_LEAN;         // front, side, back
        lean = 1/size(V2{ahead/std::tan(furthest[ahead >= 0 ? 0 : 2]), across/std::tan(furthest[1])});
    }
    const double rating = BALANCE_SHARE*p.rated(p.balance, BALANCE)+(1-BALANCE_SHARE)*p.rated(p.strength, STRENGTH);
    const double able = rating < UNTRAINED ? BALANCE_RANGE[0]+(BALANCE_RANGE[1]-BALANCE_RANGE[0])*rating/UNTRAINED
        : BALANCE_RANGE[1]+(BALANCE_RANGE[2]-BALANCE_RANGE[1])*(rating-UNTRAINED)/(1-UNTRAINED);
    // A step reaches as far from lowered hips, which topple over it faster. One that comes later, for slower reactions or
    // legs, catches less.
    const Topples t = topples(p); const double step = STEP_TIME+p.latency()-LATENCY+(p.slowness()-1)*(STEP_TIME-LATENCY);
    double limit = std::exp(t.rate*(STEP_TIME-step))*lean*CENTRE_OF_MASS*p.height*t.caught*able;
    if (length && m) {
        // That is from an ordinary stance. Over a foot already set further out that way it topples later, by the time the
        // step takes. With both feet off the turf, the trunk's lean says how far it is ahead of where its feet push from: a
        // runner speeding up leans into what comes at him, and has that far to go before he is over them.
        const double hips = HIP*p.height+p.lowered(); double further;
        if (p.gait.airborne()) {
            const V2 over = std::tan(p.gait.lean.x)*forward+std::tan(p.gait.lean.y)*rightwards(forward);
            further = -hips*dot(over, way)/length;
        } else {
            const double sole = FOOT*size(V2{(ahead > 0 ? .75 : .25)*ahead, BALL_BREADTH/2*across}); const V2 centre = p.offset();
            further = footing(*m, (1/length)*way, given(centre.x) ? &centre : nullptr)*hips-(FEET_STANDING*std::abs(across)+sole)*p.height;
        }
        limit += t.caught*(1-std::exp(-t.rate*step))*std::max(0., further);
    }
    return p.freshness*limit;
}

// How far out of balance it is: at 1 its feet can no longer save it. A body goes over only as fast as it moves or turns that
// way: one stopped in its tracks has lost its stride, not its balance.
double imbalance(const Player &p)
{
    if (!p.strides() && !p.sway.given()) return 0;
    const Moment m = here(p); const Moment *strides = p.strides() ? &m : nullptr;
    if (!p.sway.given()) { const V2 own = teeters(p, m); return any(own) ? size(own)/balance_limit(p, strides, own) : 0; }
    const V2 off = p.sway.off; const double far = size(off);
    if (!far) return 0;
    const double moving = std::max(0., dot(p.velocity(), off)/far)+std::max(0., dot(p.sway.turns, off)/far);
    return std::min(far, moving)/balance_limit(p, strides, off);
}

namespace {

// How it sets itself for a push it feels or sees coming, the more the harder: trunk lean ahead, how far each foot goes from
// where ``met`` has it, how much lower its hips.
Posture set_for_it(const Player &p, const Moment &m)
{
    Posture sets{};
    const V2 a = met(p); const double push = size(a);
    if (!push || p.jump.given() || p.dive.given()) return sets;
    const double x = dot(a, m.forward), y = dot(a, m.left);
    // Only as far as the push comes from its side: against one from in front or behind, its planted feet give more from where
    // its step puts them.
    const double side = square(y/push), hip = HIP*p.height, bend = SET_KNEES*std::min(1., push*GRAVITY/p.bracing());
    // As low as knees bent so far, on legs slanting against it, carry the hips; .3 of that running: ball carriers drop from
    // 49.1% of stature to 44.6 as they are tackled (Wheeler & Sayers 2011).
    double low = hip*(1-std::max(std::cos(SET_LOWEST/2), std::cos(bend/2)/std::sqrt(1+push*push)))*(1-.7*std::min(1., m.speed/JOG_SPEED));
    // Its stride, once it has one, places its feet. Going over, it is as low as it had got, and steps to save itself, not to
    // set itself.
    const double still = std::max(0., 1-m.speed/JOG_SPEED), steady = std::max(0., 1-2*imbalance(p))*side, set = still*steady;
    // It leans over its knees, but not the way a push from behind sends it.
    const Posture &has = p.gait.posture; double lean = bend/2*still*std::min(1., 1+x/push);
    lean = std::max(steady*lean, std::min(lean, has.lean.x)); low = std::max(steady*low, std::min(low, has.hips));
    double back[2];
    for (Side foot : {LEFT, RIGHT}) back[foot] = -dot(p.gait.feet[foot].anchor-p.place(), a);
    const double under = TRUNK_BALANCE*p.height*std::sin(lean), apart = STAGGER*hip, wide = SET_WIDE*p.height*bend/SET_KNEES;
    // Its far foot goes no further than its leg reaches from hips so low, nor behind them than the hip lets it; the other
    // keeps its distance.
    double reach = std::sqrt(hip*hip-square(hip-low));
    if (x > 0) reach = std::min(reach, (hip-low)*std::tan(-HIP_FLEXION[0])*push/x);
    const double pair = std::max(0., ((1-PLACE_ACCELERATING)*hip+apart)*push-under*x/push-reach)/push;
    const Side far = back[LEFT] >= back[RIGHT] ? LEFT : RIGHT;
    sets.lean = {lean, 0}; sets.hips = low;
    for (Side foot : {LEFT, RIGHT}) { const double out = pair+(foot == far ? -apart : apart); sets.feet[foot] = {set*(under+out*x), set*(sign(foot)*wide+out*y)}; }
    return sets;
}

// Going back the way it does not face, 0 to 1, from where its own push is taking it.
double backing(const Moment &m) { return share(-dot(m.velocity+(BACKS_IN*GRAVITY)*m.push, m.forward)/BACKS_OFF); }

}

// The posture it means to hold at ``time``.
Posture posture(const Player &p, const Moment &m, double time)
{
    // A foot action goes down with its hips, from when it is meant.
    const double down = p.command.given() && p.command.kind == TACKLE && time < p.command.end_at ? p.command.crouch : 0;
    const Pose &pose = p.pose;
    if (!given(pose.lean.x)) {
        // Dipping to jump and taking the landing, the trunk leans over the knees.
        const Posture sets = set_for_it(p, m); const V2 tips = p.jump.given() ? p.jump.lean : V2{0, 0};
        const double dips = p.jump.given() && p.rises() && p.gait.rise.v < .5 ? share(-p.gait.rise.z/JUMP_DIPS[0]) : 0;
        // Backing off, its trunk does not go over with its push as its legs do: it folds at the hips and sits back over bent knees.
        const double backs = p.jump.given() || p.dive.given() ? 0 : backing(m)*(1-share(size(met(p))/SET_FOR));
        const double folds = backs*std::max(0., BACKING_LEAN-p.gait.lean.x);
        return {{JUMP_DIPS[1]*dips+dot(tips, m.forward)+sets.lean.x+folds, -dot(tips, m.left)}, {sets.feet[LEFT], sets.feet[RIGHT]},
                std::max({down, sets.hips, backs*HIP*p.height*(1-std::cos(BACKING_KNEES/2))})};
    }
    // One that says where both its feet go has chosen its stance itself.
    const Posture sets = given(pose.feet[LEFT].x) && given(pose.feet[RIGHT].x) ? Posture{} : set_for_it(p, m);
    Posture means = {pose.lean, {}, std::max(down, pose.low ? pose.low : sets.hips)};
    // The feet stand under the centre of mass, which a leaning trunk moves.
    const V2 under = TRUNK_BALANCE*p.height*V2{std::sin(pose.lean.x), -std::sin(pose.lean.y)};
    for (Side side : {LEFT, RIGHT}) means.feet[side] = given(pose.feet[side].x) ? pose.feet[side]-V2{0, sign(side)*FEET_STANDING*p.height} : under+sets.feet[side];
    return means;
}
