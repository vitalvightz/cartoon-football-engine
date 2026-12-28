// Body shape while falling, sliding and lying.
#include "constants.hpp"
#include "physics/person.hpp"

static double ease(double x) { return smooth(x); }

double Jump::height(double time) const
{
    const double t = time-launched_at;
    return t < 0 || t >= 2*speed/GRAVITY ? 0 : std::max(0., speed*t-GRAVITY*t*t/2);
}

double Dive::up(double time, double start, double end) const { return ease(((time-rising_at())/rising()-start)/(end-start)); }
// 1 while a fallen body's hips are down, 0 once it stands: off its front they come up before its trunk, off its back after it.
double Dive::hips(double time) const { if (slide()) return 1-up(time, .25, 1); const double back = (1-front)/2; return 1-up(time, .3*back, .75+.25*back); }
double Dive::loose(double time) const
{
    const double down = settled_at()-landing_at;
    return ease((time-landing_at+down/2)/(1.5*down))*(1-up(time, 0, .45));
}
double Dive::saves(double time, double late) const { return ease((time-alert-late)/(ARM_SAVE*slow))*(1-up(time, .35, .8)); }
double Dive::angle(double time) const
{
    if (falls) {
        const double takes = landing_at-launched_at, down = (time-launched_at)/takes, tip = std::min(tips*takes, 2*TOPPLED), back = (1-front)/2;
        const double over = down < 1 ? tip*std::max(0., down)+(TOPPLED-tip)*square(std::max(0., down)) : PI/2-(PI/2-TOPPLED)*square(std::max(0., 1-(down-1)*2));
        return over*(1-up(time, .25*(1-back), 1-.5*back))-back*BOW*up(time, .2, .6)*(1-up(time, .6, 1));
    }
    const double flight = std::min(std::max(0., time-launched_at), landing_at-launched_at), over = std::min(PI/2, flight*rotation_rate);
    return slide() ? over*(1-up(time, .35, 1)) : over*share((ready_at()-time)/(slides ? std::min(recovery, rising()) : recovery));
}
// It sits up and bows over its feet before its hips leave the turf, as off its back after a fall.
double Dive::trunk(double time) const
{
    return time < rising_at() ? angle(time)*recline : PI/2*recline*(1-up(time, 0, .55))-BOW*up(time, .1, .55)*(1-up(time, .55, 1));
}
V3 Dive::foot(Side side, V2 at, double time) const
{
    const V3 stood = feet[2*side], swings = feet[2*side+1];
    if (!::given(swings.x)) return stood;
    const double t = time-launched_at, on = SWINGS_ON*(1-std::exp(-t/SWINGS_ON));
    return stood+on*swings+raised(at, -GRAVITY*t*t/2);
}

static V3 leant(V3 v, V2 way, double angle)             // turned over that way
{
    const double c = std::cos(angle), s = std::sin(angle), along = dot(flat(v), way);
    return raised(flat(v)+(along*(c-1)+v.z*s)*way, v.z*c-along*s);
}

double Posed::hip_centre() const { return HIP_CENTRE*p.height; }
V3 Posed::rotated(V3 v, double time, bool inverse, double share) const
{
    const Dive &d = p.dive;
    return leant(v, d.direction, (d.angle(time)+d.tipped*(1-d.up(time, 0, .4)))*(inverse ? -share : share));
}
V3 Posed::slid(V3 v, bool inverse) const
{
    const Dive &d = p.dive; const double low = SLIDE_TRUNK[0], high = SLIDE_TRUNK[1], side = d.leading() == LEFT ? 1 : -1;
    const double roll = SLIDE_ROLL*(d.trail == 0 ? share((d.recline-low)/(high-low)) : 0)*laid;
    const V2 onto = side*leftwards(d.direction);        // the side of the folded leg: its front turns that way
    return inverse ? leant(leant(v, onto, -roll), d.direction, -d.trunk(p.time)) : leant(leant(v, d.direction, d.trunk(p.time)), onto, roll);
}
V3 Posed::stood(V3 point, double shift) const
{
    const V3 hip = raised(p.at, hip_centre());
    return hip+rotated(point-hip-V3{0, 0, shift}, p.time, true);
}

// How far it still needs its arms about itself, for the speed it rolls at.
static double rolls(const Person &p) { return ease((std::abs(p.spin)-TUCKS[0])/(TUCKS[1]-TUCKS[0])); }

double nursing(const Person &p)
{
    return given(p.hurt.part) ? ease((p.time-std::max(p.dive.settled_at(), p.hurt.at))/(ARM_SAVE*p.dive.slow))*(1-p.dive.up(p.time, 0, .3))*(1-rolls(p)) : 0;
}

Lying lying_leg(const Posed &b, Side side)
{
    const Person &p = b.p; const Dive &d = p.dive; const double flat_ = std::cos(d.tipped);
    const double prone = dot(b.forward, d.direction)*flat_, upper = (1+sign(side)*dot(b.right, d.direction)*flat_)/2, more = (1+sign(side)*d.bent)/2;      // upper 1: this leg's side is up
    const double shares[] = {square(std::max(0., prone)), square(std::max(0., -prone)), 1-prone*prone}, first[] = {more, more, upper};
    double bend[2] = {0, 0};                            // thigh, knee
    for (int lies = 0; lies < 3; lies++) for (int i : {0, 1}) {
        const double *leg = LIES+4*lies;
        bend[i] += shares[lies]*(first[lies]*leg[i]+(1-first[lies])*leg[2+i])*PI/180;
    }
    double &thigh = bend[0], &knee = bend[1];
    const double t = std::max(0., p.time-d.landing_at), rate = 2*TOPPLED/(d.landing_at-d.launched_at);
    knee += shares[0]*std::max(0., (more*FALLEN_SHINS[0]+(1-more)*FALLEN_SHINS[1])*PI/180+rate*t-SHIN_DROP/2*t*t);
    thigh += shares[1]*std::max(0., rate*t-LEG_DROP/2*t*t);
    if (given(p.hurt.part) && p.hurt.part >= AT_FOOT && p.hurt.part <= AT_THIGH && p.hurt.side == side) {
        // It draws the leg that hurts up to its hands.
        const double held = nursing(p)*(1-.5*shares[0]);
        for (int i : {0, 1}) bend[i] += held*(NURSED[i]*PI/180-bend[i]);
    }
    const double curl = d.curl*d.loose(p.time)*(1-.5*shares[0]);        // no further than the turf under it lets the knees
    for (int i : {0, 1}) bend[i] += curl*((more*CURLED[i]+(1-more)*CURLED[2+i])*PI/180-bend[i]);
    const V2 joint = p.height*THIGH*V2{std::sin(thigh), -std::cos(thigh)};
    return {joint, joint+p.height*SHIN*V2{std::sin(thigh-knee), -std::cos(thigh-knee)}};
}

double fall_shift(const Posed &b, const Solid &s)
{
    // How far a falling body's hips are above (below: negative) standing: its legs give way at a steady rate until trunk
    // or hips meet the turf.
    const Person &p = b.p; const Dive &d = p.dive; const double t = p.time-d.launched_at, takes = d.landing_at-d.launched_at, hip = b.hip_centre();
    double rests = -FAR;
    const V3 centre = raised(p.at, hip);
    for (const Bar *bone : {&s.head, &s.neck, s.trunk, s.trunk+1, s.trunk+2, s.trunk+3, &s.shoulders}) for (V3 end : {bone->one, bone->other})
        rests = std::max(rests, bone->radius-hip-(d.slide() ? b.slid(end-centre) : b.rotated(end-centre, p.time)).z);
    if (d.curl) {
        // Curled up, it goes over on its knees and feet as well.
        double low = FAR;
        for (Side side : {LEFT, RIGHT}) { const Lying leg = lying_leg(b, side); for (V2 at : {leg.knee, leg.ankle}) low = std::min(low, b.rotated(raised(at.x*b.forward, at.y), p.time).z); }
        rests += d.curl*d.loose(p.time)*std::max(0., .02*p.height-hip-low-rests);
    }
    const double rise = p.gait.rises() ? p.gait.rise.v : 0;
    return std::max(rests, std::min(0., rise*t-FALL_DROP*p.height*square(t/takes)))*d.hips(p.time)+d.over;
}

// The point ``share`` of the way from ``one`` to ``other`` for a hand that goes round in front of its shoulder: straight
// through it the elbow would flip over.
static V3 round_front(V3 shoulder, V3 one, V3 other, double share, V2 forward)
{
    const V3 a = one-shoulder, b = other-shoulder; const double near = std::max(1e-6, size(a)), far = std::max(1e-6, size(b));
    const V3 way = (square(1-share)/near)*a+raised((2*share*(1-share))*forward, 0)+(square(share)/far)*b;
    return shoulder+((near+share*(far-near))/std::max(1e-6, size(way)))*way;
}

// Where what hurts is, for the left hand or the right, and how thick there; one spot or more.
static Bar sore(const Person &p, const Upper &u, const Leg legs[2], Side hand, bool &one)
{
    const double h = p.height; const Side side = p.hurt.side ? RIGHT : LEFT; const Leg &leg = legs[side]; V3 at = u.head; double thick = .06*h;
    one = false;
    switch (int(p.hurt.part)) {
    case AT_NECK: case AT_HEAD: one = true; break;
    case AT_TORSO: at = u.torso[hand][hand]; thick = .085*h; break;
    case AT_CHEST: at = u.chest[hand]; thick = .09*h; break;
    case AT_FOOT: { const Bar &part = leg.boot[hand ? BOOT_PARTS-1 : 0]; at = middle(part.one, part.other); thick = part.radius; break; }
    case AT_SHIN: at = between(leg.ankle, leg.knee, hand ? .78 : .35); thick = .048*h; break;
    case AT_THIGH: at = between(leg.knee, leg.hip, hand ? .61 : .18); thick = .065*h; break;
    case AT_ARM: at = u.arm[side][hand ? 2 : 0]; thick = (hand ? .037 : .045)*h; break;
    case AT_HAND: at = u.hand[side]; thick = .04*h; one = true; break;
    }
    return {at, at, thick, 0};
}

void fall_arms(const Posed &b, const Upper &u, const Leg legs[2], double shift, bool wanted, Falling out[2])
{
    // Each hand on its way to the turf, where its shoulder comes down.
    const Person &p = b.p; const Dive &d = p.dive; const double h = p.height, time = p.time;
    const V3 hip = raised(p.at, b.hip_centre());
    const double tucks = std::max(d.curl*d.loose(time), rolls(p)), held = nursing(p);
    const V3 front = b.rotated(raised(b.forward, 0), time);
    for (Side side : {LEFT, RIGHT}) {
        const V2 outward = -sign(side)*b.right; const V3 local = u.arm[side][0];
        const V3 shoulder = hip+V3{0, 0, shift}+b.rotated(local-hip, time), aside = b.rotated(raised(outward, 0), time);
        const V2 off = h*((SAVES[0]*std::cos(d.tipped)*std::max(.3, .3-front.z))*d.direction+SAVES[1]*flat(aside)+SAVES[2]*flat(front));
        const double far = size(off), clear = std::sqrt(far*far+std::max(0., square(SAVES_CLEAR*h)-square(shoulder.z-WRIST_OFF*h)))/far;
        const V3 fold = local+raised(h*(TUCKED[0]*b.forward-TUCKED[1]*outward), 0), turf = b.stood(raised(flat(shoulder)+clear*off, WRIST_OFF*h), shift);
        // The turf behind its back is out of reach of an arm it lies on: that one tucks in.
        const double behind = -dot(flat(turf-local), outward+.5*b.forward)/std::max(1e-6, 1.12*apart(turf, local));
        V3 goal = round_front(local, turf, fold, std::max(tucks, ease((behind-.2)/.5)), b.forward);
        if (held && !(p.hurt.part >= AT_ARM && p.hurt.side == side)) {
            // Both hands go to it, one above the other or one either side (a hurt arm holds nothing).
            bool one; const Bar at = sore(p, u, legs, side, one);
            const V3 aim = local-at.one+raised((one*.1*h)*outward, 0);
            goal = round_front(local, goal, at.one+((at.radius+.03*h)/size(aim))*aim, held, b.forward);
        }
        // The side that comes down first reaches first.
        out[side] = {local, !wanted && given(d.hands[side].x) ? local+b.own(d.hands[side]) : goal, d.saves(time, .06*(1+aside.z))};
    }
}

void tuck_head(const Posed &b, Upper &u)
{
    // The head held off the turf by the neck as the body goes over.
    const Person &p = b.p; const Dive &d = p.dive;
    const double angle = NECK_TUCKS*std::sin(d.angle(p.time)+d.tipped)*d.saves(p.time)*(1-.6*ease((p.time-d.settled_at())/.4));
    if (!angle) return;
    const V3 up = trunk_axis(u), neck = middle(u.chest[0], u.chest[1])+(SHOULDER+.01-.76)*p.height*up, away = unit(-across(raised(d.direction, 0), up));
    const double length = apart(u.head, neck);
    u.head = neck+length*unit((std::cos(angle)/length)*(u.head-neck)+std::sin(angle)*away);
}
