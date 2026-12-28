// Advancing the gait: one tick of walking or running, and what planted feet hold.
#include "body/gait.hpp"
#include "constants.hpp"

namespace {

// Where the centre of mass is from the body's position: the trunk carries it over its lean.
V2 carried(const Moment &m)
{
    const Gait &gait = *m.gait; const V2 tilt = gait.lean+gait.posture.lean;
    return (TRUNK_BALANCE*m.height)*(std::sin(tilt.x)*m.forward-std::sin(tilt.y+gait.chest.chest-gait.chest.hips)*m.left);
}

// The same moment with some of the gait's own numbers changed that it does not hang on: its feet, phase, posture.
Moment as(const Moment &m, const Gait &gait) { Moment now = m; now.gait = &gait; return now; }

}

// The push over g one planted foot can meet a fall along ``way`` (unit) with: the ground's force passes from under a sole
// through the centre of mass, so it slants only as far as a sole reaches past that. Below 0 it stands on the wrong side to
// help. ``out`` is how far out under its sole it presses, 0 to 1: at its edge.
double foothold(const Moment &m, Side side, V2 way, const V2 *centre, double out)
{
    const Foot &foot = m.gait->feet[side];
    if (!foot.planted()) return -FAR;
    const double along = dot(heading(given(foot.yaw) ? foot.yaw : m.facing), way);
    const double sole = m.height*FOOT*std::sqrt(square((along > 0 ? .75 : .25)*along)+square(BALL_BREADTH/2)*std::max(0., 1-along*along));
    const double reach = dot(foot.anchor-m.at-(centre ? *centre : carried(m)), way)+sole;
    // From lower hips the same feet push at a flatter angle.
    return (reach-(1-out)*sole)/(HIP*m.height+(m.gait->rises() ? m.gait->rise.z : 0.));
}
double footing(const Moment &m, V2 way, const V2 *centre) { return std::max({0., foothold(m, LEFT, way, centre), foothold(m, RIGHT, way, centre)}); }

// The hardest push back against going ``way`` this planted leg gives, over g, as it bears ``load`` body weights (body/gait.py).
double leg_gives(const Moment &m, Side side, V2 way, double load, double grip, double flatter, double strength, const V2 *given_centre)
{
    const V2 centre = given_centre ? *given_centre : carried(m);
    const double edge = foothold(m, side, way, &centre, 1), under = foothold(m, side, way, &centre, 0);
    if (std::min(grip, edge+flatter) <= 0) return 0;
    const double drop = m.gait->rises() ? -m.gait->rise.z : 0., high = HIP*m.height-drop;
    const V3 hip = m.hip(side, drop);
    const Limb leg = solve_leg(hip, gait_foot(m, side, NONE, drop).at, ANKLE*m.height+BOOT_SOLE, THIGH*m.height, SHIN*m.height, m.forward, side, m.forward, m.pelvis.y);
    const double along = dot(way, m.forward), across = dot(way, m.left);
    // The ground pushes opposite to way. Apply the eccentric allowance when that force opposes motion.
    // A perpendicular push does not brake, even when the dot product rounds away from zero.
    const double holds = strength*(dot(way, m.velocity) > 1e-9*m.speed ? STRETCHED : 1.)/GRAVITY;
    // Of each joint: how far short of the centre of mass it is, its height, and the turning it takes per metre.
    const V3 joints[3] = {hip, leg.joint, leg.end};
    double beside[3], turning[3];
    for (int i = 0; i < 3; i++) {
        beside[i] = dot(way, m.at+centre-flat(joints[i]));
        turning[i] = std::sqrt(square(along/JOINT_HOLD[2*i])+square(across/(JOINT_HOLD[2*i+1]+(i == 1 ? KNEE_LIGAMENTS : 0.))))/holds;
    }
    double most = 0;
    for (double out : SOLE_SPOTS) {
        const double reach = under+out*(edge-under), flattest = std::min(grip, reach+flatter);
        for (double steeper : SLANTS) {
            const double push = steeper*flattest;
            if (push*load <= most) break;
            double worst = 0;
            for (int i = 0; i < 3; i++) worst = std::max(worst, std::abs(beside[i]+reach*high-push*joints[i].z)*turning[i]);
            most = std::max(most, worst ? push*std::min(load, 1/worst) : push*load);
        }
    }
    return most;
}

// Where a planted foot leaves the turf: its place on it, or as far towards that as its leg still reaches.
V2 left_at(const Moment &m, Side side, double when)
{
    const double drop = m.drop(when);
    const V3 ankle = gait_foot(m, side, when, drop).at;
    const Limb leg = solve_leg(m.hip(side, drop), ankle, ANKLE*m.height+BOOT_SOLE, THIGH*m.height, SHIN*m.height, m.forward, side, m.forward, m.pelvis.y);
    return m.gait->feet[side].anchor+flat(leg.end)-flat(ankle);
}

// The gait once something stops a swinging foot or sweeps a planted one away (body/gait.py).
Gait catch_foot(const Gait &gait, const Moment &m, Side side, V2 normal, double when, const double *swept)
{
    const Foot &foot = gait.feet[side], &next = gait.feet[other(side)];
    const double rate = m.rate(side), at = BEATS[side];
    if (!foot.planted() && !rate) return gait;
    const double drop = m.drop(when); Ankle ankle = gait_foot(m, side, when, drop);
    Gait after = gait; Foot &now = after.feet[side];
    now.pitch = ankle.pitch; now.bend = ankle.bend;
    if (foot.planted()) {
        // Swept off the turf, it starts its next step.
        double land = at+std::ceil(gait.phase+.25-at);
        // Out of rhythm, it does not hurry the other leg.
        if (rate) land = std::min(land, gait.phase+rate*gait.swing);
        // The one already caught is on its way, and this one follows it.
        if (given(next.caught) && std::abs(next.land-land) < .5) land = next.land+.5;
        now.anchor = left_at(m, side, when); now.lift = gait.phase; now.land = land; now.landed = NONE;
        return after;
    }
    // Its next swing starts turned the way it is now. However often it is caught, thigh level and knee folded is as high as it goes.
    const Step step = foot_path(m, side, when, true);
    const double highest = (HIP-SHIN*std::sin(KNEE_FLEXION))*m.height-drop;
    now.anchor = step.at; now.yaw = step.yaw; now.lift = gait.phase; now.caught = std::min(step.high, highest);
    if (swept) {
        now.anchor = step.at+*swept*normal;
        ankle.at = ankle.at+raised(*swept*normal, 0);
        // It comes down again on its own beat, not together with the other leg.
        now.land = at+std::nearbyint(gait.phase+(rate ? rate*gait.swing : .25)-at);
        if (now.land < gait.phase+.25) now.land += 1;
        // The other leg, freer, goes ahead to land and this one follows it.
        if (!next.planted() && std::abs(next.land-now.land) < .25) now.land = next.land+.5;
    } else {
        const V2 off = step.at-m.landing(side, std::max(0., foot.land-gait.phase)/rate);
        if (dot(off, normal) <= 0) return gait;
        // Stopped dead, it was going to come down where it is until the leg brings it on: lifted over early in its swing, put
        // down short late in it, for want of time (Eng et al. 1994).
        now.land = std::max(foot.land, gait.phase+1e-6); now.astray = foot.astray+off; now.astray_rate = {0, 0};
    }
    // Its boot hangs otherwise as a swing starts: the ankle stays where it is.
    const Moment then = as(m, after);
    for (int i = 0; i < 3; i++) {
        const V3 by = ankle.at-gait_foot(then, side, when, drop).at;
        now.anchor = now.anchor+flat(by); now.caught = std::max(0., std::min(highest, now.caught+by.z));
    }
    return after;
}

namespace {

// An angle that swings with the stride, carried over a tick, and its rate. A limb in rhythm follows exactly. When the stride
// rephases or changes, the limb's inertia carries on its motion and it falls in with the new rhythm without a jump of speed.
Settling keep_rhythm(const Wave &wave, double phase, double beat, double now, double rate, double dt)
{
    if (!given(now)) return {wave.at(phase), wave.rate(phase)*beat};
    const double before = phase-beat*dt, swing = wave.rate(before)*beat;
    const Settling off = settle(now-wave.at(before), (given(rate) ? rate : swing)-swing, dt, LEAN_STIFFNESS);
    return {wave.at(phase)+off.offset, wave.rate(phase)*beat+off.rate};
}

bool any(const V2 (&feet)[2]) { return any(feet[LEFT]) || any(feet[RIGHT]); }
constexpr Side NOBODY = Side(-1);

struct Tick {
    const Gait &was; Gait gait; const V2 at, velocity; const double facing, height, start, end, dt; Wishes w;
    Foot feet[2]; Rise risen; double shifts = NONE;
    double phase = 0, rate = 0, speed = 0, period = 0, duty = 0, duty_before = 0, behind_limit = 0; bool springing = false, startled, stands = false, low = false;

    Tick(const Gait &was, V2 at, V2 velocity, double facing, double height, double start, double end, const Wishes &wishes)
        : was(was), gait(was), at(at), velocity(velocity), facing(facing), height(height), start(start), end(end), dt(end-start), w(wishes), risen(was.rise), startled(wishes.startled)
    { if (!given(w.heading)) w.heading = facing; }

    double behind_end(const Moment &m, Side side) const { return behind_limit+m.bend*sign(side)*CONTACT_LENGTH*HIP*height*gait.style.reach; }
    // How far behind its hip a foot is along the travel, m.
    double used(const Moment &m, Side side, const Foot &foot) const { return speed ? -dot(foot.anchor-at-m.offset(side), velocity)/speed : 0.; }
    // How far a boot is from the heading its body is turning to.
    double behind_turn(const Foot &foot) const { return given(foot.yaw) ? std::abs(wrapped(w.heading-foot.yaw)) : 0.; }
    bool planted() const { return feet[LEFT].planted() && feet[RIGHT].planted(); }
    Gait on_feet() const { Gait now = gait; now.feet[LEFT] = feet[LEFT]; now.feet[RIGHT] = feet[RIGHT]; return now; }

    // A foot in the air comes round to a new aim smoothly.
    void settle_aim()
    {
        const bool settles = given(gait.aim) && !(gait.feet[LEFT].planted() && gait.feet[RIGHT].planted());
        const Settling off = settles ? settle(wrapped(gait.aim-w.heading), gait.aim_rate, dt, SWING_CORRECTION) : Settling{0, 0};
        gait.aim = w.heading+off.offset; gait.aim_rate = off.rate;
    }

    // How fast its phase runs on, and the longest its swings may take.
    void set_pace(const Moment &m)
    {
        const bool left = gait.feet[LEFT].planted(), right = gait.feet[RIGHT].planted(), one = left != right;
        const Side down = left ? LEFT : RIGHT; const Foot &swinging = gait.feet[other(down)];
        // (Barely moving, it steps the way it means to go.)
        const V2 going = velocity+on_the_spot(speed)*STEP_TIME*(!(w.pressed && size(w.brace) > SET_FOR) && given(w.wants.x) ? w.wants : V2{0, 0}); const double far = size(going);
        const double ahead = far ? dot(going, m.forward)/far : 0., across = far ? dot(going, m.left)/far : 0.;
        // (Slower than its legs swing, a hurried body has gone less than a whole contact by the next step, and they have that
        // much less far to come.)
        const double turned = quickest_swing(ahead, across), rescue = w.slow*(turned ? turned : RESCUE_SWING[1]);
        const double quick = std::min(MAX_SWING, std::max(rescue, speed ? duty*period*speed/LEG_SPEED*std::min(1., speed/LEG_SPEED) : 0.));
        // So does one that brakes: its next foot is wanted ahead of it at once.
        double longest = MAX_SWING+std::max(w.upset, m.slowing)*(quick-MAX_SWING);
        // Turning on the spot, it steps round as fast as it steps aside.
        const double hurry = on_the_spot(speed*speed)*std::min(1., std::max(behind_turn(gait.feet[LEFT]), behind_turn(gait.feet[RIGHT]))/HIP_ROTATION);
        longest += hurry*(std::min(longest, w.slow*RESCUE_SWING[1])-longest);
        gait.swing += (longest-gait.swing)*(left && right ? 1. : 1-std::exp(-SWING_CORRECTION/2*dt));
        if (one && speed && duty >= .5 && swinging.land > gait.phase) {
            // A walker brings its next foot down, if it can, by the time the one it stands on is as far behind it as it can push from.
            const double due = std::max(dt, (behind_limit-used(m, down, gait.feet[down]))/speed);
            gait.swing = std::min(gait.swing, std::max(quick, (swinging.land-swinging.lift)/(swinging.land-gait.phase)*due));
        }
        rate = w.pace*m.rate();
        // However short its steps, a leg saving it comes through no sooner.
        if (w.upset && one && rescue) rate = std::min(rate, (swinging.land-swinging.lift)/rescue);
        if (one && duty < .5) {
            // Braking, it stays on its foot for as long as that can push it back.
            const double beats = part(BEATS[down]+m.contact(down)*duty-gait.phase);
            const double stays = stays_down(m, down, (behind_end(m, down)-used(m, down, gait.feet[down]))/speed, beats/rate);
            if (m.slowing && beats < duty) rate = beats/std::max(dt, stays);
        }
        if (dt <= .25) {
            rate = landing_rate(m, rate, dt);
            // However it is hurried, no leg comes through faster than legs can.
            for (Side side : {LEFT, RIGHT}) if (const Foot &foot = gait.feet[side]; !foot.planted() && quick) {
                double least = quick;
                if ((w.pressed || (w.upset && !m.time.running)) && speed) {
                    // (Sent further than a stride takes it by a knock, it has that much more to come. A runner's own braking does not.)
                    const double s = smooth((gait.phase-foot.lift)/(foot.land-foot.lift));
                    least = std::max(quick, size(flat(foot_point(m, side))-m.landing(side, 0))/std::max(.2, 1-s)/LEG_SPEED);
                }
                rate = std::min(rate, std::max(speed ? 1/period : 0., (foot.land-foot.lift)/least));
            }
        }
        // With both feet down it stays as it stands until it knows. So it does while it dips to spring off them, and as it drives off both.
        springing = gait.hops() && !gait.flies() && !m.time.running;
        startled = (startled || (springing && (speed <= WALKS_IN || gait.rise.force > 1))) && left && right;
        phase = gait.phase+(startled ? 0. : rate*dt);
    }

    // The push it means to give shapes its next steps, as soon as a step can change.
    void plan_push(const Moment &m)
    {
        if (!given(w.wants.x)) return;
        // (Standing on both feet it has no leg on its way to turn aside.)
        const bool swings = !(gait.feet[LEFT].planted() && gait.feet[RIGHT].planted()); const V2 now = m.push, goal = (1/GRAVITY)*w.wants;
        const Settling x = swings ? settle(now.x-goal.x, gait.means_rate.x, dt, SWING_CORRECTION) : Settling{0, 0};
        const Settling y = swings ? settle(now.y-goal.y, gait.means_rate.y, dt, SWING_CORRECTION) : Settling{0, 0};
        gait.means = {goal.x+x.offset, goal.y+y.offset}; gait.means_rate = {x.rate, y.rate};
    }

    // Bring the feet in the air on, and put down those whose phase has come.
    void land_feet(const Moment &m)
    {
        for (Side side : {LEFT, RIGHT}) {
            Foot &foot = gait.feet[side]; feet[side] = foot;
            if (::any(foot.astray) || ::any(foot.astray_rate)) {
                const Settling x = settle(foot.astray.x, foot.astray_rate.x, dt, SWING_CORRECTION), y = settle(foot.astray.y, foot.astray_rate.y, dt, SWING_CORRECTION);
                foot.astray = {x.offset, y.offset}; foot.astray_rate = {x.rate, y.rate};
            }
            if (!foot.planted() && (given(foot.caught) || gait.hops())) {
                // Held up by what stopped it, or left behind in a long flight, it comes along once its leg is straight.
                const Step step = foot_path(m, side, end, false); const double drop = m.drop(end);
                move_foot(gait, side, (given(foot.caught) ? within_reach(m, side, step.at, drop+step.high) : hung(m, side, step.at, step.high, end, drop))-step.at);
            }
            Foot &now = feet[side] = foot;
            if (foot.planted() || phase < foot.land) continue;
            if (gait.rises() && ((springing && speed > WALKS_IN) || !meets_turf(m, side))) {
                // A body still too high for its leg comes down first, and one springing off the other foot has no use for this one yet.
                const double late = phase+rate*dt/2-foot.land;
                now.lift += late; now.land += late;
            } else {
                // It met the turf when its phase came round, part way through the tick. A jump's stride stops at its landing beat to
                // wait for the turf: then nothing says when it met it, and it has as the tick ends.
                const double late = rate ? (phase-foot.land)/rate : 0.;
                now = grounded(touchdown(m.to(at-late*velocity), side, end-late, 0), facing+turn_ahead(gait, side, facing));
                now.landed = end-late;
            }
        }
    }
    static Foot grounded(V2 anchor, double yaw) { return {anchor, NONE, NONE, yaw, NONE, NONE, NONE, NONE, NONE, {}, {}, {}, NONE, {NONE, NONE}, NONE, 0}; }

    // Pressed by another body, a player keeps down the foot that holds it up, whatever its rhythm or stance, until the other
    // holds as well or the body has come over it.
    bool holding(const Moment &m, Side side) const
    {
        const double much = size(w.brace);
        if (!w.pressed || much <= SET_FOR) return false;
        const Gait now = on_feet(); const Moment n = as(m, now); const V2 way = (-1/much)*w.brace;
        return foothold(n, side, way) > std::max(0., foothold(n, other(side), way));
    }

    // Whether a foot that has stepped stands where it would be set down again: one set back to push from there does, and is not taken up.
    bool drives(const Moment &m, Side side) const { return given(feet[side].landed) && size(feet[side].anchor-touchdown(m, side, end, 0)) < SOLE_STEP*height; }

    // The planted foot furthest from where its player means it to stand now, one at least half a boot from there, if any.
    Side misplaced(const Moment &m) const
    {
        if (!any(w.posture.feet) || !planted()) return NOBODY;
        // (A stance as it means it, but not quite under it, it only leans over; shifting its weight to lift a foot does not change where that goes.)
        Gait meant = gait; meant.posture = w.posture;
        const Moment n(meant, at, {0, 0}, facing, height);
        V2 off[2]; bool holds[2];
        for (Side side : {LEFT, RIGHT}) { off[side] = feet[side].anchor-touchdown(n, side, end, 0); holds[side] = holding(m, side); }
        if (size(off[LEFT]-off[RIGHT])/2 <= SOLE_STEP*height) return NOBODY;
        const bool shifts[2] = {gait.shifts == LEFT, gait.shifts == RIGHT};
        const bool right = holds[LEFT] != holds[RIGHT] ? holds[LEFT] : shifts[LEFT] != shifts[RIGHT] ? shifts[RIGHT] : size(off[RIGHT]) > size(off[LEFT]);
        const Side side = right ? RIGHT : LEFT;
        return holds[side] ? NOBODY : side;
    }

    // That foot leaving the turf now, to land at its next beat more than ``late`` of a stride on.
    void lift(Side side, double late = 0)
    {
        const double beat = BEATS[side]; Foot foot = grounded(feet[side].anchor, feet[side].yaw);
        foot.lift = phase; foot.land = beat+std::ceil(phase+std::max(late, 1e-9)-beat);
        feet[side] = foot;
    }
    void restart(Side side) { phase = BEATS[side]+duty+std::floor(phase-BEATS[side]-duty); lift(side); }      // the rhythm starts from this step

    // A body moving past both its planted feet steps off with one.
    void start_off(const Moment &m)
    {
        stands = stays(m);
        // A runner whose hips are too low pushes for as long as its leg reaches, whatever its rhythm.
        low = duty < .5 && given(rising_speed(m));
        const double back[2] = {used(m, LEFT, feet[LEFT]), used(m, RIGHT, feet[RIGHT])};
        // With both feet under it, it pushes off both.
        if (!speed || startled || stands || !planted() || back[LEFT] <= 0 || back[RIGHT] <= 0 || (low && std::max(back[LEFT], back[RIGHT]) < behind_limit)) return;
        // Gait initiation: it steps off with the foot whose turn comes first; the rhythm starts there. Going sideways that is the
        // lead foot: closing the other would trip it. (Pressed or knocked, it goes where that takes it.)
        const V2 going = velocity+gait.swing*(!w.pressed && given(w.wants.x) ? w.wants : V2{0, 0});
        const double ahead = dot(going, m.forward), across = dot(going, m.left);
        Side side = misplaced(m);
        if (side == NOBODY) {
            // A foot the body has all but left behind goes before one just landed, and one that holds off a push last.
            const double spent[2] = {std::max(behind_limit, back[LEFT]), std::max(behind_limit, back[RIGHT])};
            const double landed[2] = {given(feet[LEFT].landed) ? feet[LEFT].landed : 0., given(feet[RIGHT].landed) ? feet[RIGHT].landed : 0.};
            const bool sideways = std::abs(across) > std::abs(ahead);
            const bool right = spent[LEFT] != spent[RIGHT] ? spent[RIGHT] > spent[LEFT] : sideways ? across <= 0 : landed[LEFT] != landed[RIGHT] ? landed[RIGHT] < landed[LEFT]
                             : part(.5+duty-phase) < part(duty-phase);
            side = right ? RIGHT : LEFT;
        }
        if (back[side] < behind_limit && drives(m, side)) return;
        restart(side);
    }

    // Whether a runner pushing off this foot rises into a flight: at least half as fast as would carry it until the other lands.
    bool leaps(Side side) const { return !gait.rises() || gait.rise.v > GRAVITY/4*std::max(0., feet[other(side)].land-phase)/rate; }

    // Lift the feet whose stance ends, by the rhythm or because the leg reaches no further.
    void lift_feet(const Moment &m)
    {
        for (Side side : {LEFT, RIGHT}) {
            const Foot &next = feet[other(side)]; const double beat = BEATS[side];
            if (!feet[side].planted() || !speed || stands) continue;
            // Walking (a foot down for over half the stride) never leaves the ground with both feet on its own rhythm; running has a flight phase.
            // (Braking, its phase is timed to end the stance on this very tick: a hair short of that, by rounding, it has ended.)
            const double contact = m.contact(side), behind = used(m, side, feet[side]), hair = 1e-12;
            if (!startled && std::floor(gait.phase-beat-contact*duty_before) < std::floor(phase-beat-contact*duty+hair) && (duty < .5 || next.planted())
                && !(duty >= .5 && holding(m, side)) && !low) lift(side);
            // How far behind along the travel: a curve's feet land wide of the body, and that sideways offset is not contact used
            // up. A walker's last foot stays down: it settles onto that leg. So does a runner's that is not rising into a flight:
            // without it the body would only drop.
            else if (!startled && behind > 0 && (next.planted() || (m.time.running && leaps(side)))
                     && ((behind > behind_end(m, side) && !(next.planted() && drives(m, side))) || overextended(m, side))) {
                // The body outran the stride (a start, turn or speed-up): the rhythm restarts from this step, as a person's does.
                if (next.planted()) restart(side); else lift(side, (1-duty)/2);
            }
        }
    }

    // A planted foot the hip can no longer reach behind it without extending past its range pushes off (toe-off).
    bool overextended(const Moment &m, Side side) const
    {
        const Foot &foot = feet[side]; const bool alone = !feet[other(side)].planted();
        double drop = -gait.rise.z;
        if (!gait.rises()) { const Gait now = on_feet(); drop = as(m, now).drop(end); }
        V3 hip = m.hip(side, drop); const Boot boot(foot.anchor, given(foot.yaw) ? foot.yaw : facing, height); const Reach reach(boot, flat(hip), m.leg);
        const double upper = THIGH*height, lower = SHIN*height, most = reach.limit();
        // Toe-off: a foot stays down while, rolled as far onto its ball as the ankle allows, the leg can keep it with the thigh
        // extended no further than this speed's push-off. Once the other foot bears weight the push-off is over: the foot rolls
        // through pre-swing until its rhythm lifts it, bounded only by the hip's range.
        const double limit = alone ? toe_off_thigh(speed)*behind_end(m, side)/behind_limit : -HIP_FLEXION[0];
        bool holds = false;
        // (Rolled furthest it holds the most as a rule: that one first.)
        for (int i = 8; i >= 0 && !holds; i--) {
            const V3 knee = solve_limb(hip, boot.ankle(most*i/8), raised(m.forward, 0), upper, lower, KNEE_FLEXION).joint;
            holds = -hip_angles(hip, knee, m.forward, side, m.pelvis.y).flexion <= limit;
        }
        if (!holds) return true;
        // Alone on the turf, a foot leaves once the leg, rolled onto the ball (a runner's still bent at push-off, a walker's out
        // straight), no longer reaches it from where the body's rise carries the hip. A curve's outside foot, set wide of its hip,
        // runs out sooner. Only a runner's body rising into a flight leaves it: a walker settles onto that leg.
        const double running = m.time.running;
        if (alone && running && leaps(side)
            && Reach(boot, flat(hip), upper+lower+running*(m.leg-upper-lower)).top() < hip.z-1e-9) return true;
        // Sideways too: a foot the leg can no longer reach in a hard turn or shuffle leaves the turf rather than being dragged
        // along it, but a walker settles onto the one leg that holds the body.
        if (alone && !running) return false;
        // It is over by the next tick.
        hip = hip+raised(dt*velocity, 0);
        const double pitch = Reach(boot, flat(hip), m.leg).pitch(hip.z); const V3 ankle = boot.ankle(foot.heel ? std::min(pitch, foot.heel) : pitch);
        const Limb leg = solve_leg(hip, ankle, ANKLE*height+BOOT_SOLE, upper, lower, m.forward, side, knee_way(m.forward, boot.toe), m.pelvis.y);
        return size(leg.end-ankle) > 1e-3;
    }

    // Leave the turf with the feet a jump has used up.
    void spring_off(const Moment &m)
    {
        if (!springing || !given(risen.z)) return;
        const Gait now = on_feet(); const Moment n = as(m, now);
        bool spent[2] = {false, false};
        for (Side side : {LEFT, RIGHT}) spent[side] = feet[side].planted() && gait.rise.z > leg_room(n, side)-.005;
        if (planted() && speed > WALKS_IN) {
            const Side side = used(m, RIGHT, feet[RIGHT]) > used(m, LEFT, feet[LEFT]) ? RIGHT : LEFT;
            if (spent[side]) lift(side);
        } else if (risen.v >= gait.hop.speed-1e-6 || (risen.v > gait.hop.speed/2 && (spent[LEFT] || spent[RIGHT])))
            // Sprung off, it leaves the turf with every foot.
            for (Side side : {LEFT, RIGHT}) if (feet[side].planted()) lift(side);
    }

    // Step round, one foot at a time, to a heading its hips would be turned too far to with a planted boot (past half that,
    // standing): the one further behind, or on the side it turns to.
    void turn_round()
    {
        if (!planted()) return;
        const double toward = PI/36, inner = wrapped(w.heading-facing) > 0 ? 1. : 0.;
        const double left = behind_turn(feet[LEFT])+toward*inner, right = behind_turn(feet[RIGHT])+toward*(1-inner);
        const Side side = right > left ? RIGHT : LEFT;
        if (behind_turn(feet[side]) > HIP_ROTATION*(1-on_the_spot(speed)/2)) lift(side);
    }

    // Standing, set a foot where its player means it to be, or where another body's push will be met from.
    void step_into_place(const Moment &m)
    {
        if (startled || speed >= 1) return;
        Side step = misplaced(m);
        // (Its own push it steps for only if the feet it stands on cannot give it.)
        V2 push = w.brace;
        if (given(gait.means.x) && size(gait.means) > size(push) && !gives(m, gait.means)) push = gait.means;
        if (step == NOBODY && size(push) > SET_FOR && planted()) {
            Gait braced = gait; braced.brace = w.brace;
            const Moment n(braced, at, velocity, facing, height);
            double nearer[2]; bool holds[2];
            for (Side side : {LEFT, RIGHT}) { nearer[side] = -dot(n.landing(side, 0)-feet[side].anchor, push)/size(push); holds[side] = holding(m, side); }
            const Side side = (holds[LEFT] != holds[RIGHT] ? holds[LEFT] : nearer[RIGHT] > nearer[LEFT]) ? RIGHT : LEFT;
            if (nearer[side] > SOLE_STEP*height && !holds[side]) step = side;
        }
        if (step == NOBODY) return;
        if (w.upset < 1 && !over(m, other(step))) shifts = step;
        else lift(step);
    }

    // Whether the feet it stands on can give that push.
    bool gives(const Moment &m, V2 push) const
    {
        const double much = given(push.x) ? size(push) : 0.;
        if (!much) return true;
        const Gait now = on_feet();
        return footing(as(m, now), (-1/much)*push) >= much;
    }

    // Whether it stands on both feet and its speed does not carry it off them (XcoM), slow as it is or slowing as hard as it means to.
    bool stays(const Moment &m) const
    {
        if (!given(w.moves_to.x) || w.pressed || !speed || !planted()) return false;
        // (On a foot further back than a stride leaves it, its legs only slide apart; one out to its side holds.)
        for (Side side : {LEFT, RIGHT}) if (dot(at-feet[side].anchor, m.forward) > behind_end(m, side) && !drives(m, side)) return false;
        if (speed >= WALKS_IN && !(given(w.wants.x) && dot(velocity, w.wants) < 0 && gives(m, gait.means))) return false;
        const Gait now = on_feet();
        return footing(as(m, now), (1/speed)*velocity, &w.moves_to) > 0;
    }

    // Whether what carries it on takes it over that planted foot, to stand on it alone.
    bool over(const Moment &m, Side side) const
    {
        const V2 aside = feet[other(side)].anchor-feet[side].anchor; const double wide = size(aside);
        if (!given(w.moves_to.x) || !wide) return true;
        const Gait now = on_feet();
        return foothold(as(m, now), side, (1/wide)*aside, &w.moves_to) >= 0;
    }

    // Lean, chest, pelvis and posture follow; the new gait.
    Gait settle_trunk(const Moment &m)
    {
        Gait n = gait;
        n.phase = phase; n.feet[LEFT] = feet[LEFT]; n.feet[RIGHT] = feet[RIGHT]; n.velocity = velocity; n.shifts = shifts;
        for (int i = 0; i < 3; i++) n.thrown[i] = n.thrown_rate[i] = 0;
        n.aloft = 0;
        for (double &v : n.air) v = NONE;
        // The trunk lines up with the push of the ground, whose sideways part went with how hard the feet pressed on it
        // (movement.step_player_si); in the air there is no push to line up with.
        const double load = given(risen.z) ? risen.force : 1.; V2 target = gait.lean;
        if (load) {
            const V2 gains = (1/dt/load)*(velocity-gait.velocity);
            target = bounded_lean({std::atan2(dot(gains, m.forward), GRAVITY)+m.time.running*RUNNING_LEAN, -std::atan2(dot(gains, m.left), GRAVITY)});
        }
        auto follow = [&](double &now, double &rate, double goal, double how) { const Settling off = settle(now-goal, rate, dt, how); now = goal+off.offset; rate = off.rate; };
        follow(n.lean.x, n.lean_rate.x, target.x, LEAN_STIFFNESS); follow(n.lean.y, n.lean_rate.y, target.y, LEAN_STIFFNESS);
        follow(n.chest.hips, n.chest.hips_rate, load ? target.y : n.chest.hips, 2.146/LEAN_TIME);
        follow(n.chest.chest, n.chest.chest_rate, load ? target.y : n.chest.chest, 2.146/CHEST_TIME);
        // Its feet go to meet another body's push no sooner than its trunk does.
        follow(n.brace.x, n.brace_rate.x, w.brace.x, LEAN_STIFFNESS); follow(n.brace.y, n.brace_rate.y, w.brace.y, LEAN_STIFFNESS);
        double *held = &n.posture.lean.x, *changes = &n.posture_rate.lean.x; const double *wish = &w.posture.lean.x;
        for (int i = 0; i < 7; i++) if (held[i] || changes[i] || wish[i]) follow(held[i], changes[i], wish[i], LEAN_STIFFNESS);
        // Its trunk leads a turn no further than to where that ends.
        const double most = std::abs(wrapped(w.heading-facing))/TRUNK_LEAD;
        follow(n.spin, n.spin_rate, std::max(-most, std::min(most, w.turning)), LEAN_STIFFNESS);
        // The pelvis keeps the rhythm too, but has inertia.
        const double beat = speed ? 1/period : 0.;
        const Settling turn = keep_rhythm(m.turn, phase, beat, gait.pelvis.x, gait.pelvis_rate.x, dt), tilt = keep_rhythm(m.tilt, phase, beat, gait.pelvis.y, gait.pelvis_rate.y, dt);
        n.pelvis = {turn.offset, tilt.offset}; n.pelvis_rate = {turn.rate, tilt.rate};
        // A jump is remembered until it lands.
        if (gait.hops() && gait.rises()) {
            const bool flying = n.airborne();
            if (gait.flies() ? !flying : flying && gait.rise.v <= .1) n.hop = {NONE, NONE, NONE};
            else if (flying && !gait.flies()) n.hop.since = end;
        }
        return n;
    }

    // A foot leaves or meets the turf at the pitch it had, and the body's height comes with the legs' push.
    void keep_pitch(Gait &n)
    {
        bool changes = false;
        for (Side side : {LEFT, RIGHT}) changes = changes || was.feet[side].planted() != feet[side].planted();
        if (changes) {
            const Moment before(was, at-dt*velocity, was.velocity, facing, height); const double drop = before.drop(start);
            for (Side side : {LEFT, RIGHT}) {
                if (was.feet[side].planted() == feet[side].planted()) continue;
                const Side next = other(side); const Ankle ankle = gait_foot(before, side, start, drop);
                Foot &foot = n.feet[side] = feet[side];
                foot.pitch = ankle.pitch; foot.bend = ankle.bend;
                // One the body has left out of reach has come along with its leg.
                if (!foot.planted()) foot.anchor = left_at(before, side, start);
                // A foot that was about to push off, left to stand alone, rolls flat again.
                if (!foot.planted() && feet[next].planted() && pre_swing(before, next, start)) {
                    n.feet[next] = feet[next]; n.feet[next].pitch = gait_foot(before, next, start, drop).pitch; n.feet[next].eased = end;
                }
            }
        }
        if (!given(risen.z)) return;
        // Another leg now sets the height to aim for: that is a new aim, not a movement of the old one to be followed at its speed.
        for (Side side : {LEFT, RIGHT}) if (gait.feet[side].planted() != feet[side].planted()) risen.aim = NONE;
        n.rise = step_rise(Moment(n, at, velocity, facing, height), risen, end, dt, w.floats);
    }

    // Its aim changes as a jump begins, and as the other foot leaves or meets the turf: a swinging foot is still where it was.
    void keep_place(Gait &n, const Moment &m)
    {
        const bool jumps = n.jumping() && !was.jumping();
        for (Side side : {LEFT, RIGHT}) {
            const Side next = other(side);
            if (was.feet[side].planted() || n.feet[side].planted() || !(jumps || was.feet[next].planted() != n.feet[next].planted())) continue;
            Gait before = n;
            if (jumps) before.hop = {NONE, NONE, NONE};
            before.feet[next] = was.feet[next];
            const V2 by = foot_path(as(m, before), side, end, true).at-foot_path(m, side, end, true).at;
            move_foot(n, side, by);
        }
    }

    // The arms keep the rhythm, within the range of shoulder and elbow.
    void swing_arms(Gait &n)
    {
        Wave waves[4];
        arm_waves(n, height, waves);
        for (int i = 0; i < 4; i++) {
            const Settling arm = keep_rhythm(waves[i], phase, speed ? 1/period : 0., gait.arms.at[i], gait.arm_rate.at[i], dt);
            n.arms.at[i] = i < 2 ? std::clamp(arm.offset, SHOULDER_FLEXION[0], SHOULDER_FLEXION[1]) : std::clamp(arm.offset, 0., ELBOW_FLEXION);
            n.arm_rate.at[i] = arm.rate;
        }
    }

    Gait run()
    {
        settle_aim();
        // A foot's stance ends where the phase passes the duty factor, which a speeding-up body shortens as it goes: each end of the tick has its own.
        duty_before = timing(size(gait.velocity), height, gait.style).duty;
        gait.style = heading_style(gait.style, velocity, facing);
        {
            const Moment m(gait, at, velocity, facing, height);
            speed = m.speed; period = m.time.period; duty = m.time.duty; behind_limit = CONTACT_LENGTH*HIP*height*gait.style.reach*(1-m.share);
            set_pace(m);
            // Over a long prediction the history is unknown: use the steady gait.
            if (dt > .25) {
                Gait steady = steady_gait(at, velocity, facing, height, phase, end, gait.style);
                steady.posture = w.posture;
                return steady;
            }
            plan_push(m);
        }
        // Where the body's own vertical motion has carried the hips by now.
        if (given(risen.z)) gait.rise.z += risen.v*dt;
        const Moment m(gait, at, velocity, facing, height);
        land_feet(m);
        start_off(m);
        lift_feet(m);
        spring_off(m);
        turn_round();
        step_into_place(m);
        Gait n = settle_trunk(m);
        keep_pitch(n);
        const Moment now(n, at, velocity, facing, height);
        keep_place(n, now);
        hold_heels(n, now, end, dt);
        swing_arms(n);
        return n;
    }
};

}

Gait step_gait(const Gait &gait, V2 at, V2 velocity, double facing, double height, double start, double end, Wishes wishes)
{
    return Tick(gait, at, velocity, facing, height, start, end, wishes).run();
}
