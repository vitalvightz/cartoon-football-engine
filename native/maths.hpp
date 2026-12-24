// Small vector and smoothing helpers.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>

constexpr double PI = 3.141592653589793, TAU = 2*PI, NONE = std::numeric_limits<double>::quiet_NaN(), FAR = std::numeric_limits<double>::infinity();

// An optional number that was not given is NaN.
inline bool given(double v) { return !std::isnan(v); }
inline double square(double v) { return v*v; }

// 0 to 1, and the seed moved on: SplitMix64, the same in any language to the last digit.
inline double mix(std::uint64_t &seed)
{
    std::uint64_t z = seed += 0x9E3779B97F4A7C15;
    z = (z^z>>30)*0xBF58476D1CE4E5B9; z = (z^z>>27)*0x94D049BB133111EB;
    return double((z^z>>31)>>11)/9007199254740992.;
}

struct V2 { double x, y; };
struct V3 { double x, y, z; };
inline V2 operator+(V2 a, V2 b) { return {a.x+b.x, a.y+b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x-b.x, a.y-b.y}; }
inline V2 operator*(double s, V2 a) { return {s*a.x, s*a.y}; }
inline double dot(V2 a, V2 b) { return a.x*b.x+a.y*b.y; }
inline double cross(V2 a, V2 b) { return a.x*b.y-a.y*b.x; }
inline double size(V2 a) { return std::sqrt(dot(a, a)); }
inline bool any(V2 a) { return a.x != 0 || a.y != 0; }
inline V3 operator+(V3 a, V3 b) { return {a.x+b.x, a.y+b.y, a.z+b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x-b.x, a.y-b.y, a.z-b.z}; }
inline V3 operator*(double s, V3 a) { return {s*a.x, s*a.y, s*a.z}; }
inline double dot(V3 a, V3 b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
inline double size(V3 a) { return std::sqrt(dot(a, a)); }
inline V2 flat(V3 a) { return {a.x, a.y}; }
inline V3 raised(V2 a, double z) { return {a.x, a.y, z}; }
inline V2 heading(double angle) { return {std::cos(angle), std::sin(angle)}; }
inline V2 leftwards(V2 forward) { return {-forward.y, forward.x}; }

// An angle as -pi to pi; nearly every one is within a turn of that already.
inline double wrapped(double angle)
{
    if (angle > PI) angle -= TAU;
    else if (angle < -PI) angle += TAU;
    return std::abs(angle) <= PI ? angle : std::remainder(angle, TAU);
}

inline double share(double x) { return std::min(1., std::max(0., x)); }        // held within 0 to 1
inline double smooth(double x) { x = share(x); return x*x*(3-2*x); }
// Remainder of a division as Python has it: never negative.
inline double part(double x) { return x-std::floor(x); }
// The larger of two, its corner rounded over about ``e``.
inline double soft_max(double a, double b, double e) { return e ? (a+b+std::sqrt((a-b)*(a-b)+e*e))/2 : std::max(a, b); }

// An offset and its rate after ``dt`` of critically damped return to nothing.
struct Settling { double offset, rate; };
inline Settling settle(double offset, double rate, double dt, double w)
{
    const double decay = std::exp(-w*dt), push = rate+w*offset;
    return {(offset+push*dt)*decay, (rate-w*push*dt)*decay};
}

inline V3 operator-(V3 a) { return {-a.x, -a.y, -a.z}; }
inline V3 cross(V3 a, V3 b) { return {a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
inline V3 unit(V3 a) { return (1/size(a))*a; }
inline V3 across(V3 a, V3 along) { return a-dot(a, along)*along; }       // what of it goes square to a unit vector
inline double apart(V3 a, V3 b) { return size(b-a); }
inline V3 middle(V3 a, V3 b) { return .5*(a+b); }
inline V3 between(V3 a, V3 b, double share) { return a+share*(b-a); }
