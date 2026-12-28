// Carrying the stride and arms along with the movement.
#include "movement/player.hpp"

namespace {

// How short its feet may be of the push it means to give, over its grip, before it steps as fast as to save itself (estimate).
constexpr double SHORT = .5;

template<int N> void fade(double (&row)[N], double share) { for (double &v : row) v *= share; }

// Off its feet, the body comes to carry its legs along; the stride they were in runs on as it dies away.
void carried_along(const Player &was, Player &now, double start, double end)
{
    const Dive &d = was.dive; const double free = std::exp(-std::max(0., (start+end)/2-d.launched_at)/STRIDE_FADE); const V2 at = now.place(); const bool stands = d.slide() && start >= d.rising_at();
    const V2 moved = (stands ? 0 : 1-free)*(at-was.place());
    const Moment m(was.gait, at, was.gait.velocity, now.at.facing, now.height); const double drop = m.drop(end);
    Gait gait = was.gait;
    gait.phase += free*here(was).rate()*(end-start);
    for (const Foot &foot : was.gait.feet) if (!foot.planted()) gait.phase = std::min(gait.phase, foot.land);
    for (Side side : {LEFT, RIGHT}) {
        Foot &foot = gait.feet[side];
        foot.anchor = foot.anchor+moved;
        // A foot left behind is dragged once its leg is straight.
        if (foot.planted() || given(foot.caught)) foot.anchor = within_reach(m, side, foot.anchor, drop+foot_point(m, side).z);
    }
    const bool falling = d.falls && now.dive.given(), lies = d.falls || d.slide();
    // It does not get up before it has come to rest.
    if (falling && d.settled_at() < end && end < d.rising_at() && (size(now.velocity()) > .3 || std::max(std::abs(now.spin), std::abs(now.dive.tip_rate)) > 1
            || now.dive.curl > .05 || end < d.settled_at()+was.aches()))
        now.dive.recovery = std::max(now.dive.recovery, end+.05+d.get_up-d.landing_at);
    const bool rises = lies && now.dive.given() && start < now.dive.rising_at() && now.dive.rising_at() <= end;
    if (rises && falling) now.dive.front = std::cos(now.at.facing-std::atan2(now.dive.direction.y, now.dive.direction.x));
    if ((lies && start < d.settled_at() && d.settled_at() <= end) || rises) {
        // Laid out on the turf its legs are straight whatever the stride was, and it gets up onto both feet from there.
        // A slider's come down where the last of its slide brings it.
        const V2 v = now.velocity(); const double on = rises && d.slide() ? std::min(1/(2*d.slides), SLIDE_SIT*now.height/std::max(1e-9, dot(v, v)))*size(v) : 0;
        now.gait = steady_gait(at+on*v, {0, 0}, now.at.facing, now.height, was.gait.phase, end, was.gait.style);
        now.gait.arms = was.gait.arms; now.gait.pelvis = was.gait.pelvis; now.gait.arm_rate = {}; now.gait.pelvis_rate = {0, 0};
        return;
    }
    const double left = lies && end < d.settled_at() ? (1-d.laid_out(end))/std::max(1e-9, 1-d.laid_out(start)) : std::exp(-(end-start)/STRIDE_FADE);
    gait.velocity = left*gait.velocity;
    if (lies) {
        // Trunk and arms come to lie along the body too.
        gait.lean = left*gait.lean; gait.brace = left*gait.brace; fade(gait.arms.at, left);
        gait.chest = {left*gait.chest.hips, left*gait.chest.chest, left*gait.chest.hips_rate, left*gait.chest.chest_rate};
        gait.posture = {left*gait.posture.lean, {left*gait.posture.feet[LEFT], left*gait.posture.feet[RIGHT]}, left*gait.posture.hips};
    }
    // Up again, but still on top of somebody, it comes down on its own legs.
    if (d.falls && !now.dive.given() && d.over && gait.rises()) { gait.rise.z += d.over; gait.rise.v = d.over_rate; }
    // Nor do its feet step any longer to where it was going, whichever way it spins.
    if (d.falls && given(gait.aim)) gait.aim = now.at.facing+left*wrapped(gait.aim-was.at.facing);
    now.gait = gait;
}

// A tick on its feet, or in the air: the next stride, and what a foot landing does for its balance.
void stepped(const Player &was, Player &now, double start, double end, double heading, V2 wants)
{
    // It steps as fast against a body it feels or sees coming as to save itself.
    const bool pressed = was.sway.given(), startled = pressed && end-was.upset_at < was.latency(); const Moment before = here(was);
    double hurry = any(was.awaited) || (pressed && !startled) ? 1 : 0;
    if (given(wants.x) && !startled) {
        // And to have a foot where it can push the way it means to go, by as much of that as those it has down do not give it.
        const double load = was.load(); const V2 gives = load ? (1/(end-start)/load)*(now.velocity()-was.velocity()) : V2{0, 0};
        hurry = std::max(hurry, std::min(1., size(wants-gives)/(was.trusts()*GRAVITY)/SHORT));
    }
    const double rate = topples(was).rate; const V2 centre = was.offset();
    Wishes wishes = {met(was), posture(was, before, end), hurry, double(pressed), double(startled), was.slowness(), heading, wrapped(now.at.facing-was.at.facing)/(end-start),
        floats(was, before, start), gathers(was, before, start).pace, wants, (given(centre.x) ? centre : V2{0, 0})+(1/rate)*now.velocity()};
    now.gait = step_gait(was.gait, now.place(), now.velocity(), now.at.facing, now.height, start, end, wishes);
    const Gait &gait = now.gait;
    if (now.jump.given() && start < now.jump.launched_at && springing(was.gait) && !springing(gait)) {
        // Its feet are off the turf: the jump is what they gave it.
        if (gait.hops()) { now.jump.launched_at = end; now.jump.speed = gait.rise.v; now.jump.push = now.jump.went = now.jump.gave = {0, 0}; }
        else now.jump = none<Jump>();
    }
    bool tripped = false; V2 off = {NONE, NONE};
    for (Side side : {RIGHT, LEFT}) {
        const Foot &foot = was.gait.feet[side];
        if (!gait.feet[side].planted()) continue;
        tripped |= given(foot.caught);
        if (!foot.planted()) off = landed_short(here(now), side, end, rate, foot.astray);
    }
    if (tripped) {
        // Landing short of where it was to hold the body up is so much velocity still to get under (XcoM, Hof 2005).
        if (!now.sway.given()) now.sway = {{0, 0}, {0, 0}, {0, 0}};
        now.sway.off = now.sway.turns+rate*off;
        // With both legs taken from under it, the hips drop meanwhile, and that and its balance decide together whether the
        // step holds it.
        double dropping = 0;
        if (was.rises() && given(was.gait.feet[LEFT].caught) && given(was.gait.feet[RIGHT].caught))
            dropping = std::max(0., -was.gait.rise.v)/std::sqrt(GRAVITY*was.height)/((HIP_HEIGHT*was.height+was.gait.rise.z)/was.height)/LIMB_SUPPORT;
        if (imbalance(now)+dropping > 1) return fall(now, now.sway.off, end);
    } else if (now.sway.given() && given(off.x)) {
        // A step taken for the velocity a knock gave puts the feet back under it, but for what the trunk still turns and as far
        // as the leg could not go where it was needed (Hof et al. 2010).
        const V2 u = now.sway.off;
        if (any(u)) {
            const double left = std::max(0., dot(now.sway.turns+rate*off, u)/dot(u, u));
            if (imbalance(now) > 1) return fall(now, u, end);
            if (left < 1) now.sway.off = left*u;
        }
    }
    // Its hips sinking past its knees (stumbling over someone, say), or knocked down as it dips to jump, it has fallen: a foot
    // put down by then finds the knee on the turf. The way it was being turned over, if it was.
    if (gait.rises() && gait.rise.v < 0 && gait.rise.z < -THIGH*now.height) fall(now, now.sway.given() && size(now.sway.off) > .3 ? now.sway.off : now.velocity(), end);
}

}

// The heading a runner's hips have for now as it turns to run another way; not given if it does not mean to face the way it
// goes. Legs drive a body ahead, not sideways: the hips come round with its travel, as far on as the next step is to take that.
double turns_with_travel(const Player &was, const Intent &to, double heading, V2 wants)
{
    const V2 ahead = V2{to.x, to.y}-was.place(); const double facing = was.at.facing;
    if (size(was.velocity()) < 1 || !any(ahead) || std::cos(std::atan2(ahead.y, ahead.x)-heading) < .7) return NONE;
    const V2 v = was.velocity()+STEP_TIME*wants; const double turn = wrapped(heading-facing); double led = wrapped(std::atan2(v.y, v.x)-facing);
    // (Straight behind it is as far round either way.)
    if (led*turn < 0 && std::abs(led) > PI/2) led += std::copysign(TAU, turn);
    // Never away from where it means to face, nor past it.
    return facing+(turn > 0 ? std::max(0., std::min(turn, led)) : std::min(0., std::max(turn, led)));
}

// Its arms answer how far the body is off balance.
void throw_arms(const Player &was, Player &now, double start, double end)
{
    const V2 forward = heading(was.at.facing), right = rightwards(forward); const Gait &before = was.gait; Gait &gait = now.gait;
    V2 off = {0, 0}; double out = 0; const bool hops = gait.hops();
    if (was.dive.given() && was.dive.falls) { off = was.dive.direction; out = end < was.dive.landing_at; }
    else if (was.sway.given()) {
        off = was.sway.off; out = std::min(1., imbalance(was));
        const auto lost = [&](Side side) { return given(gait.feet[side].caught) || given(gait.feet[side].slip_since); };
        if ((lost(LEFT) || lost(RIGHT)) && any(off)) {
            // A leg taken from it, or sliding away, brings the arms out however little it tips, the one on the other side most
            // (Pijnappels et al. 2010).
            out = std::max(out, HOP_ARMS);
            if (lost(LEFT) != lost(RIGHT)) off = off+((lost(RIGHT) ? .5 : -.5)*size(off))*right;
        } else if (hops) {
            // Knocked in the air, its arms stay up, and answer the knock as far as it tips.
            const double far = size(off);
            off = (1-out)*forward+(out/(far ? far : 1))*off; out = was.jump.given() ? 1 : HOP_ARMS;
        }
    } else if (hops) {
        // Jumping it swings them back as it dips, then up.
        off = forward; out = was.jump.given() ? 1 : HOP_ARMS;
        if (!gait.flies() && gait.rises() && gait.rise.v <= 0 && size(was.velocity()) < 2) off = -1*off;
    } else if (any(was.awaited)) { off = -1*was.awaited; out = HOP_ARMS*std::min(1., size(was.awaited)/was.bracing()); }
    // Its own posture and speed put it off balance as a knock does.
    else { const Moment m = here(was); off = teeters(was, m); if (any(off)) out = std::min(1., size(off)/balance_limit(was, &m, off)); }

    double wanted[3] = {0, 0, 0};
    if (out && (hops || end-was.upset_at >= ARM_LATENCY*was.reaction/REACTION)) {
        // Each arm goes on the way its swing had it, against the leg on its side (one in the air is as far ahead as the other is
        // behind).
        double ahead[2];
        for (Side side : {LEFT, RIGHT}) ahead[side] = gait.feet[side].planted() ? dot(gait.feet[side].anchor-was.place(), forward) : NONE;
        const double left = given(ahead[LEFT]) ? ahead[LEFT] : given(ahead[RIGHT]) ? -ahead[RIGHT] : 0, other = given(ahead[RIGHT]) ? ahead[RIGHT] : -left;
        const double far = size(off);
        wanted[0] = out*dot(off, forward)/far; wanted[1] = out*dot(off, right)/far; wanted[2] = out*std::clamp((other-left)/(HIP*was.height), -1., 1.);
    }
    // From a jump's arms to a fall's and back in about .1 s.
    const double aloft = before.aloft+(hops-before.aloft)*std::min(1., (end-start)/.1);
    const auto some = [](const double *v) { return v[0] || v[1] || v[2]; };
    if (!some(wanted) && !some(before.thrown) && !some(before.thrown_rate)) { gait.aloft = 0; std::fill_n(gait.air, 4, NONE); return; }
    std::copy_n(before.air, 4, gait.air);
    if (was.jump.given() && !given(gait.air[0])) {
        // Steady, fresh and well within itself it holds them as it likes to.
        const double most = given(was.leap.height) ? std::sqrt(2*GRAVITY*was.leap.height) : AIR_FULL;
        jump_arms(before.style, was.luck, (given(was.balance) ? was.balance/99 : .7)*was.freshness*(1-.2*std::min(1., was.jump.speed/most)), gait.air);
    }
    double left = 0, rate = 0;
    for (int i = 0; i < 3; i++) {
        const Settling next = settle(before.thrown[i]-wanted[i], before.thrown_rate[i], end-start, LEAN_STIFFNESS);
        gait.thrown[i] = wanted[i]+next.offset; gait.thrown_rate[i] = next.rate; left += square(gait.thrown[i]); rate += square(next.rate);
    }
    if (!some(wanted) && left < 1e-6 && rate < 1e-4) for (int i = 0; i < 3; i++) gait.thrown[i] = gait.thrown_rate[i] = 0;
    gait.aloft = aloft;
}

void stride(const Player &was, Player &now, double start, double end, double heading, V2 wants)
{
    if (!now.strides() || end-start < 1e-12) return;    // nothing but rounding left
    const Dive &d = was.dive;
    if (d.given() && end > d.launched_at && start < d.ready_at()) carried_along(was, now, start, end);
    else stepped(was, now, start, end, heading, wants);
    for (Foot &foot : now.gait.feet) if (!foot.planted() && given(foot.yaw))
        // A swinging boot comes round with the body, the way that turned.
        if (const double behind = wrapped(foot.yaw-now.at.facing); std::abs(behind) > PI/2) foot.yaw = now.at.facing+std::copysign(PI/2, behind);
    if (now.dive.given() && now.dive.falls) { V3 hands[2]; hands_led(now, end, end-start, hands); now.dive.hands[LEFT] = hands[LEFT]; now.dive.hands[RIGHT] = hands[RIGHT]; }
    throw_arms(was, now, start, end);
}
