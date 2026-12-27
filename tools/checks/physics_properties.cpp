// Test-only driver linked to the same native library as the Python engine.
#include "ball/ball.hpp"
#include "physics/press.hpp"
#include <cstdio>
#include <cstring>

namespace {

constexpr double DT = 1./240, ROUND = 1e-9;
constexpr double INERTIA = 2*BALL_MASS*BALL_RADIUS*BALL_RADIUS/3;

struct Failure { const char *rule; double error, limit; };
void bounded(const char *rule, double error, double limit)
{
    if (!(error <= limit)) throw Failure{rule, error, limit};
}

struct Trace {
    std::uint64_t hash = 14695981039346656037ull;
    void add(double number)
    {
        if (!std::isfinite(number)) throw Failure{"finite state", number, 0};
        std::uint64_t bits;
        std::memcpy(&bits, &number, sizeof(bits));
        hash = (hash^bits)*1099511628211ull;
    }
    void add(V3 vector) { add(vector.x); add(vector.y); add(vector.z); }
};

struct Conditions {
    double angle, impact_speed, surface_speed, restitution, friction, drop, spin;
    double density, wind, rolling_decel, reach;
};

double kinetic(const Ball &ball)
{
    return .5*(BALL_MASS*dot(ball.velocity, ball.velocity)+INERTIA*dot(ball.spin, ball.spin));
}

void limb(const Player &p, const Body &body, const Conditions &c, Trace &trace)
{
    const V3 root = body.rod[bone_of(LEFT, 1)].centre;
    const V2 forward = heading(p.at.facing);
    const V3 toward = raised(heading(p.at.facing+c.angle), -.5);
    const double upper = THIGH*p.height, lower = SHIN*p.height;
    const Limb leg = solve_limb(root, root+c.reach*toward, raised(heading(p.at.facing), 0), upper, lower, KNEE_FLEXION);
    const V3 thigh = leg.joint-root, shin = leg.end-leg.joint;
    bounded("thigh length", std::abs(size(thigh)-upper), ROUND);
    bounded("shin length", std::abs(size(shin)-lower), ROUND);
    bounded("knee flexion", std::cos(KNEE_FLEXION)-dot(thigh, shin)/(upper*lower), ROUND);
    trace.add(leg.joint);
    trace.add(leg.end);

    const double floor = root.z-.65*(upper+lower);
    const V2 bend = knee_way(forward, heading(p.at.facing+c.angle));
    const Limb loaded = solve_leg(root, root+c.reach*toward, floor, upper, lower, forward, LEFT, bend, 0);
    const Angles hip = hip_angles(root, loaded.joint, forward, LEFT, 0);
    bounded("hip flexion", std::max(HIP_FLEXION[0]-hip.flexion, hip.flexion-HIP_FLEXION[1]), ROUND);
    bounded("hip abduction", std::max(HIP_ABDUCTION[0]-hip.abduction, hip.abduction-HIP_ABDUCTION[1]), ROUND);
    bounded("ankle floor", floor-loaded.end.z, ROUND);
    trace.add(loaded.joint);
    trace.add(loaded.end);
}

void contact(const Rod &shin, const Conditions &c, Trace &trace)
{
    // One translating capsule from the live pose. Round its taper off to give
    // an independent point-to-segment distance oracle.
    const V3 normal = unit(cross(shin.axis, {0, 0, 1}));
    const V3 tangent = cross({0, 0, 1}, normal);
    const V3 surface = c.surface_speed*normal;
    const V3 relative = c.impact_speed*(-std::cos(c.angle)*normal+std::sin(c.angle)*tangent);
    const V3 gravity{0, 0, -GRAVITY};
    const Collider collider{shin.centre, surface, {}, shin.axis, {}, {}, shin.radius, 0, 0, DT};
    const double radius = shin.radius+BALL_RADIUS, hit_time = .65*DT;
    // The engine detects contacts along the chord of this ballistic tick.
    const V3 start = shin.centre+radius*normal-hit_time*(relative+(DT/2)*gravity);
    Ball ball{start, surface+relative, {0, 0, c.spin}, 0, 1};
    World world{};
    world.tick = DT;
    std::vector<Event> events;
    bounded("contact step completes", !step(ball, world, {}, &collider, 1, events), 0);
    bounded("moving capsule hit", events.size() != 1 || events.front().kind != PLAYER_CONTACT, 0);
    const Event &hit = events.front();
    const V3 offset = ball.at-(shin.centre+hit.time*surface);
    const V3 nearest = std::clamp(dot(offset, shin.axis)/dot(shin.axis, shin.axis), -1., 1.)*shin.axis;
    bounded("contact separation", std::abs(size(offset-nearest)-radius), ROUND);
    bounded("first contact time", std::abs(hit.time-hit_time), ROUND);
    bounded("contact normal", apart(hit.normal, unit(offset-nearest)), ROUND);
    bounded("gravity impulse to contact",
            BALL_MASS*apart(ball.velocity, surface+relative+hit.time*gravity), ROUND);

    const Ball before = ball;
    strike(ball, {hit.normal, surface, c.restitution, c.friction, FAR});
    const V3 impulse = BALL_MASS*(ball.velocity-before.velocity);
    const double pressed = dot(impulse, hit.normal);
    bounded("normal restitution", std::abs(dot(ball.velocity-surface, hit.normal)
            +c.restitution*dot(before.velocity-surface, hit.normal)), ROUND);
    bounded("contact friction cone", size(impulse-pressed*hit.normal)-c.friction*pressed, ROUND);
    bounded("angular impulse", size(INERTIA*(ball.spin-before.spin)
            +BALL_RADIUS*cross(hit.normal, impulse)), ROUND);
    // A prescribed moving surface can do muscular work. In the surface frame
    // the same impact is passive. In the pitch frame subtract its work J·u.
    bounded("impact energy after surface work", kinetic(ball)-kinetic(before)-dot(impulse, surface), ROUND);
    trace.add(hit.time);
    trace.add(ball.at);
    trace.add(ball.velocity);
    trace.add(ball.spin);
}

void flight(const Conditions &c, Trace &trace)
{
    World world{};
    world.wind = {c.density ? c.wind : 0, 0, 0};
    world.period = 1;
    world.density = c.density;
    world.coefficient = NONE;
    world.tick = DT;
    world.bounce = world.sliding = 1;
    world.restitution = c.restitution;
    world.friction = world.grip = c.friction;
    world.rolling_decel = c.rolling_decel;
    Ball ball{{50, 34, BALL_RADIUS+c.drop}, {c.impact_speed, 0, -2}, {0, 0, c.spin}, 0, 1};
    std::vector<Event> events;
    for (int tick = 0; tick < 160; ++tick) {
        const Ball before = ball;
        events.clear();
        bounded("flight step completes", !step(ball, world, {}, nullptr, 0, events), 0);
        bounded("turf penetration", BALL_RADIUS-ball.at.z, ROUND);
        if (!c.density) {
            if (events.empty() && !before.on_turf()) {
                const V3 expected = before.velocity+V3{0, 0, -GRAVITY*DT};
                bounded("free-flight momentum", BALL_MASS*apart(expected, ball.velocity), ROUND);
            }
            // Interpolating a ballistic chord puts the ball at most g*dt²/8
            // below its parabola at each bounce. Rolling and impacts are passive.
            const double chord = events.size()*BALL_MASS*square(GRAVITY*DT)/8;
            bounded("passive flight energy", kinetic(ball)-kinetic(before)
                    +BALL_MASS*GRAVITY*(ball.at.z-before.at.z), chord+ROUND);
        }
        trace.add(ball.at);
        trace.add(ball.velocity);
        trace.add(ball.spin);
        trace.add(ball.fraction);
        trace.add(events.size());
        for (const Event &event : events) {
            trace.add(event.kind);
            trace.add(event.time);
        }
    }
}

std::uint64_t run(Player p, const Limits &limits, const Conditions &c)
{
    Trace trace;
    Body body;
    for (int tick = 0; tick <= 48; ++tick) {
        const double time = tick*DT;
        pose(body, p, time);
        trace.add(raised(p.place(), p.at.facing));
        trace.add(raised(p.velocity(), p.gait.phase));
        for (int bone = 0; bone < body.many; ++bone) {
            const Rod &part = body.rod[bone];
            trace.add(part.centre);
            trace.add(part.axis);
            trace.add(part.radius);
        }
        for (Side side : {LEFT, RIGHT}) {
            const Joints arm = joints(body.solid, side);
            bounded("live upper arm length", std::abs(apart(arm.shoulder, arm.elbow)-UPPER_ARM*p.height), ROUND);
            bounded("live forearm length", std::abs(apart(arm.elbow, arm.wrist)-FOREARM*p.height), ROUND);
        }
        if (tick == 24) {
            limb(p, body, c, trace);
            contact(body.rod[bone_of(LEFT, 0)], c, trace);
        }
        if (tick < 48) advance(p, time, (tick+1)*DT, limits);
    }
    flight(c, trace);
    return trace.hash;
}

}

extern "C" int physics_property_case(const Player &player, const Limits &limits, const Conditions &conditions,
                                     std::uint64_t &fingerprint, char *error, std::size_t length)
{
    try {
        fingerprint = run(player, limits, conditions);
        bounded("deterministic replay", fingerprint != run(player, limits, conditions), 0);
        return 0;
    } catch (const Failure &failure) {
        std::snprintf(error, length, "%s (error %.17g, limit %.17g)", failure.rule, failure.error, failure.limit);
    } catch (Trouble trouble) {
        std::snprintf(error, length, "native Trouble %d", int(trouble));
    }
    return 1;
}
