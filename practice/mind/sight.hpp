// What eyes and memory can do, and so what he looks at. One currency for all of it: doubt, how unsure he is about where something is.
// Looking takes doubt away, time brings it back, and he turns his eyes to where the doubt that matters to him would shrink most. Nothing says how
// many players he may see or when to look round. Sources and what is only an estimate: docs/PLAYER_INTELLIGENCE_PERCEPTION.md.
#pragma once
#include "mind.hpp"
#include <algorithm>

namespace mind {
constexpr float FIELD = 100*.0174533f;      // rad each side: how far out the eyes notice anything (movement/traits.py)
constexpr float TURNS = (70+35)*.0174533f;  // rad each side of his chest: as far as his neck goes (movement/traits.py), and his eyes beyond it (estimate)
constexpr float EYES = 7;                   // rad/s: how fast eyes and head together swing (estimate: 400 degrees a second; heads alone pass 125 to 300 in a scan)
constexpr float LOOK = .1f;                 // s from one look to the next: how often looks are worked out, not something about people
constexpr float FIXES = .25f;               // s: a look that gets as good a reading as the eyes can give (242 ms, Aksum et al. 2020)
constexpr float KEEPS = 4;                  // s: how a run dies away. Measured in real matches: a man at 18-25 km/h is 4.4 m further on after .9 s and 11.1 m after 2.4 s (practice/real.py)
constexpr float IN_PLACE = 6;               // m: how far a man is from where the shape puts him beside the others, each way (5.8 to 7.4 in seven real matches)

// How wrong one good look is, m^2 each way, for something d away and `off` rad from where he is looking. Distance is judged worse than direction, and both get worse off to the side.
inline float misread(float d, float off, float& along, float& across) {
    along = d*(.01f+.03f*std::min(1.f, off/.175f)+.07f*std::max(0.f, off-.175f)); across = d*(.004f+.05f*off); return .5f*(along*along+across*across);
}
inline float misread(float d, float off) { float a, b; return misread(d, off, a, b); }
// How people change how they are running, m^2/s^3: far more near the ball. With KEEPS it is how far wrong a guess gets in seven real matches, near the ball and far from it, 1, 2 and 3 s
// on: 1.1, 3.2 and 5.5 m for men within 5 m of the ball, .4, 1.5 and 2.8 m for men over 20 m from it (medians, practice/real.py).
inline float wanders(float to_ball) { return 1+3.5f*std::exp(-to_ball/10); }
inline float carries(float t) { return KEEPS*(1-std::exp(-t/KEEPS)); }
void drift(Seen&, float t, float wanders);                 // t s go by without a look: he carries on as he was, and could be further and further from there
float doubt_after(const Seen&, float t, float wanders);    // what drift would make of doubt
void take_place(Seen&, float x, float y, float variance);   // position evidence alone, including place-speed covariance
void take_in(Seen&, float x, float y, float vx, float vy, float misread, float misread_v);      // a new look, weighed against what he already thought
float ball_doubt(const Picture&, float now);
float wandered(const Self&, float adrift);                 // the share of his attention that has gone somewhere else
float takes_in(const Self&, float pressed, float adrift);        // how many things he can follow at once, about
// Where he turns his eyes next. x, y, doubt: where he thinks everyone is now, and how sure.
void drifts_off(Mind&, float luck);                         // once a look. luck: one draw, middling 0, spread 1
void watch(Mind&, const Self&, const float* x, const float* y, const float* doubt, float now);
}
