/* A hand on its wrist, in C: move_wrist of hands.py and what it calls there,
 * each under its own name. That explains each rule and is the version to change
 * first; this one must give the same bits, so the order of every sum follows it. */
#include "pymath.h"

typedef struct { double x, y, z; } Vector;
typedef struct { Vector along, back, thumb; } Frame;
#define DOT(a,b) sum3((a).x*(b).x, (a).y*(b).y, (a).z*(b).z)
#define EACH(e) (Vector){ ({ enum { k = 0 }; e; }), ({ enum { k = 1 }; e; }), ({ enum { k = 2 }; e; }) }
#define K(v) (((const double *)&(v))[k])        /* a vector's k-th, in EACH */

static double length(Vector v) { return norm(&v.x, 3); }
static double apart(Vector a, Vector b) { return length(EACH(K(a)-K(b))); }
static Vector unit(Vector v) { double size = length(v); return EACH(K(v)/size); }
static Vector square(Vector v, Vector along) { double on = DOT(v, along); return EACH(K(v)-on*K(along)); }
static Vector cross(Vector a, Vector b) { return (Vector){a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }

static Frame forearm_frame(const Vector *joints, int right, Vector forward, double twist)
{
    static const Vector up = {0., 0., 1.};
    Vector along = unit(EACH(K(joints[2])-K(joints[1]))), upper = unit(EACH(K(joints[1])-K(joints[0])));
    Vector thumb = unit(square(EACH(-K(upper)+.5*(K(forward)+K(up))), along));
    Vector back = right ? cross(along, thumb) : cross(thumb, along);
    double c = cos(twist), s = sin(twist);
    return (Frame){along, EACH(c*K(back)+s*K(thumb)), EACH(c*K(thumb)-s*K(back))};
}

static Vector hand_way(const Frame *f, const double *bend)
{
    double angle = norm(bend, 2);
    if (!angle) return f->along;
    double c = cos(angle), s = sin(angle)/angle;
    return EACH(c*K(f->along)+s*(bend[0]*K(f->back)+bend[1]*K(f->thumb)));
}

static void hand_bend(const Frame *f, Vector way, double *bend)
{
    double on = DOT(way, f->along), back = DOT(way, f->back), tilt = DOT(way, f->thumb), off = dist(back, tilt), angle = atan2(off, on);
    bend[0] = off > 1e-9 ? angle*back/off : 0.; bend[1] = off > 1e-9 ? angle*tilt/off : 0.;
}

/* Whether the turf bends ``way``. */
static int off_turf(Vector *way, Vector wrist, double thick, double long_, Vector forward)
{
    double least = MAX(-1., MIN(1., (thick-wrist.z)/long_));
    if (way->z >= least) return 0;
    double along = way->x*forward.x+way->y*forward.y;
    double more = sqrt_(MAX(0., along*along+1-least*least-pow(way->x, 2.)-pow(way->y, 2.)))-along;
    *way = (Vector){way->x+more*forward.x, way->y+more*forward.y, least};
    return 1;
}

static double hand_reach(double curl)
{
    const double *low = CURLS[curl < .5 ? 0 : 1], *high = CURLS[curl < .5 ? 1 : 2];
    double share = curl < .5 ? 2*curl : 2*curl-1, at = KNUCKLES, turned = 0., most = KNUCKLES;
    for (int i = 0; i < 3; i++) {
        turned += (low[i]+share*(high[i]-low[i]))*(PI/180);
        at += FINGERS[2][i]*cos(turned); most = MAX(most, at);
    }
    return HAND_LENGTH*most+HAND_THICK*MIN(1., 2*curl)*.4;
}

static double near_(double now, double goal, double up, double down, double dt) { return MAX(now-down*dt, MIN(now+up*dt, goal)); }

typedef struct { double bend[2], twist, curl, spread, tense; Vector way, rate, rest, at, goes; } Wrist;

/* A wrist (``way`` not a number: not held yet) a tick later; 0 if Python is to see to it. */
int move_wrist(const Wrist *was, const Vector *joints, const double *body, const double *wants, int right, double dt, Wrist *out)
{
    double height = body[0]; Vector forward = {body[1], body[2], body[3]}, at = joints[2];
    Wrist now = *was;
    now.twist = near_(was->twist, MAX(-TWIST, MIN(TWIST, wants[0])), TWISTS, TWISTS, dt);
    now.tense = near_(was->tense, wants[4], TENSES, EASES, dt);
    now.curl = near_(was->curl, wants[3], CLOSES, CLOSES, dt); now.spread = near_(was->spread, wants[5], CLOSES, CLOSES, dt);
    Frame frame = forearm_frame(joints, right, forward, now.twist);
    Vector rest = now.rest = hand_way(&frame, wants+1);
    now.at = at;
    if (NONE(was->way.x)) { now.bend[0] = wants[1]; now.bend[1] = wants[2]; now.way = rest; *out = now; return finite_(rest.x+rest.y+rest.z); }
    Vector goes = now.goes = EACH((K(at)-K(was->at))/dt);
    double held = HAND_HELD[0]+(HAND_HELD[1]-HAND_HELD[0])*now.tense;
    double damped = 2*sqrt_(held)*(HAND_DAMPING[0]+(HAND_DAMPING[1]-HAND_DAMPING[0])*now.tense);
    Vector jolt = EACH((K(was->goes)-K(goes))/dt/(HAND_SWINGS*height));
    Vector push = square(EACH(K(jolt)+held*(K(rest)-K(was->way))-damped*(K(was->rate)-(K(rest)-K(was->rest))/dt)), was->way);
    Vector rate = EACH(K(was->rate)+K(push)*dt);
    double fast = length(rate);
    if (fast > WRIST_RATE) rate = EACH(K(rate)*WRIST_RATE/fast);
    Vector way = unit(EACH(K(was->way)+K(rate)*dt)), free_ = way;
    hand_bend(&frame, way, now.bend);
    double over = dist(now.bend[0]/WRIST_RANGE[now.bend[0] < 0], now.bend[1]/WRIST_RANGE[2+(now.bend[1] < 0)]);
    if (over > 1) { now.bend[0] /= over; now.bend[1] /= over; way = hand_way(&frame, now.bend); }
    double thick = HAND_THICK*height;
    if (off_turf(&way, at, thick, hand_reach(now.curl)*height-thick, forward)) hand_bend(&frame, way, now.bend);
    if (way.x != free_.x || way.y != free_.y || way.z != free_.z)
        rate = apart(way, was->way) < WRIST_RATE*dt ? EACH((K(way)-K(was->way))/dt) : (Vector){0., 0., 0.};
    now.way = way; now.rate = square(rate, way);
    *out = now;
    return finite_(now.way.x+now.way.y+now.way.z+now.rate.x+now.rate.y+now.rate.z);
}
