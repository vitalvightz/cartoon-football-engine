// The air, the pitch, rolling and ground-pass speeds.
#include "ball/ball.hpp"

double air_drag(double speed) { return DRAG_SCALE*(DRAG_FIT[0]+DRAG_FIT[1]/(1+std::exp((std::clamp(speed, DRAG_FIT[4], DRAG_FIT[5])-DRAG_FIT[2])/DRAG_FIT[3]))); }
double World::drag(double speed) const { return density*(given(coefficient) ? DRAG_SCALE*coefficient : air_drag(speed*density)); }

static double anchored(double v, const double *table, int many)
{
    if (v <= table[0]) return table[1];
    for (int i = 0; i+1 < many; i++) if (const double *a = table+2*i; v <= a[2]) return a[1]+(a[3]-a[1])*(v-a[0])/(a[2]-a[0]);
    return table[2*many-1];
}
double Rebound::at(double speed) const { return anchored(speed, table, int(many)); }
double wall_rebound(double speed) { return anchored(speed, WALL_REBOUND, std::size(WALL_REBOUND)/2); }

// The ball wastes more of a harder hit; below GROUND_REST_SPEED the grass takes a growing share (estimate), and a hop shorter
// than a tick is rest.
double World::rebound(double speed) const
{
    const double e = (anchors.many ? anchors.at(speed) : restitution*wall_rebound(speed)/WALL_REBOUND[1])*std::min(1., speed/GROUND_REST_SPEED);
    return 2*e*speed > GRAVITY*tick ? e : 0;
}

Slowed slowed(double speed, double decel, double dt, const World &world, double share, double surface, double floor)
{
    decel = std::max(decel, 1e-9); double distance = 0, elapsed = 0;
    while (speed > floor && elapsed < dt) {
        // Drag holds for half a metre per second at a time.
        const double band = given(world.coefficient) || speed*world.density <= 7 ? 0 : std::ceil(2*speed)-1;
        const double k = share*std::max(1e-9, world.drag((band+.5)/2)), low = std::max(floor, band/2);
        const double c = std::sqrt(decel/k), rate = std::sqrt(decel*k), angle = std::atan(speed/c);
        const auto after = [&](double t) { return c*std::tan(angle-rate*t); };
        double t = (angle-std::atan(low/c))/rate, end = low;
        if (t > dt-elapsed) { t = dt-elapsed; end = after(t); }
        const bool rolls = given(surface) && end <= surface+1.5*decel*t;
        if (rolls) {
            t = (speed-surface)/(2.5*decel);
            for (int i = 0; i < 6; i++) { end = after(t); t += (end-surface-1.5*decel*t)/(2.5*decel+k*end*end); }
            end = after(t);
        } else if (given(surface)) surface += 1.5*decel*t;
        distance += std::log1p(k*(speed-end)*(speed+end)/(decel+k*end*end))/(2*k);
        speed = std::max(0., end); elapsed += t;
        if (rolls) break;
    }
    return {speed, distance, elapsed};
}

// Coulomb sliding, then rolling, of a thin shell through the air it flies in.
double roll(Ball &ball, double dt, double when, const World &world)
{
    V2 at = flat(ball.at), v = flat(ball.velocity), w = flat(ball.spin); const bool windy = world.windy(); double elapsed = 0;
    while (elapsed < dt) {
        const double speed = size(v); const V2 u = {v.x-BALL_RADIUS*w.y, v.y+BALL_RADIUS*w.x}; const double slip = size(u);    // how its lowest point goes
        const bool sliding = world.sliding && world.friction > 0 && slip > 1e-9;
        if (world.sliding && !sliding && slip <= 1e-9) w = (1/BALL_RADIUS)*leftwards(v);
        if (!speed && !sliding && !windy) break;
        const double decel = sliding ? world.friction*GRAVITY : world.rolling_decel, along = speed ? dot(u, v)/speed : 0; double t;
        if (!windy && (!sliding || slip-along < 1e-12*slip)) {
            // In one straight line: the whole span at once.
            const Slowed end = slowed(speed, decel, dt-elapsed, world, sliding ? 1 : ROLLING_SHARE, sliding ? speed-slip : NONE); t = end.time;
            at = at+(end.distance/speed)*v;
            if (sliding) w = w+(1.5*decel*t/slip/BALL_RADIUS)*leftwards(u); else if (world.sliding) w = (end.speed/speed)*w;
            v = (end.speed/speed)*v;
        } else {
            t = std::min({dt-elapsed, world.tick, sliding ? slip/(2.5*decel) : FAR});
            const V2 air = v-flat(world.wind_at(when+elapsed+t/2)); const double fast = size(air); V2 a = (-(sliding ? 1 : ROLLING_SHARE)*world.drag(fast)*fast)*air;
            if (sliding) a = a-(decel/slip)*u;
            else if (speed) a = a-(decel/speed)*v;
            else { const double push = size(a); a = (push ? std::max(0., 1-decel/push) : 0)*a; }      // the wind moves a resting ball only past its rolling resistance
            if (!sliding && speed && dot(v+t*a, v) <= 0) a = (-1/t)*v;      // stops, not reverses
            at = at+t*(v+(t/2)*a); v = v+t*a;
            if (sliding) w = w+(1.5*decel*t/slip/BALL_RADIUS)*leftwards(u); else if (world.sliding) w = (1/BALL_RADIUS)*leftwards(v);
        }
        elapsed += t;
        if (t <= 0) break;
    }
    if (world.spin_decay) ball.spin.z *= std::exp(-world.spin_decay*dt);
    ball.at = raised(at, BALL_RADIUS); ball.velocity = raised(v, 0); ball.spin = raised(w, ball.spin.z);
    return elapsed;
}

// The speed of a straight ground ball without spin, in still air, that still has ``arrival`` so far on.
double launch_speed(double distance, double arrival, const World &world)
{
    const auto run = [&](double launch) {
        Slowed slid = {launch, 0, 0};
        if (world.sliding) slid = slowed(launch, world.friction*GRAVITY, FAR, world, 1, 0, arrival);
        return slid.distance+slowed(slid.speed, world.rolling_decel, FAR, world, ROLLING_SHARE, NONE, arrival).distance-distance;
    };
    if (distance <= 0) return arrival;
    double low = arrival, high = std::sqrt(arrival*arrival+2*distance*(world.rolling_decel+air_drag(0)*arrival*arrival))+1, below = -distance, above = run(high), last = 0, speed = high;
    while (above < 0) { low = high; below = above; high *= 1.5; above = run(high); }
    // The faster, the further: false position, kept bracketed.
    for (int i = 0; i < 60; i++) {
        speed = high-above*(high-low)/(above-below);
        const double miss = run(speed);
        if (std::abs(miss) < 1e-10) break;
        if (miss > 0) { high = speed; above = miss; if (last > 0) below /= 2; }
        else { low = speed; below = miss; if (last < 0) above /= 2; }
        last = miss;
    }
    return speed;
}
