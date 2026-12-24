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

Bar place_hand(const Joints &arm, Side side, double height, V2 forward, double radius, const Wrist &wrist)
{
    const double length = hand_reach(wrist.curl)*height-radius, angle = size(wrist.bend);
    const Frame f = forearm_frame(arm, side, forward, wrist.twist);
    V3 way = angle ? std::cos(angle)*f.along+std::sin(angle)/angle*(wrist.bend.x*f.back+wrist.bend.y*f.thumb) : f.along;
    // The turf is there: then flat enough on it, the fingers going forward.
    const double least = std::clamp((radius-arm.wrist.z)/length, -1., 1.);
    if (way.z < least) {
        const double along = dot(flat(way), forward), more = std::sqrt(std::max(0., along*along+1-least*least-dot(flat(way), flat(way))))-along;
        way = raised(flat(way)+more*forward, least);
    }
    return {arm.wrist, arm.wrist+length*way, radius, 0};
}
