// The leg on the ground, springing off it, and the path of a foot through the air.
#include "body/gait.hpp"
#include "constants.hpp"

// Radii (foot lengths) of the boot's bars that it rolls on, the inside one at the ball of the foot and the heel's: body/boots.py.
constexpr double BALL_BAR = .096, HEEL_BAR = .106;

double full_leg(double height) { return (THIGH+SHIN)*height; }

Boot::Boot(V2 anchor, double yaw, double height) : anchor(anchor), toe(heading(yaw)), yaw(yaw), height(height), up(ANKLE*height+BOOT_SOLE)
{
    const double foot = FOOT*height;
    ball[0] = (FIRST_MTP-ANKLE_FROM_HEEL)*foot; ball[1] = BALL_BAR*foot+BOOT_UPPER-up;
    heel[0] = (HEEL_BAR-ANKLE_FROM_HEEL)*foot; heel[1] = HEEL_BAR*foot+BOOT_UPPER-up;
}

V3 Boot::ankle(double pitch) const
{
    const double *on = pitch < 0 ? ball : heel, c = std::cos(pitch), s = std::sin(pitch);
    return raised(anchor+(on[0]-(on[0]*c-on[1]*s))*toe, up+on[1]-(on[0]*s+on[1]*c));
}

Reach::Reach(const Boot &boot, V2 hip, double leg, double lift) : boot(boot), lift(lift), leg(leg)
{
    const V2 off = boot.anchor-hip;
    ahead = dot(off, boot.toe); aside = cross(boot.toe, off);
}

double Reach::limit() const
{
    // A foot under the hip stands flat; the roll opens up over a foot length.
    return (ahead > 0 ? ANKLE_DORSIFLEXION : -HEEL_RISE)*std::min(1., std::abs(ahead)/(FOOT*boot.height));
}

namespace {

double hip_over(const Reach &r, const double *on, double c, double s)
{
    const double off = r.ahead+on[0]-(on[0]*c-on[1]*s);
    return r.boot.up+on[1]-(on[0]*s+on[1]*c)+r.lift+std::sqrt(std::max(0., r.leg*r.leg-off*off-r.aside*r.aside));
}

// The highest hip over nine pitches from flat to its limit, and which of them.
double highest(const Reach &r, double limit, int &which)
{
    const double *on = limit < 0 ? r.boot.ball : r.boot.heel, c1 = std::cos(limit/8), s1 = std::sin(limit/8);
    double c = 1, s = 0, best = -FAR;
    for (int i = 0; i < 9; i++) {
        const double high = hip_over(r, on, c, s), next = c*c1-s*s1;
        if (high > best) { best = high; which = i; }
        s = s*c1+c*s1; c = next;
    }
    return best;
}

}

double Reach::at(double pitch) const { return hip_over(*this, pitch < 0 ? boot.ball : boot.heel, std::cos(pitch), std::sin(pitch)); }
double Reach::top() const { int which; return highest(*this, limit(), which); }

double Reach::pitch(double hip) const
{
    // A foot under the body stays flat; it rolls onto its heel ahead of the
    // body or its ball behind it only as far as the leg needs.
    if (at(0) >= hip) return 0;
    const double most = limit(); int which;
    highest(*this, most, which);
    double low = 0, high = most*which/8;
    for (int i = 0; i < 16; i++) { const double mid = (low+high)/2; (at(mid) >= hip ? high : low) = mid; }
    return high;
}

double shin_lean(V3 hip, V3 ankle, V2 toe, double height)
{
    const Limb leg = solve_limb(hip, ankle, raised(toe, 0), THIGH*height, SHIN*height, KNEE_FLEXION);
    const V3 shin = leg.joint-leg.end;
    return std::atan2(dot(flat(shin), toe), shin.z);
}

// ``pitch``, or as far up on the ball of the foot from there as the ankle
// needs where the shin leans further over the boot than it bends.
double heel_up(double pitch, V3 hip, const Boot &boot)
{
    auto bends = [&](double p) { return p+shin_lean(hip, boot.ankle(p), boot.toe, boot.height) <= HEEL_LIFTS; };
    if (bends(pitch)) return pitch;
    double low = pitch, high = -HEEL_RISE;
    for (int i = 0; i < 16; i++) { const double mid = (low+high)/2; (bends(mid) ? high : low) = mid; }
    return high;
}

double meeting_leg(const Moment &m)
{
    // Out of a jump its knee is bent as a runner's.
    return m.gait->flies() ? std::min(m.leg, stance_leg(JOG_SPEED, m.height, timing(JOG_SPEED, m.height, m.gait->style))) : m.leg;
}

// The highest pelvis (as Gait.rise) from which that leg meets the turf.
double meeting_rise(const Moment &m, Side side) { return ANKLE*m.height+BOOT_SOLE+meeting_leg(m)-m.stands(side); }

double toe_off_thigh(double speed) { return TOE_OFF_THIGH*(1-std::exp(-std::max(0., speed)/TOE_OFF_SPEED)); }

// How far behind the hip the ankle pushes off: the thigh at its toe-off extension, the knee bent to that length of leg.
double push_off_behind(double speed, double height, double leg)
{
    const double upper = THIGH*height, lower = SHIN*height, thigh = toe_off_thigh(speed);
    const double bend = std::acos(std::clamp((leg*leg-upper*upper-lower*lower)/(2*upper*lower), -1., 1.));
    return upper*std::sin(thigh)+lower*std::sin(thigh+bend);
}

double spring_time(double up, double drive)
{
    const double fall = SPRINGS[0]*GRAVITY;
    return up/std::sqrt(1+drive/fall)*(1/fall+1/drive)+up/drive;
}

// The net push (m/s²) a body gives off one or two feet to leave at ``up`` m/s, moving at ``speed``.
double spring_drive(double up, int feet, double height, double speed)
{
    double drive = std::max(SPRINGS[feet]*GRAVITY, up*up/2/(SPRING_DIP*height));
    while (speed > WALKS_IN && drive < (LEG_FORCE-1)*GRAVITY && spring_time(up, drive)*speed > SPRING_TRAVEL) drive *= 1.1;
    return drive;
}

// Seconds a body dips and drives, off one or two feet, to leave at ``up`` m/s.
double spring_time(double up, int feet, double height, double speed) { return spring_time(up, spring_drive(up, feet, height, speed)); }

// The fastest a runner's leg throws it up in the contact it has: a half sine's mean of its hardest push, and no more than over
// the few centimetres a running leg straightens (2.8 m/s, .4 m, as this gait has it at 3-5 m/s). Slower than that it dips first.
double running_spring(const Timing &t) { return t.running ? std::min(2.8, (LEG_FORCE*2/PI-1)*GRAVITY*t.duty*t.period) : FAR; }

// How long at the speed its push along the turf ends up giving is as far as a body goes while its legs give that push, evenly
// but for the last tenth (SPRUNG). A running contact is too short for it to matter.
double spring_carry(double up, double height, double speed, const Style &style)
{
    if (timing(speed, height, style).running) return 0;
    const double drive = spring_drive(up, speed <= WALKS_IN ? 2 : 1, height, speed);
    return ((up/std::sqrt(1+drive/(SPRINGS[0]*GRAVITY))+.9*up)/2+.1*up)/drive;
}

// How much quicker than usual a walker steps for a foot to land in ``wait`` s.
double step_pace(const Moment &m, double wait)
{
    const double period = m.time.period, to = std::min(part(BEATS[LEFT]-m.gait->phase), part(BEATS[RIGHT]-m.gait->phase))*period;
    const int many = 1+std::max(0, int(std::ceil((wait-to)*2/period))+1);
    double best = NONE, off = FAR, changes = FAR;
    for (int n = 0; n < many; n++) {
        const double wants = (to+n*period/2)/wait;
        if (!wants) continue;
        const double pace = std::clamp(wants, STEP_PACE[0], STEP_PACE[1]); double misses = FAR;
        for (int k = 0; k < many; k++) misses = std::min(misses, std::abs(pace-(to+k*period/2)/wait));
        if (misses < off || (misses == off && std::abs(std::log(pace)) < changes)) { best = pace; off = misses; changes = std::abs(std::log(pace)); }
    }
    return best;
}

// Whether a standing or walking body can spring now to leave at ``up`` m/s: walking, a foot has to stay under it for that long.
bool springs_from(const Moment &m, double up)
{
    if (m.speed <= WALKS_IN) return true;
    double ahead = -FAR;
    for (const Foot &foot : m.gait->feet) if (foot.planted()) ahead = std::max(ahead, dot(foot.anchor-m.at, m.velocity)/m.speed);
    return ahead+SPRING_TRAVEL/2 >= m.speed*spring_time(up, 1, m.height, m.speed);
}

// Seconds since a hop's take-off and until its legs reach the turf; false if it is in none.
bool hop_times(const Moment &m, double when, double &since, double &left)
{
    if (!m.gait->flies()) return false;
    const double high = m.gait->rise.z-meeting_rise(m, LEFT), v = m.gait->rise.v;
    since = when-m.gait->hop.since;
    left = std::max(0., v+std::sqrt(std::max(0., v*v+2*GRAVITY*high)))/GRAVITY;
    return true;
}

// How far (0-1) feet are drawn up: in a short hop, hardly.
double hop_share(double since, double left) { return smooth(since/HOP_FOLDS)*smooth(left/HOP_FOLDS); }

// The turf point nearest ``point`` that the leg reaches with the pelvis ``drop`` below standing.
V2 within_reach(const Moment &m, Side side, V2 point, double drop)
{
    const V3 hip = m.hip(side, drop); const V2 under = flat(hip);
    Boot boot(under, foot_yaw(*m.gait, side, m.facing), m.height);      // as its boot points, which in a stagger is not where the body faces
    auto margin = [&](double t) { boot.anchor = under+t*(point-under); return Reach(boot, under, m.leg).top()-hip.z; };
    // A landing the body already drops to meet sits at the edge of reach; a
    // body still too high to meet the turf even under the hip falls that far
    // anyway, so only the reach lost to distance shortens the landing.
    const double least = std::min(0., margin(0))-1e-4;
    if (margin(1) >= least) return point;
    double low = 0, high = 1;
    for (int i = 0; i < 16; i++) { const double mid = (low+high)/2; (margin(mid) >= least ? low : high) = mid; }
    return under+low*(point-under);
}

// How far ahead of the hips a boot lands: towards the heading the body is turning to, as far as the hip turns that way.
double turn_ahead(const Gait &gait, Side side, double facing)
{
    const double left = given(gait.aim) ? wrapped(gait.aim-facing) : 0.;
    return side == LEFT ? std::clamp(left, -TOE_IN, HIP_ROTATION) : std::clamp(left, -HIP_ROTATION, TOE_IN);
}

double foot_yaw(const Gait &gait, Side side, double facing)
{
    const Foot &foot = gait.feet[side];
    const double held = given(foot.yaw) ? foot.yaw : facing;
    if (foot.planted()) return held;
    return held+smooth((gait.phase-foot.lift)/(foot.land-foot.lift))*wrapped(facing+turn_ahead(gait, side, facing)-held);
}

// Where a swinging ankle is now, over where it would stand.
V3 foot_point(const Moment &m, Side side)
{
    const Gait &gait = *m.gait; const Foot &foot = gait.feet[side];
    if (foot.planted()) return raised(foot.anchor, 0);
    const double air = foot.land-foot.lift, s = share((gait.phase-foot.lift)/air), rate = m.rate(side), blend = smooth(s);
    const V2 target = m.landing(side, rate ? (foot.land-gait.phase)/rate : 0.);
    // Stepping on the spot, a foot's stride is as far as its toes go. (A
    // slight drift as it turns takes hardly any of that away.)
    const double turns = given(foot.yaw) ? std::abs(wrapped(m.facing+turn_ahead(gait, side, m.facing)-foot.yaw)) : 0.;
    const double sweep = size(target-foot.anchor)+FOOT*m.height*turns;
    const double stride = m.time.stride+on_the_spot(m.speed*m.speed)*std::max(0., sweep-m.time.stride);
    // The heel comes up early in the swing and the foot then eases down to
    // the turf: a second harmonic sets how fast it lands (LANDING_SPEED).
    double high = SWING_HEIGHT*stride;
    // Speeding up, it comes up for the longer step it is making, as far as this swing gives it that step's time to rise.
    if (const double gains = m.speed ? dot(m.push, m.velocity)/m.speed*GRAVITY*STEP_TIME : 0.; gains > 0 && rate) {
        const Timing next = timing(m.speed+gains, m.height, gait.style);
        high = std::max(high, SWING_HEIGHT*next.stride*std::min(1., air/(rate*(1-next.duty)*next.period)));
    }
    // Starting again from where it was stopped, it has less time to rise.
    if (given(foot.caught)) high *= std::min(1., air/(1-m.time.duty));
    const double early = (high-LANDING_SPEED*stride*air/PI)/2, sine = std::sin(PI*s);
    const double lift = high*sine+early*std::sin(TAU*s)+(given(foot.caught) ? foot.caught : 0.)*(1-s*s);
    // Through the swing too the foot keeps to its own side of the body, and
    // passes the planted leg under its own hip. A foot the body had already
    // passed when it left the turf comes back over there as it swings. How
    // far something has thrown it off that way is on top, as it lands.
    const V2 line = foot.anchor+blend*(target-foot.astray-foot.anchor);
    // Stepping round, it goes round the standing leg with the body, not across.
    const double wide = HIP_JOINT+on_the_spot(m.speed)*std::min(1., turns/HIP_ROTATION)*(FEET_STANDING-HIP_JOINT);
    const V2 beside = m.own_side(line, side, m.midline, wide*sine);
    // From far across, it takes the time a leg swings over in.
    const double over = 1.5*size(beside-line)*rate/(air*CROSS_SPEED);
    return raised(line+smooth(s/std::max(.1, std::min(1., over)))*(beside-line)+blend*foot.astray, lift);
}
