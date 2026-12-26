#include "body/upper.hpp"
#include "constants.hpp"

Frame forearm_frame(const Joints &arm, Side side, V2 forward, double twist)
{
    const V3 along = unit(arm.wrist-arm.elbow), upper = unit(arm.elbow-arm.shoulder);
    // Untwisted the thumb is on the side the elbow bends to. A straight arm bends no way: the straighter, the more it points ahead, or up.
    const V3 thumb = unit(across(.5*raised(forward, 1)-upper, along)), back = sign(side)*cross(thumb, along);
    const double c = std::cos(twist), s = std::sin(twist);
    return {along, c*back+s*thumb, c*thumb-s*back};
}

// How far from the wrist the furthest of a hand is (share of stature), its fingers curled so far.
static double hand_reach(double curl)
{
    const double *low = CURLS+(curl < .5 ? 0 : 3), *high = low+3, share = curl < .5 ? 2*curl : 2*curl-1, *finger = FINGERS+6;
    double at = KNUCKLES, turned = 0, most = KNUCKLES;
    for (int i = 0; i < 3; i++) { turned += (low[i]+share*(high[i]-low[i]))*PI/180; at += finger[i]*std::cos(turned); most = std::max(most, at); }
    return HAND_LENGTH*most+THICK[2*HAND]*std::min(1., 2*curl)*.4;
}

// Where a hand bent (back, to the thumb) points, and how one that points there is bent.
static V3 hand_way(const Frame &f, V2 bend)
{
    const double angle = size(bend);
    return angle ? std::cos(angle)*f.along+std::sin(angle)/angle*(bend.x*f.back+bend.y*f.thumb) : f.along;
}
static V2 hand_bend(const Frame &f, V3 way)
{
    const V2 to = {dot(way, f.back), dot(way, f.thumb)}; const double off = size(to);
    return off > 1e-9 ? (std::atan2(off, dot(way, f.along))/off)*to : V2{0, 0};
}
// How far past the edge of what a wrist bends: 1 is on it.
static double over(V2 bend) { return size(V2{bend.x/WRIST_RANGE[bend.x < 0], bend.y/WRIST_RANGE[2+(bend.y < 0)]}); }

// The same unless the turf is there: then flat enough on it, the fingers going ``forward``.
static bool off_turf(V3 &way, double high, double length, double radius, V2 forward)
{
    const double least = std::clamp((radius-high)/length, -1., 1.);
    if (way.z >= least) return false;
    const double along = dot(flat(way), forward), more = std::sqrt(std::max(0., along*along+1-least*least-dot(flat(way), flat(way))))-along;
    way = raised(flat(way)+more*forward, least);
    return true;
}

Bar place_hand(const Joints &arm, Side side, double height, V2 forward, double radius, const Wrist &wrist)
{
    const double length = hand_reach(wrist.curl)*height-radius;
    V3 way = hand_way(forearm_frame(arm, side, forward, wrist.twist), wrist.bend);
    off_turf(way, arm.wrist.z, length, radius, forward);
    return {arm.wrist, arm.wrist+length*way, radius, 0};
}

Hold lay_hand(const Joints &arm, Side side, V2 forward, V3 palm, V3 fingers)
{
    const Frame f = forearm_frame(arm, side, forward, 0); const V3 up = across(fingers-palm, f.along);
    const double twist = std::clamp(std::atan2(dot(up, f.thumb), dot(up, f.back)), -FOREARM_TWIST, FOREARM_TWIST);
    const V2 bend = hand_bend(forearm_frame(arm, side, forward, twist), fingers);
    return {twist, (1/std::max(1., over(bend)))*bend};
}

// A wrist a tick later. The hand has its own weight: it is left behind as the forearm swings, and muscles, stiffer the more they
// are tensed, bring it back to where it is wanted.
void move_wrist(Carried &w, const Joints &arm, Side side, double height, V2 forward, const Holding &wants, double dt)
{
    const auto near = [dt](double &now, double goal, double up, double down) { now = std::max(now-down*dt, std::min(now+up*dt, goal)); };
    near(w.wrist.twist, std::clamp(wants.hold.twist, -FOREARM_TWIST, FOREARM_TWIST), TWISTS, TWISTS); near(w.tense, wants.tense, TENSES, RELAXES);
    near(w.wrist.curl, wants.curl, CLOSES, CLOSES); near(w.spread, wants.spread, CLOSES, CLOSES);
    const Frame f = forearm_frame(arm, side, forward, w.wrist.twist); const V3 rest = hand_way(f, wants.hold.bend), rested = w.rest, was_at = w.at, was = w.way;
    w.rest = rest; w.at = arm.wrist;
    if (!given(was.x)) { w.wrist.bend = wants.hold.bend; w.way = rest; return; }
    const V3 goes = (1/dt)*(w.at-was_at);
    const double held = HAND_HELD[0]+(HAND_HELD[1]-HAND_HELD[0])*w.tense, damped = 2*std::sqrt(held)*(HAND_DAMPING[0]+(HAND_DAMPING[1]-HAND_DAMPING[0])*w.tense);
    // What the wrist's own jolt does to it, and its muscles (they carry its weight already where it rests).
    const V3 jolt = (1/(dt*HAND_SWINGS*height))*(w.goes-goes), push = across(jolt+held*(rest-was)-damped*(w.rate-(1/dt)*(rest-rested)), was);
    V3 rate = w.rate+dt*push; const double fast = size(rate);
    if (fast > WRIST_RATE) rate = (WRIST_RATE/fast)*rate;
    V3 way = unit(was+dt*rate); bool stopped = false;
    // The joint stops it at the edge of its range, the turf above itself.
    V2 now = hand_bend(f, way);
    if (const double past = over(now); past > 1) { now = (1/past)*now; way = hand_way(f, now); stopped = true; }
    const double radius = THICK[2*HAND]*height;
    if (off_turf(way, w.at.z, hand_reach(w.wrist.curl)*height-radius, radius, forward)) { now = hand_bend(f, way); stopped = true; }
    if (stopped) rate = apart(way, was) < WRIST_RATE*dt ? (1/dt)*(way-was) : V3{0, 0, 0};
    w.wrist.bend = now; w.way = way; w.rate = across(rate, way); w.goes = goes;
}

extern "C" void body_move_wrist(Carried *wrist, const Joints &joints, int side, double height, const double *forward, const Holding &held, double dt)
{
    move_wrist(*wrist, joints, Side(side), height, {forward[0], forward[1]}, held, dt);
}
