// Run matched experiments without Python calls in the tick loop.
#include "movement/player.hpp"
#include "constants.hpp"
#include <iostream>
#include <limits>

namespace {
constexpr int hz = 240;
constexpr double missing = std::numeric_limits<double>::quiet_NaN();

struct Contact {
    int landed = 0, stance = 0, steps = 0, strides = 0;
    double anchor = 0, length = 0;
};

// This uses the motion state's horizontal velocity and pelvis height/velocity.
// Work by muscles, friction and collision forces is allowed when supported.
double energy_per_kg(const Player &p)
{
    return (dot(p.velocity(), p.velocity())+square(p.gait.rise.v))/2+GRAVITY*p.gait.rise.z;
}
}

int main()
{
    Player start;
    Limits limits;
    std::cout << "case,t5,t10,t20,t40,peak_kmh,early_kmh,stride_m,steps_hz,contact_ms,brake_m,turn_s,overshoot_m,fall,peak_load_bw,steady_load_bw,steady_pelvis_range_m,airborne_energy_error_j_per_kg,airborne_speed_error_kmh,gate03_entry_s,gate03_entry_kmh,gate03_5m_s,gate05_entry_s,gate05_entry_kmh,gate05_10m_s,gate05_20m_s\n";
    std::cout.precision(12);
    for (int id = 0; std::cin.read(reinterpret_cast<char *>(&start), sizeof start); ++id) {
        if (!std::cin.read(reinterpret_cast<char *>(&limits), sizeof limits)) return 1;
        double splits[] = {missing, missing, missing, missing};
        const double marks[] = {15., 20., 30., 50.};
        const double gate_marks[] = {.3, 5.3, .5, 10.5, 20.5};
        double gate_times[] = {missing, missing, missing, missing, missing};
        double gate_speeds[] = {missing, missing, missing, missing, missing};
        double peak = 0, early = 0, stop = missing, cut = missing, overshoot = 0;
        bool fell = false;
        int steady_ticks = 0;
        double peak_load = 0, steady_load = 0, lowest = FAR, highest = -FAR, air_energy = 0, air_speed = 0;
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
                const bool sprint_flight = !action && !left && !right && p.load() == 0 && !p.dive.given();
                const double energy = sprint_flight ? energy_per_kg(p) : 0.;
                const V2 velocity = p.velocity();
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
                peak_load = std::max(peak_load, p.load());
                if (sprint_flight && p.gait.airborne() && p.load() == 0 && !p.dive.given()) {
                    air_energy = std::max(air_energy, std::abs(energy_per_kg(p)-energy));
                    air_speed = std::max(air_speed, size(p.velocity()-velocity));
                }
                if (i+1 == hz/2) early = speed;
                for (int j = 0; j < 5; ++j) {
                    const double beam = start.at.x+gate_marks[j];
                    if (!given(gate_times[j]) && x < beam && p.at.x >= beam) {
                        const double fraction = (beam-x)/(p.at.x-x);
                        gate_times[j] = (i+fraction)/hz;
                        gate_speeds[j] = 3.6*size(velocity+fraction*(p.velocity()-velocity));
                    }
                }
                while (split < 4 && p.at.x >= marks[split] && x < marks[split]) {
                    splits[split] = (i+(marks[split]-x)/(p.at.x-x))/hz;
                    ++split;
                }
                if (i < 5*hz || !p.strides()) continue;
                ++steady_ticks;
                steady_load += p.load();
                lowest = std::min(lowest, p.gait.rise.z);
                highest = std::max(highest, p.gait.rise.z);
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
                  << ',' << stop << ',' << cut << ',' << overshoot << ',' << fell
                  << ',' << peak_load << ',' << (steady_ticks ? steady_load/steady_ticks : missing)
                  << ',' << (steady_ticks ? highest-lowest : missing) << ',' << air_energy << ',' << 3.6*air_speed
                  << ',' << gate_times[0] << ',' << gate_speeds[0] << ',' << gate_times[1]-gate_times[0]
                  << ',' << gate_times[2] << ',' << gate_speeds[2] << ',' << gate_times[3]-gate_times[2]
                  << ',' << gate_times[4]-gate_times[2] << '\n';
    }
    return std::cin.eof() && !std::cin.gcount() ? 0 : 1;
}
