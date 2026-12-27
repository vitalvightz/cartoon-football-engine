// How the body rises and drops through a step.
#include "body/gait.hpp"
#include "constants.hpp"

double Moment::drop(double when) const { return gait->rises() ? -gait->rise.z : stance_drop(when); }

// Where a foot landing in ``remaining`` seconds meets the turf: its landing
// point, or as far towards it as the leg then reaches from the hip (a
// runner's body is in flight and cannot drop to meet a far landing).
V2 touchdown(const Moment &m, Side side, double when, double remaining)
{
    double drop = m.drop(when);
    if (!remaining) return within_reach(m, side, m.landing(side, 0), drop);
    const Moment then = m.to(m.at+remaining*m.velocity);
    if (m.gait->rises() && m.gait->airborne()) drop -= m.gait->rise.v*remaining-GRAVITY*remaining*remaining/2;
    // Its push carries a runner to the height it lands at.
    else if (m.time.running) drop += m.time.running*(m.running_level()-drop);
    return within_reach(then, side, then.landing(side, 0), drop);
}

// The turf point under an ankle, its boot's heading, and how high it is.
Step foot_path(const Moment &m, Side side, double when, bool reachable)
{
    const Gait &gait = *m.gait; const Foot &foot = gait.feet[side];
    const double yaw = foot_yaw(gait, side, m.facing);
    if (foot.planted()) return {foot.anchor, yaw, 0};
    V3 at = foot_point(m, side);
    const double s = (gait.phase-foot.lift)/(foot.land-foot.lift);
    V2 on = flat(at); double high = at.z;
    if (reachable && s > .5 && !gait.jumping()) {
        // Over the second half of the swing the foot heads for where it will
        // meet the turf (touchdown), which the body may not let it reach as
        // far as planned, so it lands where it was going.
        const double rate = m.rate(side), left = rate ? std::max(0., foot.land-gait.phase)/rate : 0.;
        const Moment then = m.to(m.at+left*m.velocity);
        // (How far it has been thrown off is on top of that, as in foot_point.)
        const V2 plan = then.own_side(then.landing(side, 0)-foot.astray, side, m.midline)+foot.astray;
        on = on+smooth((s-.5)/.5)*(touchdown(m, side, when, left)-plan);
    }
    double since, left;
    // Over something they come up as high as it takes, in a jump as far under the hips.
    if (!given(foot.caught) && hop_times(m, when, since, left))
        high += std::max(0., (gait.hop.high ? gait.hop.high : gait.rise.z+JUMP_TUCK*m.height)-high)*hop_share(since, left);
    return {on, yaw, high};
}

// How far running lowers the pelvis below its height at mid-flight: Morin et al. (2005), ballistic in the air, a half-sine force in stance.
double bounce(const Moment &m)
{
    const double contact = m.time.duty*m.time.period, flight = m.time.period/2-contact, g = GRAVITY;
    if (!m.speed || flight <= 0) return 0;
    double since = std::min(part(m.gait->phase-BEATS[LEFT]), part(m.gait->phase-BEATS[RIGHT]))*m.time.period;
    if (since < contact) {
        const double w = PI/contact, peak = g*PI/2*(flight/contact+1);
        return g*flight*flight/8+g*flight/2*since-peak/w*(since-std::sin(w*since)/w)+g*since*since/2;
    }
    since -= contact+flight/2;
    return g*since*since/2;
}

namespace {

// How low a pelvis stays for a smooth weight transfer between walking legs: the
// loading response holds it down after a landing, and it eases down before one.
double walking_transfer(const Moment &m, double when)
{
    const Gait &gait = *m.gait; const double period = m.time.period;
    double least = 0;
    for (Side side : {LEFT, RIGHT}) {
        const Foot &foot = gait.feet[side];
        double ahead = 0, weight = 0, land = gait.phase;
        if (!foot.planted()) {
            weight = smooth(((gait.phase-foot.lift)/(foot.land-foot.lift)-DESCENT)/(1-DESCENT));
            if (!weight) continue;
            ahead = (foot.land-gait.phase)*period; land = foot.land;
        } else if (given(when) && given(foot.landed)) {
            // Only a landing the gait saw loads the leg.
            weight = 1-smooth((when-foot.landed)/(LOADING_RESPONSE*period));
            if (weight) { ahead = foot.landed-when; land += ahead/period; }
        }
        // The hip where the body is when this foot meets the turf, and the pelvis then, lagging a rephased stride as it does now.
        const Moment then = m.to(m.at+ahead*m.velocity);
        const V2 pelvis = m.pelvis+V2{m.turn.at(land)-m.turn.at(gait.phase), m.tilt.at(land)-m.tilt.at(gait.phase)};
        const Boot boot(foot.planted() ? foot.anchor : then.landing(side, 0), given(foot.yaw) ? foot.yaw : m.facing, m.height);
        const double standing = HIP*m.height+BOOT_SOLE;
        const double need = standing+m.hip_rise(side, pelvis)-Reach(boot, then.hip(side, pelvis), m.leg).top();
        if (foot.planted()) {
            // The loading response eases into the leg's own reach, not past it.
            const double now = m.stands(side)-Reach(boot, m.hip(side, m.pelvis), m.leg).top();
            least = std::max(least, now+weight*std::max(0., need-now));
        } else least = std::max(least, weight*need);
    }
    return least;
}

// From the hip to where a running foot lands and pushes off.
void contact_travel(const Moment &m, V2 &land, V2 &leave)
{
    const V2 unit = (1/m.speed)*m.velocity; const double reach = m.gait->style.reach;
    // Steps shorten moving sideways or backwards, but a braking or cutting body
    // still sinks as far as for its full contact. A foot lifts once the hip
    // extends past its range behind it, so it never pushes off further back; by
    // then the boot has rolled onto its ball and carried the ankle forward over it.
    const double contact = CONTACT_LENGTH*HIP*m.height*(reach+m.slowing*(1-reach)), rolled = Boot({0, 0}, 0, m.height).ankle(-HEEL_RISE).x;
    const double behind = std::min(contact*(1-m.share), push_off_behind(m.speed, m.height, m.leg)+rolled);
    // Braking feet reach ahead and a curve's stay outside it all through the contact.
    land = (contact*m.share)*unit+m.shift;
    leave = m.shift-(dot(m.shift, unit)+behind)*unit;
}

}

// Pelvis drop low enough to land where the gait puts a foot ahead of the hip and to push off where it leaves it behind.
double Moment::running_level() const
{
    if (given(level)) return level;
    level = 0;
    if (!speed) return level;
    V2 reach[2];
    contact_travel(*this, reach[0], reach[1]);
    const double lean = time.running*gait->lean.y;
    for (Side side : {LEFT, RIGHT}) for (int end : {0, 1}) {
        // Touchdown, then push-off a duty factor of the stride later.
        const double phase = BEATS[side]+end*time.duty;
        const V2 pelvis = {turn.at(phase), tilt.at(phase)+lean};
        const Boot boot(own_side(at+offset(side)+reach[end], side, midline), facing, height);
        level = std::max(level, HIP*height+BOOT_SOLE+hip_rise(side, pelvis)-Reach(boot, hip(side, pelvis), leg).top());
    }
    return level = std::min(LOWEST_HIPS*height, level);
}

// The fastest a runner whose hips are too low can go and still bring them up over its next step (body/rise.py).
double rising_speed(const Moment &m)
{
    if (!m.gait->rises() || m.gait->hops() || !m.speed) return NONE;
    double step = m.time.period/2, contact = m.time.duty*m.time.period;
    if (contact >= step) return NONE;
    // Every step the hips also dip a little as the leg takes the landing.
    const double low = -m.gait->rise.z-m.running_level()-GRAVITY*(step-contact)/2*contact/2;
    if (low <= 0) return NONE;
    for (double speed = m.speed; speed > 0; speed -= .1) {
        const Timing t = timing(speed, m.height, m.gait->style);
        step = t.period/2; contact = t.duty*t.period;
        // A contact's force is near a half sine: its peak is pi/2 of its mean.
        if (contact >= step || PI/2*step/contact*(1+2*low/(GRAVITY*step*step)) <= LEG_FORCE) return speed < m.speed ? speed : NONE;
    }
    return NONE;
}

namespace {

// Leg force per mass now that carries the pelvis from (z, v) to (z1, v1) in ``left`` seconds, ``elapsed`` into the contact (at any
// height if z1 is NaN): a half sine, and a second one that skews it early or late to end at the wanted height (body/rise.py).
double push_off_force(double z, double v, double elapsed, double left, double z1, double v1)
{
    const double contact = elapsed+left, s = elapsed/contact;
    const double gain = (v1-v+GRAVITY*left)/contact, lift = given(z1) ? (z1-z-v*left+GRAVITY*left*left/2)/(contact*contact) : 0.;
    const double c1 = std::cos(PI*s), s1 = std::sin(PI*s), c2 = std::cos(TAU*s), s2 = std::sin(TAU*s);
    // Remaining impulse of each sine, and the height it still gives.
    const double a0 = (1+c1)/PI, b0 = (c2-1)/TAU, a1 = (1-s)*c1/PI+s1/(PI*PI), b1 = (1-s)*c2/TAU+s2/(4*PI*PI);
    // Late in the contact only the push-off speed can still be set.
    const double skew = s < .7 && given(z1) ? (a0*lift-a1*gain)/(a0*b1-a1*b0)*(1-smooth((s-.4)/.3)) : 0.;
    return (gain-b0*skew)/a0*s1+skew*s2;
}

// How far behind its hip a planted foot is along the travel.
double behind(const Moment &m, Side side) { return -dot(m.gait->feet[side].anchor-m.at-m.offset(side), m.velocity)/m.speed; }

}

// Seconds until the foot a runner stands on leaves the turf.
double stance_left(const Moment &m)
{
    const bool left = m.gait->feet[LEFT].planted(), right = m.gait->feet[RIGHT].planted();
    if (left == right || !m.speed || !m.time.running) return NONE;
    const Side side = left ? LEFT : RIGHT;
    const double contact = CONTACT_LENGTH*HIP*m.height*m.gait->style.reach, share = m.contact(side);
    return std::max(0., std::min((contact*(share-m.share)-behind(m, side))/m.speed, part(BEATS[side]+share*m.time.duty-m.gait->phase)*m.time.period));
}

// Seconds a runner's foot is still down: by its rhythm, or under a body that
// slows for as long as some of its sole is where it can push the way it means
// to, and never longer than its leg has ``reach`` for.
double stays_down(const Moment &m, Side side, double reach, double rhythm)
{
    const double much = size(m.push);
    if (!m.slowing || !much) return std::min(reach, rhythm);
    const Foot &foot = m.gait->feet[side]; const V2 way = (-1/much)*m.push, toe = heading(given(foot.yaw) ? foot.yaw : m.facing);
    const double room = dot(foot.anchor-m.at-m.offset(side), way)+.75*FOOT*m.height*std::abs(dot(toe, way)), closing = dot(m.velocity, way);
    const double pushes = closing > 0 ? std::min(reach, std::max(0., room)/closing) : reach;
    return std::min(reach, rhythm+m.slowing*(pushes-rhythm));
}

// The highest pelvis (as Gait.rise) that planted leg holds up, on its toes.
double leg_room(const Moment &m, Side side)
{
    const Foot &foot = m.gait->feet[side];
    return Reach(Boot(foot.anchor, given(foot.yaw) ? foot.yaw : m.facing, m.height), m.hip(side, m.pelvis), full_leg(m.height)).top()-m.stands(side);
}

namespace {

// A walker's legs take up a change of the height they aim for; hopping, it dips and then drives.
double walking_force(const Moment &m, Rise rise, double aim, double dt)
{
    const Gait &gait = *m.gait; const double z = rise.z, v = rise.v;
    const double rate = given(rise.aim) ? std::clamp((aim-rise.aim)/dt, -VAULT_SPEED, VAULT_SPEED) : v;
    const Moment next = m.to(m.at+dt*m.velocity);
    double push = GRAVITY+VAULT_RATE*(VAULT_RATE*(aim-z)+2*(rate-v)), room[2] = {FAR, FAR};
    for (Side side : {LEFT, RIGHT}) if (gait.feet[side].planted()) {
        // A walker does not push itself off the ground: gravity can still stop its rise
        // before a leg it stands on, which its travel may be leaving behind, is straight.
        room[side] = leg_room(m, side);
        const double left = leg_room(next, side)-z, closing = std::min(0., left-(room[side]-z))/dt;
        push = std::min(push, GRAVITY+(closing+std::sqrt(2*GRAVITY*std::max(0., left))-v)/dt);
    }
    if (!gait.hops() || gait.flies()) return push;
    // Springing, it dips until its drive just straightens its legs as it reaches
    // the speed it leaves with, however it was moving: a leg already straight has
    // nothing to push with. A walker springs off its front leg; the one it is
    // leaving behind goes as it runs out.
    int feet = gait.feet[LEFT].planted()+gait.feet[RIGHT].planted();
    double space = std::min(room[LEFT], room[RIGHT]);
    if (m.speed > WALKS_IN) {
        const bool left = gait.feet[LEFT].planted() && (feet == 1 || dot(gait.feet[LEFT].anchor, m.velocity) >= dot(gait.feet[RIGHT].anchor, m.velocity));
        space = room[left ? LEFT : RIGHT]; feet = 1;
    }
    space -= z;
    // (On its toes it is that much higher already as it leaves.)
    const double up = std::sqrt(std::max(1., square(gait.hop.speed)-2*GRAVITY*std::max(0., space+z))), most = spring_drive(gait.hop.speed, feet, m.height, m.speed);
    const double needs = space > 0 ? (up*up-v*v)/2/space : FAR;
    // (Once it drives, it drives on, however its leg comes to stand.)
    const bool drives = needs <= 1.1*most || v > .8*up || (rise.force > 1.5 && v > 0) || z < -SPRING_DIP*m.height;
    return GRAVITY+(drives ? std::min({needs, 1.5*most, (up-v)/dt}) : -SPRINGS[0]*GRAVITY);
}

// A runner pushes to leave the ground in time for the next foot's landing.
double running_force(const Moment &m, Rise rise, double when, double dt, double floats)
{
    const Gait &gait = *m.gait; const double z = rise.z, v = rise.v, period = m.time.period, duty = m.time.duty, speed = m.speed;
    V2 land, leave;
    contact_travel(m, land, leave);
    const double ahead = std::abs(dot(land, m.velocity))/speed, back = std::abs(dot(leave, m.velocity))/speed;
    Gait was = gait; was.rise = rise;
    const bool low = given(rising_speed(Moment(was, m.at, m.velocity, m.facing, m.height)));
    auto left = [&](Side side) {
        const double share = m.contact(side), reach = (back+(share-1)*(ahead+back)-behind(m, side))/speed;
        return std::max(1/240., low ? reach : stays_down(m, side, reach, part(BEATS[side]+share*duty-gait.phase)*period));
    };
    const double first = gait.feet[LEFT].planted() ? left(LEFT) : -FAR, second = gait.feet[RIGHT].planted() ? left(RIGHT) : -FAR;
    const Side side = first >= second ? LEFT : RIGHT; const double remaining = std::max(first, second);
    const Foot &foot = gait.feet[side], &next = gait.feet[other(side)];
    const double elapsed = std::min((ahead+back)/speed, std::max(dt/2, given(foot.landed) ? when-foot.landed : (ahead+back)/speed-remaining));
    // Brake with the quicker swing clock in running; keep the walking transition smooth.
    const double swing_time = (next.land-gait.phase)/m.rate(other(side));
    const double nominal_time = (next.land-gait.phase)*period;
    const double catch_up = m.slowing*smooth(m.time.running);
    double flight = next.planted() ? 0. : std::min(MAX_FLIGHT, std::max(0., nominal_time+catch_up*(swing_time-nominal_time)-remaining));
    const double usual = (.5-duty)*period;
    // Braking it is off the turf only for as long as its next leg needs to come through.
    flight += m.slowing*(std::min(flight, (.5-duty)/m.rate())-flight);
    if (low && next.planted()) flight = std::min(MAX_FLIGHT, usual);
    if (floats) flight = std::min(MAX_FLIGHT, std::max(.03, flight+floats));
    const bool springs = gait.hops() && !gait.flies();
    const double level = -m.running_level(), off = std::max(GRAVITY*flight/2, springs ? gait.hop.speed : 0.);
    // Hopping, its leg straightens as hard as it can, wherever that takes it.
    const double push = push_off_force(z, v, elapsed, remaining, springs ? NONE : level, off);
    // Rising from a crouch, as in braking, it keeps weight on the foot rather than
    // springing up and floating to its height: over the take-off speed, it rises
    // only as fast as a walker's legs would take up that change of height at the
    // most (VAULT_RATE). Knocked low, a runner may push off as fast as brings it
    // back to its height by the next landing.
    const double calm = VAULT_RATE/std::exp(1.), fastest = off+std::max(0., level-z)*(low ? std::max(calm, 1/std::max(usual, flight)) : calm);
    return std::min(push, GRAVITY+(fastest-v)/dt);
}

}

// The body's vertical state over the tick ending now. With no foot down the body is a projectile. With one down, the legs
// push (never pull, and no harder than they can); the ground force is whatever the motion took.
Rise step_rise(const Moment &m, Rise rise, double when, double dt, double floats)
{
    const int feet = m.gait->feet[LEFT].planted()+m.gait->feet[RIGHT].planted();
    if (!feet) return {rise.z+rise.v*dt-GRAVITY*dt*dt/2, rise.v-GRAVITY*dt, 0, NONE};
    const double running = m.speed ? smooth(m.time.running) : 0.;
    double force = 0, aim = NONE;
    if (running < 1) {
        aim = -m.stance_drop(when, false);
        force += (1-running)*walking_force(m, rise, aim, dt);
    }
    if (running) force += running*running_force(m, rise, when, dt, floats);
    // Reserve room in the resultant force for the intended forward push.
    // m.push is the horizontal-to-vertical force ratio at one body weight.
    const double drive = m.speed && !m.gait->hops() ? std::max(0., dot(m.push, m.velocity)/m.speed) : 0.;
    force = std::clamp(force, 0., LEG_FORCE*GRAVITY*feet/std::sqrt(1+drive*drive));
    const double a = force-GRAVITY;
    return {rise.z+rise.v*dt+a*dt*dt/2, rise.v+a*dt, force/GRAVITY, aim};
}

// How far the pelvis sits below standing in boots where a steady rhythm carries it (body/rise.py). Without ``bouncing``
// it leaves out the running bounce, which the legs' push and gravity give.
double Moment::stance_drop(double when, bool bouncing) const
{
    // Running takes over from walking within about a step, easing in and out so the pelvis height has no kink at the change.
    const double running = speed ? smooth(time.running) : 0.;
    // Shuffling sideways or backpedalling, athletes stay low and level; a braking body stays low until it has stopped.
    const double flat = speed ? std::max(running, std::min(1., speed)*std::max(slowing, smooth(1-std::max(0., dot(velocity, forward)/speed)))) : running;
    double drop = 0;
    for (Side side : {LEFT, RIGHT}) {
        const Foot &foot = gait->feet[side]; const Step step = foot_path(*this, side, when, false);
        const V2 under = hip(side, pelvis); const Boot boot(step.at, step.yaw, height);
        // A swinging foot behind the hip hangs from a folding knee: only the leg's full length bounds it.
        const bool trailing = !foot.planted() && dot(step.at-under, velocity) < 0;
        double top = Reach(boot, under, trailing ? full_leg(height) : leg, step.high).top(), weight = 1;
        if (!foot.planted()) {
            const double spot = on_the_spot(speed);
            // Stepping on the spot, the hips stay as low as it takes to set it down where it goes.
            if (spot) top += spot*std::min(0., Reach(Boot(landing(side, 0), step.yaw, height), under, leg).top()-top);
            // A walker's landing foot draws the body down before it touches; a runner's or shuffler's
            // does not, except when braking. A foot just off the turf lets the body rise over the
            // first third of its swing, not at once: height has no jumps.
            weight = std::max({1-flat, slowing, 1-smooth((gait->phase-foot.lift)/(foot.land-foot.lift)/.3)});
        }
        drop = std::max(drop, weight*(stands(side)-top));
    }
    if (speed && flat < 1) drop = std::max(drop, (1-flat)*walking_transfer(*this, when));
    // A walker vaults over the stance leg: highest with that leg upright under it, the boot flat and the swing side's hip dropped.
    const double walk = HIP*height+hip_rise(LEFT, {0, tilt.at(time.duty*share)})-ANKLE*height-leg;
    double low = 0;
    if (flat) {
        const double flight = speed ? std::max(0., time.period/2-time.duty*time.period) : 0.;
        low = std::max(0., running_level()-GRAVITY*flight*flight/8)+(bouncing ? running*bounce(*this) : 0.);
    }
    // Where the pelvis prefers to sit is not a hard limit like the legs' reach above, so the two blend.
    return std::max(gait->posture.hips, soft_max(drop, (1-flat)*walk+flat*low, SOFT_DROP*std::min(1., speed)*(1-running)));
}
