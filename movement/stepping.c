/* The movement maths of movement.py in C: step_reacting_player and all it calls,
 * run tick by tick as _movement_samples does. movement.py explains each rule and
 * is the version to change first; this one must give the same bits, so the order
 * of every sum follows it. Anything Python would refuse returns -1, and Python
 * then runs it and says why. NaN stands for None. */
#include <math.h>

#define MIN(a,b) ({ double a_=(a), b_=(b); b_<a_ ? b_ : a_; })   /* as Python picks them */
#define MAX(a,b) ({ double a_=(a), b_=(b); b_>a_ ? b_ : a_; })
#define NONE(x) __builtin_isnan(x)
#define finite_(x) __builtin_isfinite(x)
#define sqrt_ __builtin_sqrt
#define abs_ __builtin_fabs
static const double PI=3.141592653589793, TAU=6.283185307179586, SPEED_EPSILON=1e-9, BACK_ACCEL_SHARE=.5, MONITOR_MARGIN=.3;

typedef struct { double x, y, facing, ready, observed, expected, ax, ay, wx, wy; } Intent;
typedef struct { double top, accel, brake, turn_rate, side, back, lateral, falloff, turn_slow, taper, load, coast; } Limits;
typedef struct { double x, y, vx, vy; } State;

static double clamp(double x, double a, double b) { return MAX(a, MIN(b, x)); }

/* math.hypot, which rounds better than C's. */
static double dist(double a, double b)
{
    a = abs_(a); b = abs_(b);
    double most = MAX(a, b), v[2] = {a, b}, sum = 1., f1 = 0., f2 = 0.;
    int e;
    if (!finite_(a) || !finite_(b)) return hypot(a, b);
    if (most == 0.) return 0.;
    frexp(most, &e);
    if (e < -1023) return 0x1p-1022*dist(a/0x1p-1022, b/0x1p-1022);
    double scale = ldexp(1., -e);
    for (int i = 0; i < 2; i++) {
        double x = v[i]*scale, hi = x*x, s = sum+hi;
        f1 += fma(x, x, -hi); f2 += (sum-s)+hi; sum = s;
    }
    double h = sqrt_(sum-1.+(f1+f2)), hi = -h*h, s = sum+hi;
    f1 += fma(-h, h, -hi); f2 += (sum-s)+hi; sum = s;
    h += (sum-1.+(f1+f2))/(2.*h);
    return h/scale;
}

static double yaw_rate_limit(double speed) { return (speed < 1 ? 360 : speed < 4 ? 270 : 180)*(PI/180.); }

static double excess(double v, double room, double taper, double sq, double start, double scale, double dt)
{
    return log(start/(1-taper*v*v/sq))/scale+v*dt/2-room;
}

static double tapered_speed(double room, double passing, double brake, double taper, double top, double dt)
{
    double sq = top*top, start = 1-taper*MIN(1., passing*passing/sq), scale = 2*taper*brake/sq;
    if (excess(0., room, taper, sq, start, scale, dt) >= 0) return 0.;
    double v = MIN(top, sqrt_(MAX(0., sq/taper*(1-start*exp(-scale*room)))));
    for (int i = 0; i < 6; i++) {
        double error = excess(v, room, taper, sq, start, scale, dt);
        if (error <= 0) break;
        v = MAX(0., v-error/(v/(brake*(1-taper*v*v/sq))+dt/2));
    }
    return v;
}

static State coasting(State p, double dt, double nvx, double nvy)
{
    if (dist(nvx, nvy) < SPEED_EPSILON) nvx = nvy = 0.;
    double nx = clamp(p.x+(p.vx+nvx)*dt/2, 0, 105), ny = clamp(p.y+(p.vy+nvy)*dt/2, 0, 68);
    if ((nx == 0 && nvx < 0) || (nx == 105 && nvx > 0)) nvx = 0.;
    if ((ny == 0 && nvy < 0) || (ny == 68 && nvy > 0)) nvy = 0.;
    return (State){nx, ny, nvx, nvy};
}

static double braking(double v, double brake, double taper, double top)
{
    return NONE(taper) ? brake : brake*(1-taper*pow(MIN(1., v/top), 2.));
}

static int step_player(State *p, double tx, double ty, double ax, double ay, double remaining, const Limits *l, double dt, double facing)
{
    double top = l->top, accel = l->accel, brake = l->brake, taper = l->taper;
    int live = !NONE(l->load);
    double load = live ? l->load : 1.;
    if (!finite_(p->x+p->y+p->vx+p->vy+tx+ty+top+accel+brake+dt) || top <= 0 || accel <= 0 || brake <= 0 || dt <= 0) return -1;
    if (dist(p->vx, p->vy) < SPEED_EPSILON) p->vx = p->vy = 0.;
    double x = p->x, y = p->y, vx = p->vx, vy = p->vy, dx = tx-x, dy = ty-y, distance = dist(dx, dy), speed;
    double passing = NONE(ax) ? 0. : dist(ax, ay);
    if (passing && dx*ax+dy*ay <= passing*passing*dt) {
        dx = ax*dt; dy = ay*dt; distance = dist(dx, dy); speed = MIN(top, passing);
    } else {
        double closing = distance ? MAX(0., (vx*dx+vy*dy)/distance) : 0., room = distance-closing*(dt/2+l->coast), reach;
        if (NONE(taper)) {
            double rest = room+passing*passing/(2*brake);
            reach = rest > 0 ? brake*(sqrt_(dt*dt/4+2*rest/brake)-dt/2) : 0.;
        } else {
            if (!(0 < taper && taper < 1)) return -1;
            reach = tapered_speed(room, passing, brake, taper, top, dt);
        }
        speed = MIN(MIN(top, reach), !passing ? distance/dt : INFINITY);
        if (!NONE(remaining) && remaining > dt) speed = MIN(speed, MAX(0., 2*distance/remaining-passing));
    }
    if (!finite_(facing+l->side+l->back) || !(0 < l->side && l->side <= top && 0 < l->back && l->back <= top)) return -1;
    if (distance) {
        double c = cos(facing), s = sin(facing), forward = (dx*c+dy*s)/distance, lateral = (dx*s+dy*-c)/distance;
        speed = MIN(speed, 1/dist(forward/(forward >= 0 ? top : l->back), lateral/l->side));
        accel = accel/dist(forward/(forward >= 0 ? 1. : BACK_ACCEL_SHARE), lateral);
    }
    if (load <= 0) { *p = coasting(*p, dt, vx, vy); return 0; }
    double ux = distance ? dx/distance*speed : 0, uy = distance ? dy/distance*speed : 0;
    double dvx = ux-vx, dvy = uy-vy, current = dist(vx, vy), required;
    if (current) {
        double along = (vx*dvx+vy*dvy)/current, lateral = (vx*dvy-vy*dvx)/current;
        if (along < -current && abs_(lateral) <= SPEED_EPSILON && current/(load*braking(current, brake, taper, top)) < dt) {
            double stop = current/(load*braking(current, brake, taper, top));
            Limits rest = *l;
            rest.accel = accel;
            *p = (State){clamp(x+vx*stop/2, 0, 105), clamp(y+vy*stop/2, 0, 68), 0., 0.};
            return step_player(p, tx, ty, ax, ay, NONE(remaining) ? remaining : remaining-stop, &rest, dt-stop, facing);
        }
        if (along > 0 && !NONE(l->falloff)) {
            double gain = load*accel*MAX(0., 1-pow(current/top, l->falloff))*dt;
            if (along > gain) {
                if (live) {
                    double turn = lateral*(current+gain)/(current+along);
                    dvx += (turn-lateral)*-vy/current; dvy += (turn-lateral)*vx/current; lateral = turn;
                }
                dvx -= (along-gain)*vx/current; dvy -= (along-gain)*vy/current; along = gain;
            }
        }
        double limit = along < 0 ? MIN(load*braking(MAX(0., current-load*braking(current, brake, taper, top)*dt/2), brake, taper, top), current/dt) : load*accel;
        double sideways = NONE(l->lateral) || !l->lateral ? accel : l->lateral;
        required = dist(along ? along/limit : 0., lateral/(load*sideways));
    } else required = dist(dvx, dvy)/(load*accel);
    double fraction = required ? MIN(1, dt/required) : 0;
    *p = coasting(*p, dt, vx+dvx*fraction, vy+dvy*fraction);
    return 0;
}

static double cover_time(double distance, double cap, double accel, double start)
{
    start = MIN(MAX(0., start), cap);
    double ramp = (cap*cap-start*start)/(2*accel);
    if (distance <= ramp) return (sqrt_(start*start+2*accel*distance)-start)/accel;
    return (cap-start)/accel+(distance-ramp)/cap;
}

static double travel_facing(State p, double facing, const Intent *to, const Limits *l, double rate)
{
    double dx = to->x-p.x, dy = to->y-p.y, distance = dist(dx, dy), wx = to->wx-p.x, wy = to->wy-p.y;
    int looks = dist(wx, wy) > SPEED_EPSILON;
    double look = looks ? atan2(wy, wx) : 0.;
    if (distance <= SPEED_EPSILON) return looks ? look : facing;
    double run = atan2(dy, dx);
    if (!looks) return run;
    double along = (p.vx*dx+p.vy*dy)/distance, ux = dx/distance, uy = dy/distance, c = cos(look), s = sin(look);
    double ahead = ux*c+uy*s, across = ux*s+uy*-c;
    double cap = MIN(l->top, 1/dist(ahead/(ahead >= 0 ? l->top : l->back), across/l->side));
    double gain = l->accel/dist(ahead/(ahead >= 0 ? 1. : BACK_ACCEL_SHARE), across);
    double watching = abs_(remainder(look-facing, TAU))/rate+cover_time(distance, cap, gain, along);
    double running = abs_(remainder(run-facing, TAU))/rate+cover_time(distance, l->top, l->accel, along);
    return watching <= running+MONITOR_MARGIN ? look : run;
}

/* One step; ``*on`` says which intent (0 active, 1 pending) is followed after it. */
static int step(State *p, double *facing, const Intent *active, const Intent *pending, int same, double time, double dt, const Limits *l, int *on)
{
    if (!finite_(time+dt) || dt <= 0 || active->ready > time+1e-12 || (pending && pending->observed < active->observed)) return -1;
    double waiting = pending ? clamp(pending->ready-time, 0, dt) : dt;
    for (int part = 0; part < 2; part++) {
        double duration = part ? dt-waiting : waiting;
        const Intent *to = part ? pending : active;
        if (!(duration > 0)) continue;
        double speed = dist(p->vx, p->vy);
        double remaining = NONE(to->expected) ? NAN : to->expected-(part || same ? time+dt-duration : time);
        if (step_player(p, to->x, to->y, to->ax, to->ay, remaining, l, duration, *facing)) return -1;
        double rate = NONE(l->turn_rate) ? yaw_rate_limit(speed) :
                      !NONE(l->turn_slow) ? l->turn_rate/(1+l->turn_slow*pow(MIN(1., speed/l->top), 1.35)) : l->turn_rate;
        if (!(rate > 0) || !finite_(rate)) return -1;
        double heading = NONE(to->wx) ? to->facing : travel_facing(*p, *facing, to, l, rate);
        double turn = remainder(heading-*facing, TAU);
        *facing = remainder(*facing+clamp(turn, -rate*duration, rate*duration), TAU);
        if (!finite_(p->x+p->y+p->vx+p->vy+*facing)) return -1;
    }
    if (pending && pending->ready <= time+dt) *on = 1;
    return 0;
}

/* Runs ``steps`` ticks from ``time``. Rows of (time, x, y, vx, vy, facing, intent)
 * go to ``out``: every one, or only the last. ``same``: 1 if the two intents are
 * equal, 2 if they are one object. Returns how many rows, or -1. */
int movement_run(const double *in, int has_pending, int same, int steps, int every, double *out)
{
    State p = {in[0], in[1], in[2], in[3]};
    double facing = in[4], time = in[5], arrival = in[6], dt = in[7];
    const Intent *active = (const Intent *)(in+8), *pending = has_pending ? active+1 : 0;
    const Limits *l = (const Limits *)(in+28);
    double first = __builtin_floor(time/dt);
    int on = 0, rows = 0;
    for (int i = 0; i < steps; i++) {
        double start = MAX(time, (first+i)*dt), end = MIN(arrival, (first+i+1)*dt);
        if (!(end > start)) continue;
        int next = 0;
        if (step(&p, &facing, active, pending, same == 2, start, end-start, l, &next)) return -1;
        if (next) { active = pending; on = 1; }
        if (next || same) { pending = 0; same = 0; }
        double *row = out+7*(every ? rows : 0);
        row[0] = end; row[1] = p.x; row[2] = p.y; row[3] = p.vx; row[4] = p.vy; row[5] = facing; row[6] = on;
        rows++;
    }
    return every || !rows ? rows : 1;
}
