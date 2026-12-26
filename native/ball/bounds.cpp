// Ground, goal frame and lines.
#include "ball/ball.hpp"

namespace {

// The share of the way at which something going from one number to another passes ``plane``, going up or down.
double passes(double from, double to, double plane, int way)
{
    const double goes = to-from, t = (plane-from)/goes;
    return goes*way > 0 && 0 <= t && t <= 1 ? t : NONE;
}

constexpr double WIDE = GOAL_WIDTH/2+POST_RADIUS, BAR = GOAL_HEIGHT+POST_RADIUS;

}

Hit goal_frame(V3 from, V3 to, bool approaching)
{
    Hit first = {NONE, {}, GOAL_FRAME}; const V3 way = to-from; const double radius = BALL_RADIUS+POST_RADIUS;
    for (double x : {-POST_RADIUS, 105+POST_RADIUS}) {
        if (std::min(from.x, to.x) > x+radius || std::max(from.x, to.x) < x-radius) continue;
        const V3 bars[3][2] = {{{x, 34-WIDE, 0}, {x, 34-WIDE, BAR}}, {{x, 34+WIDE, 0}, {x, 34+WIDE, BAR}}, {{x, 34-WIDE, BAR}, {x, 34+WIDE, BAR}}};
        for (const auto &bar : bars) {
            const V3 along = bar[1]-bar[0], level = (1/size(along))*along; const double length = size(along);
            const auto nearest = [&](V3 p) { return bar[0]+std::clamp(dot(p-bar[0], level), 0., length)*level; };
            // Against the bar as if it had no ends, as far as that is on it; and against the ball at either end.
            const double side = sweep(across(from-bar[0], level), across(to-bar[0], level), {0, 0, 0}, radius), up = given(side) ? dot(from+side*way-bar[0], level) : -1;
            for (double t : {0 <= up && up <= length ? side : NONE, sweep(from, to, bar[0], radius), sweep(from, to, bar[1], radius)}) {
                if (!given(t) || t >= first.share) continue;
                const V3 p = from+t*way, off = p-nearest(p); const double far = size(off);
                if (far && (!approaching || dot(way, off)/far < -1e-12)) { first.share = t; first.normal = (1/far)*off; }
            }
        }
    }
    return first;
}

// The first solid thing it comes to; at once with both, the ground.
Hit impact(V3 from, V3 to)
{
    const double ground = passes(from.z, to.z, BALL_RADIUS, -1); const Hit frame = goal_frame(from, to);
    return given(ground) && !(ground > frame.share) ? Hit{ground, {0, 0, 1}, GROUND} : frame;
}

// All of the ball over the line, between the posts and under the bar.
bool scores(V3 from, V3 to, int team)
{
    const double t = team ? passes(from.x, to.x, -BALL_RADIUS, -1) : passes(from.x, to.x, 105+BALL_RADIUS, 1); const V3 at = from+t*(to-from);
    return given(t) && std::abs(at.y-34) <= GOAL_WIDTH/2-BALL_RADIUS && BALL_RADIUS <= at.z && at.z <= GOAL_HEIGHT-BALL_RADIUS;
}

// Where all of it is first out of play; exactly at a corner, over the end line.
Leaves leaves(V3 from, V3 to)
{
    const double at[] = {passes(from.x, to.x, -BALL_RADIUS, -1), passes(from.x, to.x, 105+BALL_RADIUS, 1), passes(from.y, to.y, -BALL_RADIUS, -1), passes(from.y, to.y, 68+BALL_RADIUS, 1)};
    Leaves first = {NONE, TOUCHLINE, NOWHERE};
    for (int side = 0; side < 4; side++) if (given(at[side]) && !(at[side] >= first.share)) first = {at[side], side > 1 ? TOUCHLINE : scores(from, to, side == X_MIN) ? GOAL : GOAL_LINE, Exit(side)};
    return first;
}
