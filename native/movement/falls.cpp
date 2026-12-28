// Going down, tumbling and getting up. movement/dive.py says what each number means.
#include "movement/player.hpp"

// Going down ``way`` from now, sliding as fast as it moved, and turning ``over`` (rad/s) faster than it needs to.
void fall(Player &p, V2 way, double time, double over)
{
    const double length = size(way), decel = SLIDE_FRICTION*GRAVITY, speed = size(p.velocity()); const V2 to = length ? (1/length)*way : heading(p.at.facing);
    const bool strides = p.strides(); Gait &gait = p.gait;
    // With a foot still down its legs give way under it; with none it drops.
    const auto stood = [](const Foot &foot) { return foot.planted() && !given(foot.caught); };
    const bool stands = !strides || stood(gait.feet[LEFT]) || stood(gait.feet[RIGHT]);
    const double bears = stands ? LEGS_BEAR*std::min(1.5, p.bracing()/(BRACE[0]+BRACE[1]*STRENGTH)) : 0;
    const double takes = std::sqrt(2*FALL_DROP*p.height/GRAVITY/(1-bears)), slow = p.slowness()/p.freshness;
    Dive d = none<Dive>();
    if (strides) {
        const V2 at = p.place(), velocity = p.dive.given() ? gait.velocity : p.velocity(); const Moment m(gait, at, velocity, p.at.facing, p.height);
        // A foot the body has already left out of reach has come along.
        V2 left[2];
        for (Side side : {LEFT, RIGHT}) if (gait.feet[side].planted()) left[side] = left_at(m, side, time);
        for (Side side : {LEFT, RIGHT}) if (gait.feet[side].planted()) gait.feet[side].anchor = left[side];
        const Moment now(gait, at, velocity, p.at.facing, p.height); const double drop = now.drop(time);
        for (Side side : {LEFT, RIGHT}) {
            V3 &ankle = d.feet[2*side]; ankle = gait_foot(now, side, time, drop).at;
            if (gait.feet[side].planted()) continue;
            Gait before = gait; before.phase -= .004;
            const Moment then(before, at, velocity, p.at.facing, p.height);
            d.feet[2*side+1] = (now.rate(side)/.004)*(ankle-gait_foot(then, side, time, then.drop(time)).at);
            ankle = ankle-raised(at, 0);
        }
    }
    const double chance = mix(p.luck), goes = GOES_WITH*share((speed-ROLLS[1])/(SPRINT_FALL-ROLLS[1]));
    d.launched_at = time; d.speed = 0; d.direction = to; d.rotation_rate = PI/2/takes; d.landing_at = time+takes; d.recovery = takes/2+speed/decel+GET_UP*slow;
    d.slides = decel; d.falls = 1; d.recline = 1; d.trail = d.toes = d.tuck = d.turn = 0; d.front = 1; d.push = {0, 0};
    d.alert = std::max(time, p.upset_at+ARM_LATENCY*p.reaction/REACTION); d.slow = slow; d.get_up = GET_UP*slow;
    d.bent = strides && !gait.feet[LEFT].planted() ? 1 : -1; d.turning = d.tipped = d.curl = d.tips = 0; d.tip_rate = over;
    d.acts = TAU*(ACTS*p.theatre*std::min(1., speed/SPRINT_FALL)+goes)*(.5+chance);
    // What it lay on still holds it up.
    const bool lay = p.dive.given() && p.dive.falls; d.over = lay ? p.dive.over : 0; d.over_rate = lay ? p.dive.over_rate : 0;
    if (strides) {
        // The trunk goes on over as fast as it was leaning that way.
        const V2 forward = heading(p.at.facing);
        d.tips = std::max(0., dot(to, gait.lean_rate.x*forward+gait.lean_rate.y*rightwards(forward)));
    }
    p.dive = d; p.sway = none<Sway>();
    if (p.command.given() && p.command.ready_at > time) p.command = none<Command>();
}

// A falling body's own way from ``start`` to ``end``: over the turf, then down on it, sliding, swinging round and rolling as
// its momentum has it, until it gets up. Rolling is turning about its long axis.
void tumble(Player &p, double start, double end)
{
    Dive &d = p.dive; const double h = p.height, settled = d.settled_at(), rising = d.rising_at(), impact = 2*FALL_DROP*h/(d.landing_at-d.launched_at)/GRAVITY/(settled-d.landing_at);
    const int steps = std::max(1, int(std::ceil((end-start)*120-1e-6))); const double dt = (end-start)/steps;
    V2 at = p.place(), v = p.velocity(), u = d.direction; double facing = p.at.facing, &spin = p.spin, &turning = d.turning, &tipped = d.tipped, &tip_rate = d.tip_rate, &curl = d.curl;
    const auto held = [](double v, double most) { return std::clamp(v, -most, most); };
    const auto curled = [&](const double *range) { return range[0]+(range[1]-range[0])*curl; };     // stretched out, curled up
    for (int n = 0; n < steps; n++) {
        const double now = start+(n+.5)*dt, roll = wrapped(facing-std::atan2(u.y, u.x)), thick = curled(OVER)*h, middle = curled(MIDDLE)*h, end_over = curled(OVER_INERTIA)*h*h;
        const double inertia = TURN_INERTIA*h*h*curled(ROUND), radius = LOG*h+(thick-LOG*h)*curl; double head = curled(ON_HEAD)*h;
        const double hurry = std::max({size(v), radius*std::abs(spin), thick*std::abs(tip_rate)});
        const double fast = now > d.alert && now < rising ? smooth((hurry-ROLLS[0])/(ROLLS[1]-ROLLS[0])) : 0;
        // It does not open up on its way over its head, nor before it has slowed.
        const double stays = std::max(std::min(1., 2*std::abs(std::sin(tipped))), now < rising ? share(hurry/ROLLS[0]-.5) : 0);
        curl += held(std::max(fast, curl*stays)-curl, dt/CURLS_UP/d.slow);
        // The way it already turns, or over the leg that was left behind. Stood on its head it cannot roll like a log (level: 1
        // lying, 0 on its head).
        const double aside = cross(u, v), level = std::cos(tipped), leans = std::sin(roll);
        const double over = std::copysign(1., std::abs(aside*level) > .5 && now >= d.landing_at ? -aside*level : std::abs(spin) > .5 ? spin : std::abs(leans) > .05 ? leans : d.bent);
        if (now < d.landing_at) {
            // It turns to meet the turf with its front, or its back if that is nearer.
            if (now > d.alert+(TWIST_LATENCY-ARM_LATENCY)*p.reaction/REACTION) {
                const double aim = std::abs(roll) <= 100*PI/180 ? over*fast*SHOULDER_UNDER : std::copysign(PI, roll);
                spin += held(held((aim-roll)*8, TWIST/d.slow)-spin, 30*dt);
            }
        } else {
            // It comes down with more than its weight on the turf.
            const double slides = aside+spin*radius*level, load = 1+(now < settled ? impact : 0), skid = dot(v, u)-thick*tip_rate, quick = size(V2{skid, slides});
            if (quick) {
                // Friction works against the way its surface slides, no further than to a stop, or to rolling without sliding.
                const double drag = load*d.slides*dt/quick, a = -skid*std::min(drag, 1/(1+thick*thick/end_over)), b = -slides*std::min(drag, 1/(1+square(radius*level)/inertia));
                v = v+a*u+b*leftwards(u); spin += b*radius*level/inertia; tip_rate -= a*thick/end_over;
                turning += a*DRAGS_ASIDE*h*leans*level/(OVER_INERTIA[0]*h*h);
            }
            // Lying on its side it is higher than on its front or back.
            spin -= GRAVITY*ON_SIDE*curled(ROUNDER)*h*level*level*std::sin(2*roll)/inertia*dt;
            if (d.acts && hurry < ROLLS[1] && std::abs(level) > .5 && now > settled) {
                if (over*std::sin(2*roll) >= 0) {
                    // Slowing down, it swings itself up onto its side and lets go over it, more lazily the nearer it is to done.
                    const double aim = ACT_SPIN*std::min(1., .5+d.acts/TAU/2)/d.slow;
                    spin += over*std::clamp(aim-over*spin, 0., ACT_PUSH/d.slow*dt);
                }
                d.acts = std::max(0., d.acts-std::abs(spin)*dt);
            }
            // Knees and elbows make it no rounder a drum curled up.
            const double back = HOLDS_BACK*radius/LOG*GRAVITY*dt;
            spin -= held(spin, back/inertia);
            // It lies on its length, less of it curled up, and must be lifted over the end of that: dragging on the turf does
            // not do it, only a hit that sent it over hard enough.
            const double flat = GRAVITY*curled(LIES_ON)*h*std::abs(level)*dt;
            // Curled up it still has to be lifted to come up over its feet.
            if (tipped < 0) head = ON_HEAD[0]*h;
            tip_rate -= (GRAVITY*head*std::sin(2*tipped)*dt+(tipped ? std::copysign(flat, tipped) : 0))/end_over;
            tip_rate -= held(tip_rate, (2*back*std::abs(level)+(tipped ? 0 : flat))/end_over);
            const double was = tipped;
            tipped += tip_rate*dt;
            if (was*tipped < 0) { tip_rate *= curl; if (!(curl > .5)) tipped = 0; }
            // Its middle goes on, and the hips go round that.
            at = at+(middle*std::sin(tipped)*tip_rate*dt)*u;
            // The same body, told from its other end.
            if (std::abs(tipped) > 135*PI/180) { u = -1*u; tipped = std::copysign(PI, tipped)-tipped; tip_rate = -tip_rate; }
            // What drags sideways ahead of its middle swings it round; once it rolls nothing does.
            if (quick) turning -= slides/quick*SWINGS*load*std::min(1., quick)*dt;
            // Friction along a sliding rod slows its turning at decel/speed, sooner once it rolls, down to the curve it rolls round.
            const double curve = -spin*TAPER*(1-curl)*level;
            turning = curve+(turning-curve)*std::exp(-d.slides/std::max({quick, std::abs(turning)*h/3, .05})*dt);
        }
        const V2 turned = heading(turning*dt);
        u = turned.x*u+turned.y*leftwards(u); facing += (spin+turning)*dt;
        at = {std::clamp(at.x+v.x*dt, 0., 105.), std::clamp(at.y+v.y*dt, 0., 68.)};
    }
    p.at = {at.x, at.y, v.x, v.y, wrapped(facing)}; d.direction = (1/size(u))*u;
}
