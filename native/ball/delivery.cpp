// Aiming the ball.
#include "ball/ball.hpp"

constexpr double PROBE = 1/60.; constexpr int LONGEST_FLIGHT = 8*60;

// How fast to strike it for it to come down through ``height`` so far away.
double aim_speed(double distance, double direction, double elevation, double height, V3 spin, const World &world)
{
    const V2 way = heading(direction); const V3 up = raised(std::cos(elevation)*way, std::sin(elevation));
    const auto carries = [&](double speed) {
        V3 at = {0, 0, BALL_RADIUS}, velocity = speed*up;
        for (int i = 0; i < LONGEST_FLIGHT; i++) {
            const V3 was = at;
            fly(at, velocity, spin, PROBE, i*PROBE, world);
            if (was.z >= height && height > at.z) return dot(flat(between(was, at, (was.z-height)/(was.z-at.z))), way);
            if (at.z <= BALL_RADIUS) break;
        }
        return 0.;
    };
    double low = 0, high = 35;
    if (carries(high) < distance) return high;
    for (int i = 0; i < 12; i++) { const double speed = (low+high)/2; (carries(speed) < distance ? low : high) = speed; }
    return (low+high)/2;
}

// How far aside and how high a ball struck along ``direction`` is when it is so far out; NaN if it never is.
V2 flight_at(double distance, double speed, double elevation, double side, double top, double rise, double direction, const World &world)
{
    // The wind as it blows seen along the strike.
    World seen = world; const V2 way = heading(direction);
    for (V3 *wind : {&seen.wind, &seen.gust}) *wind = {dot(flat(*wind), way), cross(way, flat(*wind)), wind->z};
    V3 at = {0, 0, rise}, velocity = {speed*std::cos(elevation), 0, speed*std::sin(elevation)};
    for (int i = 0; i < LONGEST_FLIGHT; i++) {
        const V3 was = at;
        fly(at, velocity, {0, top, side}, PROBE, i*PROBE, seen);
        if (at.x >= distance) { const V3 there = between(was, at, (distance-was.x)/(at.x-was.x)); return {there.y, there.z}; }
        if (velocity.x <= 0) break;
    }
    return {NONE, NONE};
}
