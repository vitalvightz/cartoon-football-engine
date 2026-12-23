/* The hips' height through a step, in C: running_level, rising_speed, stance_drop
 * and step_rise of rise.py and what they call of stride, steps, stance, swing,
 * springs and trunk, each under its own name there. Those explain each rule and
 * are the version to change first; this one must give the same bits, so the order
 * of every sum follows them. The figures in capitals are theirs, filled in as it
 * is built. A result that is not a number has Python work it out and say why. */
#include "pymath.h"

#define SIGN(side) ((side) ? -1. : 1.)      /* side 0 is the left, 1 the right */
#define AT(side) ((side) ? .5 : 0.)
typedef struct { double x, y; } Point;
typedef struct { double x, y, lift, land, yaw, landed, caught, astray_x, astray_y; } Foot;
typedef struct {
    double phase; Foot foot[2];
    double lean[2], reach, stride, hips, pelvis[2], brace[2], rise[2], stands[2][2], low, swing, aim, hop[3], hops;
    double x, y, vx, vy, facing, height;
    double ball_x, ball_z, heel_x, heel_z, ankle;       /* where its boot rolls, from the ankle */
    /* worked out by ``ready`` */
    double speed, long_, period, duty, running, share; Point ahead, left;
} Body;
enum { GIVEN = 52 };

static double running_of(double speed, double period, double duty)
{
    double flight = period/2-duty*period;
    return speed && flight > 0 ? MIN(1., flight/(.2*period/2)) : 0.;
}

static double gait_timing(const Body *b, double speed, double *period, double *duty)
{
    double hip = HIP*b->height;
    if (speed <= 0) { *period = INF; *duty = MAX_DUTY; return 0.; }
    double stride = STRIDE_COEFFICIENT*hip*pow(speed*speed/(GRAVITY*hip), STRIDE_EXPONENT);
    stride *= b->reach*b->stride;
    stride = MAX(stride, 2*speed/MAX_STEP_RATE);
    *period = stride/speed; *duty = MIN(MAX_DUTY, CONTACT_LENGTH*hip*b->reach/stride);
    return stride;
}

static double touchdown_share(const Body *b)
{
    if (b->speed <= 0) return 0.;
    double sprint = MIN(1., MAX(0., (b->speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)));
    double ahead = TOUCHDOWN_WALK+b->running*(TOUCHDOWN_JOG+sprint*(TOUCHDOWN_SPRINT-TOUCHDOWN_JOG)-TOUCHDOWN_WALK);
    ahead *= b->reach;
    ahead *= MIN(1., b->speed);
    return MIN(1., ahead*b->height/(b->duty*b->period*b->speed));
}

/* The body with what its speed and heading alone settle; 0 if Python is to see to it. */
static int ready(const double *in, Body *b)
{
    for (int i = 0; i < GIVEN; i++) ((double *)b)[i] = in[i];
    for (int side = 0; side < 2; side++) if (b->foot[side].land == b->foot[side].lift) return 0;
    if (!(b->height > 0) || !(b->reach > 0) || !(b->stride > 0)) return 0;
    b->speed = dist(b->vx, b->vy);
    b->long_ = gait_timing(b, b->speed, &b->period, &b->duty);
    b->running = running_of(b->speed, b->period, b->duty);
    b->share = touchdown_share(b);
    double c = cos(b->facing), s = sin(b->facing);
    b->ahead = (Point){c, s}; b->left = (Point){-s, c};
    return 1;
}

static double on_the_spot(double speed) { return 1-MIN(1., speed); }

static double stance_leg_at(const Body *b, double speed, double running)
{
    double fast = MIN(1., MAX(0., (speed-JOG_SPEED)/(SPRINT_SPEED-JOG_SPEED)));
    double walk = STANCE_KNEE[0], jog = STANCE_KNEE[1], sprint = STANCE_KNEE[2];
    double bend = MIN(1., speed/1.)*walk+running*(jog+fast*(sprint-jog)-walk);
    double upper = THIGH*b->height, lower = SHIN*b->height;
    return sqrt_(upper*upper+lower*lower+2*upper*lower*cos(bend));
}
static double stance_leg(const Body *b) { return stance_leg_at(b, b->speed, b->running); }

static double meeting_leg(const Body *b)
{
    double leg = stance_leg(b);
    if (!(b->hops > 2)) return leg;
    double period, duty; gait_timing(b, JOG_SPEED, &period, &duty);
    double jogging = stance_leg_at(b, JOG_SPEED, running_of(JOG_SPEED, period, duty));
    return MIN(leg, jogging);
}

static Point push(const Body *b)
{
    double ahead = tan(b->lean[0]-b->running*RUNNING_LEAN), across = -tan(b->lean[1]);
    return (Point){ahead*b->ahead.x+across*b->left.x, ahead*b->ahead.y+across*b->left.y};
}

static double braking(const Body *b)
{
    if (!b->speed) return 0.;
    Point a = push(b);
    double against = -sum2(a.x*b->vx, a.y*b->vy)/b->speed;
    return MIN(1., b->speed)*MIN(1., MAX(0., against/tan(-BRAKING_LEAN)));
}

static double contact_share(const Body *b, int side)
{
    if (!b->speed) return 1.;
    Point a = push(b);
    return 1+b->running*BEND_CONTACT*(b->vx*a.y-b->vy*a.x)/b->speed*SIGN(side);
}

static Point placement(const Body *b)
{
    Point a = push(b);
    double hip = HIP*b->height, speed = b->speed, shift;
    Point still = {-hip*(PLACE_ACCELERATING*a.x+(1-PLACE_ACCELERATING)*b->brace[0]), -hip*(PLACE_ACCELERATING*a.y+(1-PLACE_ACCELERATING)*b->brace[1])};
    if (!speed) return still;
    Point unit = {b->vx/speed, b->vy/speed};
    double along = sum2(a.x*unit.x, a.y*unit.y);
    if (along > 0) shift = -PLACE_ACCELERATING*hip*along;
    else {
        double ahead = b->duty*b->period*speed*b->share;
        shift = MIN(-PLACE_BRAKING*hip*along, MAX(0., speed*sqrt_(hip/GRAVITY)-ahead));
    }
    double against = sum2(b->brace[0]*unit.x, b->brace[1]*unit.y);
    shift -= (1-(against > 0 ? PLACE_ACCELERATING : PLACE_BRAKING))*hip*against;
    double low = hip+(NONE(b->rise[0]) ? 0. : b->running*MIN(0., b->rise[0]));
    Point moving = {shift*unit.x-low*(a.x-along*unit.x), shift*unit.y-low*(a.y-along*unit.y)};
    return (Point){still.x+MIN(1., speed)*(moving.x-still.x), still.y+MIN(1., speed)*(moving.y-still.y)};
}

static double foot_line(const Body *b)
{
    double ahead = sum2(b->vx*b->ahead.x, b->vy*b->ahead.y), across = sum2(b->vx*b->left.x, b->vy*b->left.y);
    return FEET_LINE+(FEET_STANDING-FEET_LINE)*exp(-MAX(0., ahead-abs_(across)));
}
static Point foot_offset(const Body *b, int side)
{
    double lateral = foot_line(b)*(side ? -b->height : b->height);
    return (Point){lateral*b->left.x, lateral*b->left.y};
}
static double narrowest(const Body *b) { return MIN(STANCE_NARROWEST, foot_line(b)-FEET_LINE); }

static double leaned(const Body *b)
{
    if (!b->speed) return 0.;
    Point shift = placement(b);
    double ahead = MAX(0., sum2(b->vx*b->ahead.x, b->vy*b->ahead.y))/b->speed;
    return pow(ahead, 2.)*b->running*sum2(shift.x*b->left.x, shift.y*b->left.y);
}

static Point own_side(const Body *b, Point point, int side, Point position, double line, double least)
{
    double sign = SIGN(side), across = sum2((point.x-position.x)*b->left.x, (point.y-position.y)*b->left.y);
    double out = MIN(STANCE_WIDEST*b->height, MAX(MAX(least, narrowest(b))*b->height+sign*line, sign*across));
    return (Point){point.x+(out-sign*across)*sign*b->left.x, point.y+(out-sign*across)*sign*b->left.y};
}

static int jumping(const Body *b)
{
    return b->hops > 2 && (NONE(b->hop[1]) || !b->hop[1]) && !NONE(b->foot[0].lift) && !NONE(b->foot[1].lift);
}
static double leads(const Body *b)
{
    double left = b->foot[0].land, right = b->foot[1].land;
    return b->speed > WALKS_IN ? MIN(left, right) : MAX(left, right);
}

static double rate_of(const Body *b, int only)
{
    double rate = b->speed ? 1/b->period : 0.;
    const Foot *foot = &b->foot[only];
    if (!NONE(foot->lift)) rate = MAX(rate, (foot->land-foot->lift)/b->swing);
    if (jumping(b)) {
        double z = b->rise[0], v = b->rise[1], first = leads(b), due = MAX(first, foot->land);
        double left = MAX(1./240, (v+sqrt_(MAX(0., v*v+2*GRAVITY*z)))/GRAVITY-.03);
        return MAX(0., due-b->phase)/(left+(due-first)/rate);
    }
    return rate;
}

static Point landing_point(const Body *b, int side, Point position, double remaining)
{
    double speed = b->speed, ahead = remaining+(speed ? b->duty*b->period*b->share : 0.);
    const double *there = b->stands[side];
    Point offset = foot_offset(b, side), shift = placement(b);
    offset = (Point){offset.x+there[0]*b->ahead.x+there[1]*b->left.x, offset.y+there[0]*b->ahead.y+there[1]*b->left.y};
    Point point = {position.x+b->vx*ahead+offset.x+shift.x, position.y+b->vy*ahead+offset.y+shift.y};
    double stay = speed ? remaining+b->duty*b->period : 0., along = stay, aside = 0.;
    if (speed) {
        Point a = push(b); a.x -= b->brace[0]; a.y -= b->brace[1];
        double turning = GRAVITY*(b->vx*a.y-b->vy*a.x)/pow(speed, 2.);
        double turn = MAX(-PI, MIN(PI, turning*stay));
        if (abs_(turn) > 1e-9) { along = stay*sin(turn)/turn; aside = stay*(1-cos(turn))/turn; }
    }
    Point after = {position.x+b->vx*along-b->vy*aside, position.y+b->vy*along+b->vx*aside};
    double line = leaned(b);
    point = own_side(b, own_side(b, point, side, position, line, 0.), side, after, line, 0.);
    return (Point){point.x+b->foot[side].astray_x, point.y+b->foot[side].astray_y};
}

typedef struct { double turn, tilt; } Pelvis;

static Pelvis pelvis_turn(const Body *b, double phase)
{
    double walking = MIN(1., b->speed/1.4);
    double turn = walking*PELVIS_TURN[0]+b->running*(PELVIS_TURN[1]-PELVIS_TURN[0]);
    double tilt = walking*PELVIS_LIST[0]+b->running*(PELVIS_LIST[1]-PELVIS_LIST[0]);
    double middle = b->duty*b->share;
    turn *= b->hips; tilt *= b->hips;
    return (Pelvis){turn*cos(2*PI*phase), tilt*cos(2*PI*(phase-middle))};
}
static double pelvis_lean(const Body *b) { return b->running*b->lean[1]; }
static Pelvis current_pelvis(const Body *b)
{
    Pelvis p = NONE(b->pelvis[0]) ? pelvis_turn(b, b->phase) : (Pelvis){b->pelvis[0], b->pelvis[1]};
    p.tilt += pelvis_lean(b);
    return p;
}
static Point hip_at(const Body *b, int side, Point position, Pelvis p)
{
    double sign = SIGN(side), ahead = sign*HIP_JOINT*b->height*sin(p.turn), lateral = sign*HIP_JOINT*b->height*cos(p.turn);
    return (Point){position.x+ahead*b->ahead.x+lateral*b->left.x, position.y+ahead*b->ahead.y+lateral*b->left.y};
}
static double hip_rise(const Body *b, int side, Pelvis p) { return SIGN(side)*HIP_JOINT*b->height*sin(p.tilt); }

/* roll_ankle about a point: how far along the boot, and how high */
static void roll(const Body *b, double pitch, double *ahead, double *up)
{
    double x = pitch < 0 ? b->ball_x : b->heel_x, z = pitch < 0 ? b->ball_z : b->heel_z, c = cos(pitch), s = sin(pitch);
    *ahead = x-(x*c-z*s); *up = b->ankle+z-(x*s+z*c);
}
static double reach_(const Body *b, Point hip, Point anchor, double c, double s, double pitch, double lift, double leg)
{
    double ahead, up; roll(b, pitch, &ahead, &up);
    double d = dist(hip.x-(anchor.x+ahead*c), hip.y-(anchor.y+ahead*s));
    return up+lift+sqrt_(MAX(0., leg*leg-d*d));
}
static double top(const Body *b, Point hip, Point anchor, double yaw, double lift, double leg)
{
    double c = cos(yaw), s = sin(yaw), ahead = (anchor.x-hip.x)*c+(anchor.y-hip.y)*s;
    double limit = ahead > 0 ? ANKLE_DORSIFLEXION : -HEEL_RISE, best = 0.;
    limit *= MIN(1., abs_(ahead)/(FOOT*b->height));
    for (int i = 0; i < 9; i++) {
        double high = reach_(b, hip, anchor, c, s, limit*i/8, lift, leg);
        best = i ? MAX(best, high) : high;
    }
    return best;
}
static double straight(const Body *b) { return (THIGH+SHIN)*b->height; }

/* contact_travel: from the hip to where a running foot lands and where it pushes off */
static void contact_travel(const Body *b, double slowing, double leg, Point *reach)
{
    Point unit = {b->vx/b->speed, b->vy/b->speed};
    double contact = CONTACT_LENGTH*HIP*b->height*(b->reach+slowing*(1-b->reach)), rolled, up;
    roll(b, -HEEL_RISE, &rolled, &up);
    double upper = THIGH*b->height, lower = SHIN*b->height;
    double bend = acos(MAX(-1., MIN(1., (leg*leg-upper*upper-lower*lower)/(2*upper*lower))));
    double thigh = TOE_OFF_THIGH*(1-exp(-MAX(0., b->speed)/TOE_OFF_SPEED));
    double behind = MIN(contact*(1-b->share), upper*sin(thigh)+lower*sin(thigh+bend)+rolled);
    Point shift = placement(b);
    double along = sum2(shift.x*unit.x, shift.y*unit.y);
    reach[0] = (Point){contact*b->share*unit.x+shift.x, contact*b->share*unit.y+shift.y};
    reach[1] = (Point){shift.x-(along+behind)*unit.x, shift.y-(along+behind)*unit.y};
}

static double running_level_(const Body *b, double slowing, double leg)
{
    if (!b->speed) return 0.;
    Point here = {b->x, b->y}, reach[2];
    contact_travel(b, slowing, leg, reach);
    double line = leaned(b), lean = pelvis_lean(b), level = 0.;
    for (int side = 0; side < 2; side++) {
        Point offset = foot_offset(b, side), base = {b->x+offset.x, b->y+offset.y};
        for (int i = 0; i < 2; i++) {
            Pelvis p = pelvis_turn(b, i ? AT(side)+b->duty : AT(side));
            p.tilt += lean;
            Point hip = hip_at(b, side, here, p);
            Point anchor = own_side(b, (Point){base.x+reach[i].x, base.y+reach[i].y}, side, here, line, 0.);
            level = MAX(level, HIP*b->height+BOOT_SOLE+hip_rise(b, side, p)-top(b, hip, anchor, b->facing, 0., leg));
        }
    }
    return MIN(LOWEST_HIPS*b->height, level);
}

static double rising_speed_(const Body *b)       /* -1 for None */
{
    double speed = b->speed;
    if (NONE(b->rise[0]) || b->hops || !speed) return -1.;
    double time = b->period/2, contact = b->duty*b->period;
    if (contact >= time) return -1.;
    double dip = GRAVITY*(time-contact)/2*contact/2;
    if (-b->rise[0]-dip <= 0) return -1.;
    double low = -b->rise[0]-running_level_(b, braking(b), stance_leg(b))-dip;
    if (low <= 0) return -1.;
    while (speed > 0) {
        double period, duty; gait_timing(b, speed, &period, &duty);
        time = period/2; contact = duty*period;
        if (contact >= time || PI/2*time/contact*(1+2*low/(GRAVITY*time*time)) <= LEG_FORCE) return speed;
        speed -= .1;
    }
    return -1.;
}

static double turn_ahead(const Body *b, int side)
{
    double left = NONE(b->aim) ? 0. : remainder(b->aim-b->facing, TAU);
    return side ? MAX(-HIP_ROTATION, MIN(TOE_IN, left)) : MAX(-TOE_IN, MIN(HIP_ROTATION, left));
}

/* (point under the ankle, boot's heading, height over the turf), as rise.py's _foot_path has it when it need not be reachable */
static Point foot_path(const Body *b, int side, double time, double *yaw, double *high_)
{
    const Foot *foot = &b->foot[side];
    Point here = {b->x, b->y}, anchor = {foot->x, foot->y};
    double held = NONE(foot->yaw) ? b->facing : foot->yaw, height = b->height, speed = b->speed;
    if (NONE(foot->lift)) { *yaw = held; *high_ = 0.; return anchor; }
    double s = MIN(1., MAX(0., (b->phase-foot->lift)/(foot->land-foot->lift))), blend = s*s*(3-2*s);
    double round_ = b->facing+turn_ahead(b, side);
    *yaw = held+s*s*(3-2*s)*remainder(round_-held, TAU);
    double rate = rate_of(b, side);
    Point target = landing_point(b, side, here, rate ? (foot->land-b->phase)/rate : 0.);
    double stride = b->long_;
    double turns = NONE(foot->yaw) ? 0. : abs_(remainder(round_-foot->yaw, TAU));
    double sweep = dist(anchor.x-target.x, anchor.y-target.y)+FOOT*height*turns;
    stride += on_the_spot(speed)*MAX(0., sweep-stride);
    double high = SWING_HEIGHT*stride;
    if (!NONE(foot->caught)) high *= MIN(1., (foot->land-foot->lift)/(1-b->duty));
    double early = (high-LANDING_SPEED*stride*(foot->land-foot->lift)/PI)/2;
    double lift = high*sin(PI*s)+early*sin(2*PI*s)+(NONE(foot->caught) ? 0. : foot->caught)*(1-s*s);
    Point line = {anchor.x+blend*(target.x-foot->astray_x-anchor.x), anchor.y+blend*(target.y-foot->astray_y-anchor.y)};
    double wide = HIP_JOINT+on_the_spot(speed)*MIN(1., turns/HIP_ROTATION)*(FEET_STANDING-HIP_JOINT);
    Point beside = own_side(b, line, side, here, leaned(b), wide*sin(PI*s));
    double over = 1.5*dist(line.x-beside.x, line.y-beside.y)*rate/((foot->land-foot->lift)*CROSS_SPEED);
    double away = smooth(s/MAX(.1, MIN(1., over)));
    double z = 0.+lift;
    if (b->hops > 2 && NONE(foot->caught)) {
        Pelvis p = current_pelvis(b);
        double stands = HIP*height+BOOT_SOLE+hip_rise(b, 0, p);
        Point hip = hip_at(b, 0, here, p);
        double meets = reach_(b, hip, hip, b->ahead.x, b->ahead.y, 0., 0., meeting_leg(b))-stands;
        double over_turf = b->rise[0]-meets, since = time-b->hop[2];
        double left = MAX(0., b->rise[1]+sqrt_(MAX(0., pow(b->rise[1], 2.)+2*GRAVITY*over_turf)))/GRAVITY;
        double tucks = !NONE(b->hop[1]) && b->hop[1] ? b->hop[1] : b->rise[0]+JUMP_TUCK*height;
        z += MAX(0., tucks-z)*(smooth(since/HOP_FOLDS)*smooth(left/HOP_FOLDS));
    }
    *high_ = z;
    return (Point){line.x+away*(beside.x-line.x)+blend*foot->astray_x, line.y+away*(beside.y-line.y)+blend*foot->astray_y};
}

static double bounce(const Body *b)
{
    double contact = b->duty*b->period, flight = b->period/2-b->duty*b->period, g = GRAVITY;
    if (!b->speed || flight <= 0) return 0.;
    double since = MIN(part(b->phase-0.), part(b->phase-.5))*b->period;
    if (since < contact) {
        double w = PI/contact, peak = g*PI/2*(flight/contact+1);
        double z = -g*flight/2*since+peak/w*(since-sin(w*since)/w)-g*since*since/2;
        return g*flight*flight/8-z;
    }
    since -= contact+flight/2;
    return g*since*since/2;
}

static double walking_transfer(const Body *b, double leg, double time)
{
    double standing = HIP*b->height+BOOT_SOLE, hold = 0., descent = 0.;
    for (int side = 0; side < 2; side++) {
        const Foot *foot = &b->foot[side];
        int up = !NONE(foot->lift);
        double ahead, weight, land_phase;
        if (up) {
            double s = (b->phase-foot->lift)/(foot->land-foot->lift);
            weight = smooth((s-DESCENT)/(1-DESCENT));
            if (!weight) continue;
            ahead = (foot->land-b->phase)*b->period; land_phase = foot->land;
        } else {
            ahead = !NONE(time) && !NONE(foot->landed) ? -(time-foot->landed) : -INF;
            weight = 1-smooth(-ahead/(LOADING_RESPONSE*b->period));
            if (!weight) ahead = 0.;
            land_phase = b->phase+ahead/b->period;
        }
        Point here = {b->x, b->y}, then = {b->x+b->vx*ahead, b->y+b->vy*ahead}, anchor = {foot->x, foot->y};
        Point point = up ? landing_point(b, side, then, 0.) : anchor;
        double yaw = NONE(foot->yaw) ? b->facing : foot->yaw;
        Pelvis lands = pelvis_turn(b, land_phase), now_ = current_pelvis(b), rhythm = pelvis_turn(b, b->phase);
        Pelvis p = {lands.turn+now_.turn-rhythm.turn, lands.tilt+now_.tilt-rhythm.tilt};
        double need = standing+hip_rise(b, side, p)-top(b, hip_at(b, side, then, p), point, yaw, 0., leg);
        if (up) descent = MAX(descent, weight*need);
        else {
            double now = standing+hip_rise(b, side, now_)-top(b, hip_at(b, side, here, now_), point, yaw, 0., leg);
            hold = MAX(hold, now+weight*MAX(0., need-now));
        }
    }
    return MAX(hold, descent);
}

static double stance_drop_(const Body *b, double time, int bouncing)
{
    double height = b->height, speed = b->speed, standing = HIP*height+BOOT_SOLE, flight = b->period/2-b->duty*b->period;
    double running = speed && flight > 0 ? smooth(flight/(.2*b->period/2)) : 0., slowing = braking(b), level_share = running;
    Point here = {b->x, b->y};
    if (speed) {
        double ahead = MAX(0., sum2(b->vx*b->ahead.x, b->vy*b->ahead.y)/speed);
        level_share = MAX(running, MIN(1., speed)*MAX(slowing, smooth(1-ahead)));
    }
    double leg = stance_leg(b), drop = 0.;
    Pelvis p = current_pelvis(b);
    for (int side = 0; side < 2; side++) {
        const Foot *foot = &b->foot[side];
        int up = !NONE(foot->lift);
        double yaw, lift, weight = 1.;
        Point point = foot_path(b, side, time, &yaw, &lift), hip = hip_at(b, side, here, p);
        int trailing = up && sum2((point.x-hip.x)*b->vx, (point.y-hip.y)*b->vy) < 0;
        double high = top(b, hip, point, yaw, lift, trailing ? straight(b) : leg);
        if (up && on_the_spot(speed)) {
            Point place = landing_point(b, side, here, 0.);
            high += on_the_spot(speed)*MIN(0., top(b, hip, place, yaw, 0., leg)-high);
        }
        double need = standing+hip_rise(b, side, p)-high;
        if (up) {
            double s = MIN(1., MAX(0., (b->phase-foot->lift)/(foot->land-foot->lift)/.3));
            weight = MAX(MAX(1-level_share, slowing), 1-s*s*(3-2*s));
        }
        drop = MAX(drop, weight*need);
    }
    double middle = b->duty*b->share;
    double walk = standing+hip_rise(b, 0, pelvis_turn(b, middle))-b->ankle-leg;
    if (speed && level_share < 1) drop = MAX(drop, (1-level_share)*walking_transfer(b, leg, time));
    double level = 0.;
    if (level_share) {
        level = running_level_(b, slowing, leg);
        level = MAX(0., level-GRAVITY*pow(MAX(0., flight), 2.)/8)+(bouncing ? running*bounce(b) : 0.);
    }
    double soft = SOFT_DROP*MIN(1., speed)*(1-running), other = (1-level_share)*walk+level_share*level;
    double low = soft ? (drop+other+sqrt_((drop-other)*(drop-other)+soft*soft))/2 : MAX(drop, other);
    return MAX(b->low, low);
}

static double leg_room(const Body *b, int side, Point position)
{
    Pelvis p = current_pelvis(b);
    const Foot *foot = &b->foot[side];
    return top(b, hip_at(b, side, position, p), (Point){foot->x, foot->y}, NONE(foot->yaw) ? b->facing : foot->yaw, 0., straight(b))
           -hip_rise(b, side, p)-HIP*b->height-BOOT_SOLE;
}

static double push_off_force(double z, double v, double elapsed, double left, double z1, double v1)
{
    double contact = elapsed+left, s = elapsed/contact, pi = PI, gain = (v1-v+GRAVITY*left)/contact;
    double lift = NONE(z1) ? 0. : (z1-z-v*left+GRAVITY*left*left/2)/(contact*contact);
    double a0 = (1+cos(pi*s))/pi, b0 = (cos(2*pi*s)-1)/(2*pi), a1 = (1-s)*cos(pi*s)/pi+sin(pi*s)/pow(pi, 2.);
    double b1 = (1-s)*cos(2*pi*s)/(2*pi)+sin(2*pi*s)/(4*pow(pi, 2.)), det = a0*b1-a1*b0;
    double skew = s < .7 && !NONE(z1) ? (a0*lift-a1*gain)/det*(1-smooth((s-.4)/.3)) : 0.;
    return (gain-b0*skew)/a0*sin(pi*s)+skew*sin(2*pi*s);
}

static double spring_time(double up, double drive)
{
    double fall = SPRINGS[0]*GRAVITY;
    return up/sqrt_(1+drive/fall)*(1/fall+1/drive)+up/drive;
}
static double spring_drive(double up, int feet, double height, double speed)
{
    double drive = MAX(SPRINGS[feet]*GRAVITY, up*up/2/(SPRING_DIP*height));
    while (speed > WALKS_IN && drive < (LEG_FORCE-1)*GRAVITY && spring_time(up, drive)*speed > SPRING_TRAVEL) drive *= 1.1;
    return drive;
}

/* Seconds a planted runner's foot is still down (step_rise's left). */
static double stays(const Body *b, int side, double ahead, double behind, int low)
{
    const Foot *foot = &b->foot[side];
    Point offset = foot_offset(b, side), hip = {b->x+offset.x, b->y+offset.y};
    double back = -sum2((foot->x-hip.x)*b->vx, (foot->y-hip.y)*b->vy)/b->speed, share = contact_share(b, side);
    double far_ = behind+(share-1)*(ahead+behind), reaches = (far_-back)/b->speed;
    return MAX(1./240, low ? reaches : MIN(reaches, part(AT(side)+share*b->duty-b->phase)*b->period));
}

double running_level(const double *in, double slowing, double leg)
{
    Body b;
    return ready(in, &b) ? running_level_(&b, slowing, leg) : NAN;
}

double rising_speed(const double *in)
{
    Body b;
    return ready(in, &b) ? rising_speed_(&b) : NAN;
}

double stance_drop(const double *in, double time, int bouncing)
{
    Body b;
    return ready(in, &b) ? stance_drop_(&b, time, bouncing) : NAN;
}

/* ``out``: (height, speed, force, height aimed for or None). Returns whether it could. */
int step_rise(const double *in, const double *rise, double time, double dt, double floats, double *out)
{
    Body body, *b = &body;
    if (!ready(in, b)) return 0;
    double z = rise[0], v = rise[1], was = rise[2], aim = rise[3], speed = b->speed, period = b->period, duty = b->duty, height = b->height;
    int planted[2], feet = 0;
    for (int side = 0; side < 2; side++) if (NONE(b->foot[side].lift)) planted[feet++] = side;
    out[3] = NAN;
    if (!feet) { out[0] = z+v*dt-GRAVITY*dt*dt/2; out[1] = v-GRAVITY*dt; out[2] = 0.; return 1; }
    double running = speed ? smooth((period/2-duty*period)/(.2*period/2)) : 0., force = 0.;
    int springs = b->hops == 2;
    Point here = {b->x, b->y}, next = {b->x+b->vx*dt, b->y+b->vy*dt};
    if (running < 1) {
        double target = out[3] = -stance_drop_(b, time, 0);
        double rate = NONE(aim) ? v : MAX(-VAULT_SPEED, MIN(VAULT_SPEED, (target-aim)/dt));
        double walking = GRAVITY+VAULT_RATE*(VAULT_RATE*(target-z)+2*(rate-v)), room[2];
        for (int i = 0; i < feet; i++) {
            double left = leg_room(b, planted[i], next)-z;
            room[i] = leg_room(b, planted[i], here);
            double closing = MIN(0., left-(room[i]-z))/dt;
            walking = MIN(walking, GRAVITY+(closing+sqrt_(2*GRAVITY*MAX(0., left))-v)/dt);
        }
        if (springs) {
            int pushing = feet;
            double space = feet == 2 ? MIN(room[0], room[1]) : room[0];
            if (speed > WALKS_IN) {
                double on[2];
                for (int i = 0; i < feet; i++) on[i] = sum2(b->foot[planted[i]].x*b->vx, b->foot[planted[i]].y*b->vy);
                space = feet == 2 && on[1] > on[0] ? room[1] : room[0]; pushing = 1;
            }
            space -= z;
            double off = b->hop[0], up = sqrt_(MAX(1., pow(off, 2.)-2*GRAVITY*MAX(0., space+z))), most = spring_drive(off, pushing, height, speed);
            double needs = space > 0 ? (up*up-v*v)/2/space : INF;
            int drives = needs <= 1.1*most || v > .8*up || (was > 1.5 && v > 0) || z < -SPRING_DIP*height;
            walking = GRAVITY+(drives ? MIN(MIN(needs, 1.5*most), (up-v)/dt) : -SPRINGS[0]*GRAVITY);
        }
        force += (1-running)*walking;
    }
    if (running) {
        double leg = stance_leg(b), slowing = braking(b), on[2];
        Point reach[2]; contact_travel(b, slowing, leg, reach);
        for (int i = 0; i < 2; i++) on[i] = abs_(sum2(reach[i].x*b->vx, reach[i].y*b->vy))/speed;
        double ahead = on[0], behind = on[1];
        Body lower = *b; lower.rise[0] = z; lower.rise[1] = v;
        double rising = rising_speed_(&lower);
        int low = rising != -1. && rising != speed, side = planted[0];
        double remaining = stays(b, side, ahead, behind, low);
        if (feet == 2) {
            double second = stays(b, 1, ahead, behind, low);
            if (second > remaining) { side = 1; remaining = second; }
        }
        const Foot *foot = &b->foot[side], *other = &b->foot[!side];
        double elapsed = NONE(foot->landed) ? (ahead+behind)/speed-remaining : time-foot->landed;
        elapsed = MIN((ahead+behind)/speed, MAX(dt/2, elapsed));
        double flight = NONE(other->lift) ? 0. : MIN(MAX_FLIGHT, MAX(0., (other->land-b->phase)*period-remaining)), usual = (.5-duty)*period;
        if (low && NONE(other->lift)) flight = MIN(MAX_FLIGHT, usual);
        if (floats) flight = MIN(MAX_FLIGHT, MAX(.03, flight+floats));
        double level = -running_level_(b, slowing, leg), off = MAX(GRAVITY*flight/2, springs ? b->hop[0] : 0.);
        double thrust = push_off_force(z, v, elapsed, remaining, springs ? NAN : level, off);
        double fastest = off+MAX(0., level-z)*(low ? MAX(VAULT_RATE/E, 1/MAX(usual, flight)) : VAULT_RATE/E);
        force += running*MIN(thrust, GRAVITY+(fastest-v)/dt);
    }
    force = MAX(0., MIN(LEG_FORCE*GRAVITY*feet, force));
    double a = force-GRAVITY;
    out[0] = z+v*dt+a*dt*dt/2; out[1] = v+a*dt; out[2] = force/GRAVITY;
    return finite_(out[0]) && finite_(out[1]) && finite_(out[2]);
}
