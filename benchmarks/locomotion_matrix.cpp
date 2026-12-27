// Run matched experiments without Python calls in the tick loop.
#include "movement/player.hpp"
#include <iostream>
#include <limits>

namespace {
constexpr int hz = 240;
constexpr double missing = std::numeric_limits<double>::quiet_NaN();

struct Contact {
    int landed = 0, stance = 0, steps = 0, strides = 0;
    double anchor = 0, length = 0;
};
}

int main()
{
    Player start;
    Limits limits;
    std::cout << "case,t5,t10,t20,t40,peak_kmh,early_kmh,stride_m,steps_hz,contact_ms,brake_m,turn_s,overshoot_m,fall\n";
    std::cout.precision(12);
    for (int id = 0; std::cin.read(reinterpret_cast<char *>(&start), sizeof start); ++id) {
        if (!std::cin.read(reinterpret_cast<char *>(&limits), sizeof limits)) return 1;
        double splits[] = {missing, missing, missing, missing};
        const double marks[] = {15., 20., 30., 50.};
        double peak = 0, early = 0, stop = missing, cut = missing, overshoot = 0;
        bool fell = false;
        int split = 0, stance_ticks = 0, contacts = 0, strides = 0, steps = 0;
        double stride_length = 0;
        for (int action = 0; action < 3; ++action) {
            Player p = start;
            if (action) {
                p.at.vx = 7.05;
                if (p.strides()) p.gait = steady_gait(p.place(), p.velocity(), p.at.facing, p.height, p.gait.phase, 0., p.gait.style);
                p.active.x = action == 1 ? 10.01 : 10.;
                if (action == 2) { p.active.y = 65.; p.active.facing = PI/2; }
            }
            Contact feet[2];
            for (int i = 0, ticks = (action ? 4 : 8)*hz; i < ticks; ++i) {
                const double x = p.at.x; const bool left = p.gait.feet[LEFT].planted(), right = p.gait.feet[RIGHT].planted();
                advance(p, double(i)/hz, double(i+1)/hz, limits);
                const double speed = size(p.velocity()), t = double(i+1)/hz;
                fell |= p.dive.given() && p.dive.falls;
                if (!std::isfinite(p.at.x+p.at.y+speed)) return 2;
                if (action == 1 && !given(stop) && speed < .7) stop = p.at.x-10.;
                if (action == 2) {
                    if (!given(cut) && std::atan2(p.at.vy, p.at.vx) >= PI/3) cut = t;
                    overshoot = std::max(overshoot, p.at.x-10.);
                }
                if (action) continue;
                peak = std::max(peak, speed);
                if (i+1 == hz/2) early = speed;
                while (split < 4 && p.at.x >= marks[split] && x < marks[split]) {
                    splits[split] = (i+(marks[split]-x)/(p.at.x-x))/hz;
                    ++split;
                }
                if (i < 5*hz || !p.strides()) continue;
                for (Side side : {LEFT, RIGHT}) {
                    Contact &track = feet[side]; const Foot &foot = p.gait.feet[side];
                    const bool was = side == LEFT ? left : right;
                    if (!was && foot.planted()) {
                        if (track.landed) { track.length += foot.anchor.x-track.anchor; ++track.strides; }
                        track.landed = i+1; track.anchor = foot.anchor.x; ++track.steps;
                    } else if (was && !foot.planted() && track.landed) {
                        ++contacts; track.stance += i+1-track.landed;
                    }
                }
            }
            if (!action) for (const Contact &track : feet) {
                strides += track.strides; steps += track.steps; stance_ticks += track.stance; stride_length += track.length;
            }
        }
        std::cout << id;
        for (double t : splits) std::cout << ',' << t;
        std::cout << ',' << 3.6*peak << ',' << 3.6*early << ',' << (strides ? stride_length/strides : missing)
                  << ',' << (steps ? steps/3. : missing) << ',' << (contacts ? 1000.*stance_ticks/(hz*contacts) : missing)
                  << ',' << stop << ',' << cut << ',' << overshoot << ',' << fell << '\n';
    }
    return std::cin.eof() && !std::cin.gcount() ? 0 : 1;
}
