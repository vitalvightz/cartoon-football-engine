// Legs and ball, carried over from movement/stepping.py and ball/. tests: practice/test_practice.py runs both side by side.
#include "world.hpp"

namespace pitch {
static double tapered(double room, double brake, double taper, double top, double dt) {
    double sq = top*top, scale = 2*taper*brake/sq;
    auto excess = [&](double v) { return -std::log(1-taper*v*v/sq)/scale+v*dt/2-room; };
    if (excess(0) >= 0) return 0;
    double v = std::min(top, std::sqrt(std::max(0., sq/taper*(1-std::exp(-scale*room)))));
    for (int n = 0; n < 6; n++) { double e = excess(v); if (e <= 0) break; v = std::max(0., v-e/(v/(brake*(1-taper*v*v/sq))+dt/2)); }
    return v;
}
// cap: the pace he means to run at. watch: what he keeps an eye on, or null to face where he runs. faces: he turns to it whatever his feet do.
void step_legs(double s[4], double& facing, const Limits& l, double tx, double ty, double cap, const double* watch, double dt, bool faces) {
    double &x = s[0], &y = s[1], &vx = s[2], &vy = s[3], dx = tx-x, dy = ty-y, d = std::hypot(dx, dy), v = std::hypot(vx, vy), c = std::cos(facing), n = std::sin(facing);
    double rate = l.turn_rate/(1+l.turn_slow*std::pow(std::min(1., v/l.top), 1.35)), accel = l.accel, before_x = vx, before_y = vy;
    auto braking = [&](double at) { return l.brake*(1-l.brake_taper*std::pow(std::min(1., at/l.top), 2)); };
    double closing = d > 0 ? std::max(0., (vx*dx+vy*dy)/d) : 0, speed = std::min({cap, tapered(d-closing*dt/2, l.brake, l.brake_taper, l.top, dt), d/dt});
    if (d > 0) {
        double ahead = (dx*c+dy*n)/d, across = (dx*n-dy*c)/d;
        speed = std::min(speed, 1/std::hypot(ahead/(ahead >= 0 ? l.top : l.back_speed), across/l.side_speed));
        accel /= std::hypot(ahead/(ahead >= 0 ? 1. : .5), across);
    }
    double ax = (d > 0 ? dx/d*speed : 0)-vx, ay = (d > 0 ? dy/d*speed : 0)-vy, needs;
    if (v > 1e-9) {
        double along = (vx*ax+vy*ay)/v, side = (vx*ay-vy*ax)/v;
        if (along > 0) {
            double gain = accel*std::max(0., 1-v*v/(l.top*l.top))*dt;
            if (along > gain) {
                double turn = side*(v+gain)/(v+along);           // he turns only as far as the way he means to go
                ax += (turn-side)*-vy/v; ay += (turn-side)*vx/v; side = turn; ax -= (along-gain)*vx/v; ay -= (along-gain)*vy/v; along = gain;
            }
        }
        double limit = along < 0 ? std::min(braking(std::max(0., v-braking(v)*dt/2)), v/dt) : accel;
        needs = std::hypot(along/limit, side/l.lateral_accel);
    } else needs = std::hypot(ax, ay)/accel;
    double f = needs > 0 ? std::min(1., dt/needs) : 0; vx += ax*f; vy += ay*f;
    x = std::clamp(x+(before_x+vx)*dt/2, 0., 105.); y = std::clamp(y+(before_y+vy)*dt/2, 0., 68.);
    if ((x == 0 && vx < 0) || (x == 105 && vx > 0)) vx = 0;
    if ((y == 0 && vy < 0) || (y == 68 && vy > 0)) vy = 0;
    // Watch it going backwards or sideways, or turn and run? (travel_facing)
    dx = tx-x; dy = ty-y; d = std::hypot(dx, dy); double want = facing, look = 0; bool looks = false;
    if (watch && std::hypot(watch[0]-x, watch[1]-y) > 1e-9) { looks = true; want = look = std::atan2(watch[1]-y, watch[0]-x); }
    if (d > 1e-9 && !faces) {
        double run = std::atan2(dy, dx); if (!looks) want = run;
        else {
            double along = (vx*dx+vy*dy)/d, ahead = (dx*std::cos(look)+dy*std::sin(look))/d, across = (dx*std::sin(look)-dy*std::cos(look))/d;
            double most = std::min(l.top, 1/std::hypot(ahead/(ahead >= 0 ? l.top : l.back_speed), across/l.side_speed)), gain = l.accel/std::hypot(ahead/(ahead >= 0 ? 1. : .5), across);
            auto covers = [&](double top, double a) { double u = std::clamp(along, 0., top), ramp = (top*top-u*u)/(2*a); return d <= ramp ? (std::sqrt(u*u+2*a*d)-u)/a : (top-u)/a+(d-ramp)/top; };
            double watching = std::fabs(std::remainder(look-facing, 2*M_PI))/rate+covers(std::min(most, cap), gain), running = std::fabs(std::remainder(run-facing, 2*M_PI))/rate+covers(std::min(l.top, cap), l.accel);     // in no hurry, he keeps watching
            want = watching <= running+.3 ? look : run;
        }
    }
    facing = std::remainder(facing+std::clamp(std::remainder(want-facing, 2*M_PI), -rate*dt, rate*dt), 2*M_PI);
}

constexpr double SCALE = .5*101325/(287.05*288.15)*M_PI*.11*.11/.43;
static double drag(double v) { return SCALE*(.188995+.275177/(1+std::exp((std::clamp(v, 7., 35.)-12.8644)/.60823))); }
static double springs(double v) {           // share of a landing speed given back
    static const double S[5] = {9.05, 11.36, 13.68, 16.27, 19.46}, E[5] = {.797, .783, .772, .753, .740}, k = drag(7), first = std::sqrt(std::expm1(2*k*.8)/-std::expm1(-4*k));
    double e = v <= S[0] ? E[0] : E[4]; for (int i = 0; i < 4; i++) if (v > S[i] && v <= S[i+1]) e = E[i]+(E[i+1]-E[i])*(v-S[i])/(S[i+1]-S[i]);
    e *= first/E[0]*std::min(1., v/.8); return 2*e*v > 9.81*TICK ? e : 0;
}
void step_ball(Ball& b, double dt) {        // backspin is the only spin, and no wind
    if (b.z <= .11+1e-9 && b.vz <= 0) {
        double v = std::hypot(b.vx, b.vy); bool skids = b.rolls_at > 0 && v > b.rolls_at; if (!skids) b.rolls_at = 0;
        double rubs = skids ? 6.2 : .8, share = skids ? 1 : .6, mid = std::max(0., v-(rubs+share*drag(v)*v*v)*dt/2), end = v > 0 ? std::max(0., v-(rubs+share*drag(mid)*mid*mid)*dt) : 0;   // 6.2: real passes (real.py)
        if (v > 0) { b.x += b.vx/v*(v+end)/2*dt; b.y += b.vy/v*(v+end)/2*dt; b.vx *= end/v; b.vy *= end/v; }
        b.z = .11; b.vz = 0; return;
    }
    double v = std::sqrt(b.vx*b.vx+b.vy*b.vy+b.vz*b.vz), k = drag(v)*v, mx = b.vx*(1-k*dt/2), my = b.vy*(1-k*dt/2), mz = b.vz-(k*b.vz+9.81)*dt/2, m = std::sqrt(mx*mx+my*my+mz*mz); k = drag(m)*m;
    if (b.back > 0) { double up = SCALE*m*.32*-std::expm1(-.11*b.back/m/.15)*dt, flat = std::hypot(mx, my); b.vz += up*flat; if (flat > 0) { b.vx -= up*mz*mx/flat; b.vy -= up*mz*my/flat; } }      // the game's own law (native/ball/motion.cpp)
    b.x += mx*dt; b.y += my*dt; b.z += mz*dt; b.vx -= k*mx*dt; b.vy -= k*my*dt; b.vz -= (k*mz+9.81)*dt;
    if (b.z < .11 && b.vz < 0) {
        b.back = 0; double down = -b.vz, e = springs(down), flat = std::hypot(b.vx, b.vy);
        if (!b.rolls && flat > 0) { double loses = std::min(.8*(1+e)*down, .4*flat); b.vx *= 1-loses/flat; b.vy *= 1-loses/flat; b.rolls = true; }     // the grass sets it rolling
        b.z = .11; b.vz = e*down;
    }
}
}
