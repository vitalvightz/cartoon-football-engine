/* The joints of the arms of a body on its feet whose hands have nothing to do, in
 * C: what body_zones of zones.py makes of them, by way of standing_contact_zones,
 * spine, connected_arms, bones and with_hands. Those explain each rule and are the
 * version to change first; this one must give the same bits, so the order of every
 * sum, and what centres and axes round away, follows them. */
#include "body/rise.c"
#include "body/hands.c"

/* UPPER_LAYOUT's rows (ahead, left, up, radius) from the hips up, a side at a time */
enum { ARM, HAND = 3, LOW, HIGH, CHEST, SIDE };

typedef struct {
    double z, posture[2], chest[2], vx, vy, spin, guard, squared, look;
    double arms[4], thrown[2], aloft, air[4], arm_balance, arm_width, shoulder_width, hand;
    struct { double bend[2], twist, curl; } wrists[2];
} Upper;

static double trunk_turn(const Body *b, const Upper *u, double speed)
{
    double across = -tan(b->lean[1])*GRAVITY, rate = across/MAX(1., speed)+on_the_spot(speed)*u->spin;
    return MAX(-TRUNK_ROTATION, MIN(TRUNK_ROTATION, TRUNK_LEAD*rate+u->guard));
}

typedef struct { double angle, elbow, width, spread, fore; } Swing;

static void arm_swing(const Body *b, const Upper *u, double speed, double running, Swing *swing)
{
    /* balance_arms */
    double ahead = tan(b->lean[0]-running*RUNNING_LEAN), across = -tan(b->lean[1]), limit = tan(25*(PI/180));
    double round_ = on_the_spot(speed)*u->spin/FULL_SPIN, turning = MIN(1., MAX(abs_(across)/limit, abs_(round_)));
    double stopping = MIN(1., MAX(0., -ahead)/tan(-BRAKING_LEAN)), scale = BALANCE_ARM*u->arm_balance;
    double left_ = across+limit*round_ > 0 ? .4*turning : turning, right_ = across+limit*round_ > 0 ? turning : .4*turning;
    double out[2] = {scale*MIN(1., MAX(left_, .6*stopping)), scale*MIN(1., MAX(right_, .6*stopping))};
    double angle[2] = {u->arms[0], u->arms[1]}, elbow[2] = {u->arms[2], u->arms[3]}, size = 0., bent = 0.;
    if (u->thrown[0] || u->thrown[1]) {
        double lift = u->air[0], higher = u->air[1], bend = u->air[2], before = u->air[3], air[3] = {0., 0., ARMS_BACK}, held[3];
        ahead = u->thrown[0]; across = u->thrown[1];
        if (!(ahead < 0)) { air[0] = air[1] = lift; air[2] = before+AIR_SWING*MAX(-1., MIN(1., b->rise[1]/AIR_SPEED)); }
        double far_ = dist(ahead, across);
        size = MIN(1., far_);
        for (int i = 0; i < 3; i++) held[i] = (1-u->aloft)*THROWN_ARMS[i]+u->aloft*air[i];
        double away = held[0], near = held[1], right_share = (1-across/far_)/2;
        out[0] = MAX(out[0], size*(away+right_share*(near-away))); out[1] = MAX(out[1], size*(near+right_share*(away-near)));
        if (ahead > 0) { double uneven = size*u->aloft*higher/2; out[0] += uneven; out[1] -= uneven; }
        bent = u->aloft*(ahead > 0);
        for (int i = 0; i < 2; i++) {
            angle[i] += size*(.5+.5*abs_(ahead))*(held[2]-angle[i]);
            elbow[i] += size*(bent*(bend-elbow[i])-(1-bent)*.6*elbow[i]);
        }
    }
    for (int i = 0; i < 2; i++) swing[i] = (Swing){angle[i], elbow[i], u->arm_width*(1-size), u->shoulder_width+out[i], (1-size*bent)*out[i]};
}

/* The middle of two, as a sum over them has it. */
static Vector mean(Vector a, Vector b) { return EACH(sum2(K(a), K(b))/2); }

/* trunk_axis: up the ribs */
static Vector trunk_axis(const Vector *at)
{
    Vector foot = mean(at[HIGH], at[SIDE+HIGH]), chest = mean(at[CHEST], at[SIDE+CHEST]);
    return unit(EACH(K(chest)-K(foot)));
}

/* bounded_lean, then standing_contact_zones from the hips up */
static void stand(const Body *b, const Upper *u, Vector *at)
{
    double lean[2] = {b->lean[0]+u->posture[0], b->lean[1]+u->posture[1]+u->chest[1]-u->chest[0]};
    double most = MAX(1., dist(lean[0]/((lean[0] >= 0 ? 45 : 20)*(PI/180)), lean[1]/(25*(PI/180))));
    lean[0] /= most; lean[1] /= most;
    double angle = norm(lean, 2), c = cos(angle), s = sin(angle), a = lean[0]/angle, across = -lean[1]/angle, h = b->height;
    for (int i = 0; i < 2*SIDE; i++) {
        double ahead = UPPER_LAYOUT[i][0], left = UPPER_LAYOUT[i][1], up = UPPER_LAYOUT[i][2];
        if (angle) {
            double along = ahead*a+(left-0.)*across, delta = along*(c-1)+(up-.55)*s;
            ahead += a*delta; left += across*delta; up = .55+(up-.55)*c-along*s;
        }
        at[i] = (Vector){b->x+h*(ahead*b->ahead.x-left*b->ahead.y), b->y+h*(ahead*b->ahead.y-left*-b->ahead.x), u->z+h*up};
    }
}

/* spine, but for the head */
static void bend_spine(const Body *b, const Upper *u, double turn, Vector *at)
{
    Vector forward = {b->ahead.x, b->ahead.y, 0.}, left = {b->left.x, b->left.y, 0.}, top_ = {0., 0., 1.};
    Vector hips = EACH((K(at[LOW])+K(at[SIDE+LOW]))/2), up = trunk_axis(at), back = unit(square(EACH(-K(forward)), up));
    double ribs = .10, neck = SHOULDER+.01-.55, bend = MAX(0., u->posture[0]);
    double bow = BACK_BENDS/(1-BACK_BENDS/2)*bend/2*ribs*(1-ribs/neck)*b->height;
    Pelvis p = current_pelvis(b);
    double wide = apart(at[LOW], at[SIDE+LOW])/2, ct = cos(p.turn), st = sin(p.turn), cl = cos(p.tilt), sl = sin(p.tilt);
    Vector across = EACH(cl*(ct*K(left)+st*K(forward))+sl*K(top_));
    for (int i = 0; i < 2*SIDE; i++) {
        int part = i%SIDE;
        if (part == LOW) { double w = i < SIDE ? wide : -wide; at[i] = EACH(K(hips)+w*K(across)); continue; }
        double from = part == HIGH ? ribs : part == CHEST ? .21 : .22, share = part == HIGH ? LOW_TWIST : 1.;
        Vector v = EACH(K(at[i])-K(hips)); double high = DOT(v, up), c = cos(share*turn), s = sin(share*turn);
        Vector flat = EACH(K(v)-high*K(up)), side = cross(up, flat);
        double out = bow*MAX(0., (neck-from)/(neck-ribs));
        at[i] = EACH(K(hips)+high*K(up)+c*K(flat)+s*K(side)+out*K(back));
    }
}

typedef struct { Vector elbow, reach, inward; const Vector *at; double lower, height; } Forearm;
static Vector hand_at(const Forearm *f, double turn_in)
{
    double c = cos(turn_in), s = sin(turn_in);
    Vector d = EACH(c*K(f->reach)+s*K(f->inward)); double size = length(d);
    return EACH(K(f->elbow)+f->lower*K(d)/size);
}
static int clear(const Forearm *f, Vector hand)
{
    for (int i = 0; i < 2*SIDE; i++)
        if (i%SIDE >= LOW && !(apart(hand, f->at[i]) > f->height*UPPER_LAYOUT[i][3])) return 0;
    return 1;
}

/* connected_arms' shoulder, elbow and wrist of one arm that only swings */
static void swung(const Body *b, const Vector *at, Vector up, Vector forward, int right, const Swing *w, Vector *joints)
{
    const Vector *arm = at+SIDE*right;
    double h = b->height*UPPER_LAYOUT[HAND][3]/.04, upper = UPPER_ARM*h, sign = SIGN(right), between = apart(at[CHEST], at[SIDE+CHEST]);
    Vector shoulder = EACH(K(arm[ARM])+(SHOULDER-ARM_SPHERE)*h*K(up)+(LAYOUT_SHOULDER-SHOULDER_JOINT)*h*((K(at[SIDE+CHEST])-K(at[CHEST]))/between*sign));
    double along = DOT(forward, up);
    Vector ahead = unit(EACH(K(forward)-along*K(up))), aside = cross(up, ahead);
    aside = EACH(sign*K(aside));
    double sa = sin(w->angle), ca = cos(w->angle), ss = sin(w->spread), cs = cos(w->spread);
    double sf = sin(w->angle+w->elbow), cf = cos(w->angle+w->elbow), so = sin(w->fore), co = cos(w->fore);
    Vector elbow = EACH(K(shoulder)+upper*(cs*(sa*K(ahead)-ca*K(up))+ss*K(aside)));
    Forearm fore = {elbow, EACH(co*(sf*K(ahead)-cf*K(up))+so*K(aside)), EACH(-K(aside)), at, FOREARM*h, b->height};
    double turn_in = w->width*MAX(0., sf);
    Vector wrist = hand_at(&fore, turn_in);
    if (turn_in && !clear(&fore, wrist)) {
        double low = 0., high = turn_in;
        for (int i = 0; i < 14; i++) {
            double mid = (low+high)/2;
            if (clear(&fore, hand_at(&fore, mid))) low = mid; else high = mid;
        }
        wrist = hand_at(&fore, low);
    }
    joints[0] = shoulder; joints[1] = elbow; joints[2] = wrist;
}

/* ``out``: shoulder, elbow and wrist, left then right. Returns whether it could. */
int arms_alone(const double *in, const Upper *u, Vector *out)
{
    Body body, *b = &body; Vector at[2*SIDE]; Swing swing[2];
    if (!ready(in, b)) return 0;
    double speed = dist(u->vx, u->vy), period, duty; gait_timing(b, speed, &period, &duty);
    arm_swing(b, u, speed, running_of(speed, period, duty), swing);
    double turned = trunk_turn(b, u, speed), helps = copysign(MAX(0., abs_(u->look)-NECK_EASY), u->look);
    double shoulders = turned-SHOULDERS_SWING*(swing[0].angle-swing[1].angle)/2+helps;
    shoulders = MAX(-SPINE_TWIST, MIN(SPINE_TWIST, MAX(u->look-NECK_TURN, MIN(u->look+NECK_TURN, shoulders))));
    stand(b, u, at);
    bend_spine(b, u, (1-u->squared)*shoulders, at);
    Vector up = trunk_axis(at), heading = {b->ahead.x, b->ahead.y, 0.}, forward = {cos(b->facing+turned), sin(b->facing+turned), 0.};
    double sum = 0.;
    for (int side = 0; side < 2; side++) {
        Vector *j = out+3*side;
        swung(b, at, up, forward, side, &swing[side], j);
        /* As spheres half way along each bone, then as a bone with its hand, they come back so: */
        Vector high = EACH((K(j[0])+K(j[1]))/2), low = EACH((K(j[1])+K(j[2]))/2);
        j[1] = EACH(2*K(low)-K(j[2])); j[0] = EACH(2*K(high)-K(j[1]));
        Vector centre = EACH((K(j[0])+K(j[1]))/2), axis = EACH((K(j[0])-K(j[1]))/2);
        j[0] = EACH(K(centre)+K(axis)); j[1] = EACH(K(centre)-K(axis));
        double long_ = hand_reach(u->wrists[side].curl)*b->height-u->hand;
        Frame frame = forearm_frame(j, side, heading, u->wrists[side].twist);
        Vector way = hand_way(&frame, u->wrists[side].bend);
        off_turf(&way, j[2], u->hand, long_, heading);
        centre = EACH(K(j[2])+long_/2*K(way)); axis = EACH(-long_/2*K(way));
        j[2] = EACH(K(centre)+K(axis));
        for (int i = 0; i < 3; i++) sum += j[i].x+j[i].y+j[i].z;
    }
    return finite_(sum);
}
