// Stride numbers from speed, the lean and pelvis that go with them, and where feet are set down.
#include "body/gait.hpp"
#include "constants.hpp"

// The quickest a leg comes through to save its body, s, going that way: ahead or back, or across.
double quickest_swing(double ahead, double across) { return std::sqrt(square(RESCUE_SWING[0]*ahead)+square(RESCUE_SWING[1]*across)); }

double on_the_spot(double speed) { return 1-std::min(1., speed); }

Timing timing(double speed, double height, const Style &style)
{
    if (speed <= 0) return {0, FAR, MAX_DUTY, 0};
    const double hip = HIP*height;
    // Legs cycle no faster than so many steps a second: beyond that the steps lengthen instead.
    const double stride = std::max(2*speed/MAX_STEP_RATE,
        STRIDE_COEFFICIENT*hip*std::pow(speed*speed/(GRAVITY*hip), STRIDE_EXPONENT)*(style.reach*style.stride));
    const double period = stride/speed, duty = std::min(MAX_DUTY, CONTACT_LENGTH*hip*style.reach/stride);
    // 0 walking, 1 once flight lasts a fifth of a step.
    return {stride, period, duty, share((.5-duty)/.1)};
}

namespace {

double sprinting(double speed) { return share((speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)); }

// Share of a foot's contact travel done before the hip passes over it.
double touchdown_share(double speed, double height, const Style &style, const Timing &t)
{
    if (speed <= 0) return 0;
    const double ahead = TOUCHDOWN_WALK+t.running*(TOUCHDOWN_JOG+sprinting(speed)*(TOUCHDOWN_SPRINT-TOUCHDOWN_JOG)-TOUCHDOWN_WALK);
    // Steps shrink to nothing as the body slows to a standstill.
    return std::min(1., ahead*style.reach*std::min(1., speed)*height/(t.duty*t.period*speed));
}

}

double stance_leg(double speed, double height, const Timing &t)
{
    // Standing still the knees straighten; walking brings in the first 10 degrees.
    const double walk = STANCE_KNEE[0], jog = STANCE_KNEE[1], sprint = STANCE_KNEE[2];
    const double bend = std::min(1., speed)*walk+t.running*(jog+sprinting(speed)*(sprint-jog)-walk);
    return height*std::sqrt(THIGH*THIGH+SHIN*SHIN+2*THIGH*SHIN*std::cos(bend));
}

Style heading_style(const Style &style, V2 velocity, double facing)
{
    const double speed = size(velocity); const V2 forward = heading(facing);
    Style now = style; now.reach = 1;
    if (!speed) return now;
    const double ahead = dot(velocity, forward)/speed, across = dot(velocity, leftwards(forward))/speed;
    const double reach = 1/std::sqrt(square(ahead/(ahead >= 0 ? 1. : BACK_REACH))+square(across/SIDE_REACH));
    // Barely moving, the direction is noise: it shapes the steps from 1 m/s.
    now.reach = 1+(reach-1)*std::min(1., speed);
    return std::abs(style.reach-now.reach) < 1e-12 ? style : now;
}

V2 trunk_lean(V2 velocity, V2 acceleration, double facing, double height, const Style &style)
{
    const V2 forward = heading(facing);
    return bounded_lean({std::atan2(dot(acceleration, forward), GRAVITY)+timing(size(velocity), height, style).running*RUNNING_LEAN,
                         -std::atan2(dot(acceleration, leftwards(forward)), GRAVITY)});
}

Moment::Moment(const Gait &g, V2 at, V2 velocity, double facing, double height)
    : gait(&g), at(at), velocity(velocity), facing(facing), height(height), forward(heading(facing)), left(leftwards(forward)), speed(size(velocity)),
      time(timing(speed, height, g.style)), share(touchdown_share(speed, height, g.style, time)), leg(stance_leg(speed, height, time))
{
    const double running = time.running, walking = std::min(1., speed/1.4), ahead = dot(velocity, forward), across = dot(velocity, left);
    // Feet close in on the line of travel as the body moves ahead; a shuffle or backpedal keeps its base.
    line = FEET_LINE+(FEET_STANDING-FEET_LINE)*std::exp(-std::max(0., ahead-std::abs(across)));
    narrowest = std::min(STANCE_NARROWEST, line-FEET_LINE);
    turn = {0, (walking*PELVIS_TURN[0]+running*(PELVIS_TURN[1]-PELVIS_TURN[0]))*g.style.pelvis, 0};
    tilt = {0, (walking*PELVIS_LIST[0]+running*(PELVIS_LIST[1]-PELVIS_LIST[0]))*g.style.pelvis, time.duty*share};
    pelvis = given(g.pelvis.x) ? g.pelvis : V2{turn.at(g.phase), tilt.at(g.phase)};
    // A runner leans into a curve from the feet, so the outside hip rides above the inside one.
    pelvis.y += running*g.lean.y;

    // The push over g its trunk's lean carries, and the one its feet are set for: that, or the one it means to give.
    const V2 leans = std::tan(g.lean.x-running*RUNNING_LEAN)*forward-std::tan(g.lean.y)*left;
    push = given(g.means.x) ? g.means : leans;
    bend = speed ? running*BEND_CONTACT*cross(velocity, leans)/speed : 0.;
    slowing = speed ? std::min(1., speed)*::share(-dot(push, velocity)/speed/std::tan(-BRAKING_LEAN)) : 0.;

    // A landing foot shifts for a body inclined by its push (placement in body/stride.py says how).
    const double hip = HIP*height;
    const V2 out = push+g.brace, still = (-hip*std::min(1., SET_OUT/std::max(SET_OUT, size(out))))*out;
    shift = still; midline = 0;
    if (!speed) return;
    const V2 unit = (1/speed)*velocity;
    const double along = dot(push, unit);
    double k = PLACE_ACCELERATING, moves;
    if (along > 0) {
        if (!any(g.brace)) k = PLACE_STARTING-(PLACE_STARTING-k)*running;
        moves = -k*hip*along;
    } else moves = std::min(-hip*along, std::max(0., speed*std::sqrt(hip/GRAVITY)-time.duty*time.period*speed*share));
    moves -= (1-k)*hip*std::max(0., dot(g.brace, unit));
    // From lower hips the same push takes the feet less far out.
    const double low = hip+(g.rises() ? std::min(0., g.rise.z) : 0.);
    // Barely moving, the direction of travel is noise: the same in every direction until 1 m/s.
    shift = still+std::min(1., speed)*(moves*unit-low*(push-along*unit)-still);
    // How far left of the body its midline meets the turf, no further than its hips come in, and it leans already.
    const double most = height*(CROSSED_WIDEST+narrowest+HIP*std::tan(std::abs(g.lean.y)));
    midline = std::clamp(square(std::max(0., ahead)/speed)*running*dot(shift, left), -most, most);
}

double Moment::hip_rise(Side side, V2 pelvis) const { return sign(side)*HIP_JOINT*height*std::sin(pelvis.y); }
V2 Moment::hip(Side side, V2 pelvis) const { return at+(sign(side)*HIP_JOINT*height)*(std::sin(pelvis.x)*forward+std::cos(pelvis.x)*left); }
double Moment::stands(Side side) const { return HIP*height+BOOT_SOLE+hip_rise(side, pelvis); }
V3 Moment::hip(Side side, double drop) const { return raised(hip(side, pelvis), stands(side)-drop); }
V2 Moment::offset(Side side) const { return (sign(side)*line*height)*left; }

double Moment::rate(Side side) const
{
    const Foot &foot = gait->feet[side];
    double rate = speed ? 1/time.period : 0.;
    if (!foot.planted()) rate = std::max(rate, (foot.land-foot.lift)/gait->swing);
    if (!gait->jumping()) return rate;
    // In a jump the leading foot swings for as long as the body is in the air: from standing, both. It is there just before the turf is.
    const double z = gait->rise.z, v = gait->rise.v, one = gait->feet[LEFT].land, two = gait->feet[RIGHT].land;
    const double first = speed > WALKS_IN ? std::min(one, two) : std::max(one, two), due = std::max(first, foot.land);
    const double left = std::max(1/240., (v+std::sqrt(std::max(0., v*v+2*GRAVITY*z)))/GRAVITY-.03);
    return std::max(0., due-gait->phase)/(left+(due-first)/rate);
}

double Moment::rate() const
{
    if (gait->jumping()) {
        // (The first to land sets it.)
        double rate = speed ? 1/time.period : 0.;
        for (const Foot &foot : gait->feet) rate = std::max(rate, (foot.land-foot.lift)/gait->swing);
        const double z = gait->rise.z, v = gait->rise.v, one = gait->feet[LEFT].land, two = gait->feet[RIGHT].land;
        const double first = speed > WALKS_IN ? std::min(one, two) : std::max(one, two);
        return std::max(0., first-gait->phase)/std::max(1/240., (v+std::sqrt(std::max(0., v*v+2*GRAVITY*z)))/GRAVITY-.03);
    }
    return std::max(rate(LEFT), rate(RIGHT));
}

// A foot's turf point kept on its own side of a body at `centre`, left of it being `left`, at least `room` and within reach.
V2 Moment::beside(V2 point, Side side, V2 centre, V2 left, double room) const
{
    const double across = sign(side)*dot(point-centre, left);
    return point+((std::min(STANCE_WIDEST*height, std::max(room, across))-across)*sign(side))*left;
}

// The same, of the body's midline.
V2 Moment::own_side(V2 point, Side side, double midline, double least) const
{
    return beside(point, side, at, left, std::max(least, narrowest)*height+sign(side)*midline);
}

// Where a foot should land to stay under the body, and where the body is when that contact ends, whether or not the leg can go there.
void Moment::landing_aim(Side side, double remaining, V2 &point, V2 &after) const
{
    const double contact = speed ? time.duty*time.period : 0., stay = speed ? remaining+contact : 0.;
    const V2 there = gait->posture.feet[side];
    point = at+(remaining+contact*share)*velocity+offset(side)+there.x*forward+there.y*left+shift;
    // A turning body goes round an arc meanwhile. (The part of its push that meets another body turns nothing.)
    double along = stay, aside = 0;
    if (speed) {
        const double turn = std::clamp(GRAVITY*cross(velocity, push-gait->brace)/(speed*speed)*stay, -PI, PI);
        if (std::abs(turn) > 1e-9) { along = stay*std::sin(turn)/turn; aside = stay*(1-std::cos(turn))/turn; }
    }
    after = at+along*velocity+aside*leftwards(velocity);
}

double Moment::unpressed() const { return 1-::share(size(gait->brace)/SET_FOR); }

// That landing, or as much nearer the body as its leg needs to last, from where the hips are now, until the other foot can be
// down: pushed off it any sooner, the body would have nothing under it and drop. (A runner flies on meanwhile, and one meeting
// another body's push has its feet set for that.)
V2 Moment::lasting(V2 point, Side side, double remaining) const
{
    const double much = size(push), means = (1-on_the_spot(2*(speed-1)))*(1-time.running)*unpressed();
    if (!much || speed <= 1 || means <= 0 || !gait->rises()) return point;
    const double wait = std::min(time.duty*time.period, quickest_swing(dot(velocity, forward)/speed, dot(velocity, left)/speed)), high = HIP*height+BOOT_SOLE+gait->rise.z;
    const V2 way = (1/much)*push, hips = at+(remaining+wait)*velocity+(GRAVITY*wait*wait/2)*push+(sign(side)*HIP_JOINT*height)*left;
    const double yaw = facing+turn_ahead(*gait, side, facing), far = -dot(point-hips, way);
    const auto lasts = [&](double by) { return Reach(Boot(point+by*way, yaw, height), hips, full_leg(height)).top() >= high; };
    if (far <= 0 || lasts(0)) return point;
    double low = 0, by = far;
    for (int i = 0; i < 8; i++) { const double mid = (low+by)/2; (lasts(mid) ? by : low) = mid; }
    return point+(means*by)*way;
}

// Where a swinging foot lands: its share of the contact ahead of the hip, shifted as the body inclines and as its player means to stand.
V2 Moment::landing(Side side, double remaining) const
{
    V2 aim, after;
    landing_aim(side, remaining, aim, after);
    aim = lasting(aim+gait->feet[side].aside, side, remaining);
    const auto placed = [&](V2 forward, V2 left) {
        // On its own side of the body as it is now and as it will be when this contact ends, so drifting sideways over it does not cross it.
        const double room = narrowest*height+sign(side)*midline;
        const V2 point = beside(beside(aim+(sign(side)*line*height)*(left-this->left), side, at, left, room), side, after, left, room);
        // The body may have gone over the foot it stands on: one that comes down level with that leaves its shin room. (A runner's
        // feet come down on one line, or across it in a curve.)
        const Foot &stood = gait->feet[other(side)]; const V2 from = point-stood.anchor;
        if (!stood.planted() || std::abs(dot(from, forward)) >= FOOT*height) return point;
        return point+(narrowest/STANCE_NARROWEST*std::max(0., 1.1*narrowest*height-sign(side)*dot(from, left))*sign(side))*left;
    };
    // Its side is that of the hips as they face now. Turning, it may be that of the hips it comes down for, as its boot is: side-on, a
    // foot meant to push the body back the way it came would land in its way. The one that keeps it nearer where it is wanted counts,
    // by the fourth power of the miss so that a swinging foot goes over from one to the other and does not jump. (Not when
    // another body presses: then its feet are set for that.)
    const V2 now = placed(forward, left), to = heading(facing+turn_ahead(*gait, side, facing)), then = placed(to, leftwards(to));
    const double off = square(square(size(now-aim))), miss = square(square(size(then-aim)));
    return now+(off ? unpressed()*off/(off+miss) : 0.)*(then-now)+gait->feet[side].astray;
}
