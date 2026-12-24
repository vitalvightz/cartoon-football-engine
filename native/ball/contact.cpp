// What the ball meets: impulses, and the first part of a body in its way.
#include "ball/ball.hpp"

namespace {

constexpr double INERTIA = 2*BALL_MASS*BALL_RADIUS*BALL_RADIUS/3;       // of a thin shell

// How fast its skin goes where it touches a surface, and what a push there does to it.
V3 skin(const Ball &ball, V3 normal) { return ball.velocity-BALL_RADIUS*cross(ball.spin, normal); }
void push(Ball &ball, V3 normal, V3 impulse)
{
    ball.velocity = ball.velocity+(1/BALL_MASS)*impulse;
    ball.spin = ball.spin-(BALL_RADIUS/INERTIA)*cross(normal, impulse);
}

}

double closing(const Ball &ball, V3 normal, V3 surface) { return dot(surface-ball.velocity, normal); }

// Coulomb-limited along the surface.
void strike(Ball &ball, const Surface &s, double tangential)
{
    const V3 slip = skin(ball, s.normal)-s.velocity; const double inward = dot(slip, s.normal);
    if (inward >= 0) return;
    const double inverse = 1/BALL_MASS+1/s.mass, pressed = -(1+s.restitution)*inward/inverse;
    const V3 along = slip-inward*s.normal; const double speed = size(along);
    const double drags = std::min(s.friction*pressed, (1+tangential)*speed/(inverse+square(BALL_RADIUS)/INERTIA));
    push(ball, s.normal, pressed*s.normal-(speed ? drags/speed : 0)*along);
}

// Every simultaneous contact together (projected Gauss-Seidel). Each surface is a free body of its own mass meanwhile. One the
// ball only touches takes part without rebound, so a limb can press the ball into the pitch and the pitch pushes back at once.
// Pushes are never pulls, and friction is held to its cone round the push so far. One contact comes out as ``strike`` has it.
Solved strike_all(Ball &ball, const Surface *surfaces, int many, double tolerance, int most)
{
    const Ball before = ball; Solved out = {}; V3 body[CONTACTS]; double target[CONTACTS]; out.converged = out.scale = 1;
    if (!many) return out;
    const auto run = [&](double scale) {
        ball = before; out.scale = scale; out.converged = 0;
        for (int i = 0; i < many; i++) {
            body[i] = out.tangent[i] = {0, 0, 0}; out.normal[i] = 0;
            target[i] = scale*surfaces[i].restitution*std::max(0., closing(ball, surfaces[i].normal, surfaces[i].velocity));
        }
        for (int round = 1; round <= most; round++) {
            double change = 0;
            for (int i = 0; i < many; i++) {
                const Surface &s = surfaces[i]; const V3 n = s.normal; const double inverse = 1/s.mass;
                const auto pushes = [&](V3 impulse) { push(ball, n, impulse); body[i] = body[i]-inverse*impulse; change = std::max(change, size(impulse)/BALL_MASS); };
                const auto slip = [&] { return skin(ball, n)-s.velocity-body[i]; };
                const double pressed = std::max(0., out.normal[i]+(target[i]-dot(slip(), n))/(1/BALL_MASS+inverse)), more = pressed-out.normal[i];
                out.normal[i] = pressed;
                if (more) pushes(more*n);
                V3 wanted = out.tangent[i]-(1/(1/BALL_MASS+inverse+square(BALL_RADIUS)/INERTIA))*across(slip(), n);
                const double length = size(wanted), limit = s.friction*pressed;
                if (length > limit) wanted = (limit/length)*wanted;
                const V3 by = wanted-out.tangent[i]; out.tangent[i] = wanted;
                if (by.x || by.y || by.z) pushes(by);
            }
            out.iterations = round; out.residual = change;
            if (change <= tolerance) { out.converged = 1; break; }
        }
    };
    const auto energy = [](const Ball &b) { return .5*BALL_MASS*dot(b.velocity, b.velocity)+.5*INERTIA*dot(b.spin, b.spin); };
    const auto gain = [&] {
        double more = energy(ball)-energy(before);
        for (int i = 0; i < many; i++) if (std::isfinite(surfaces[i].mass)) {
            const V3 d = -(out.normal[i]*surfaces[i].normal+out.tangent[i]); more += .5*dot(d, d)/surfaces[i].mass+dot(surfaces[i].velocity, d);
        }
        return more;
    };
    run(1);
    // Rebound off several at once can return more energy than went in (a ball squeezed between two): it is the most that each
    // could give, so all give the largest share of theirs that makes none.
    const double budget = 1e-9*(1+energy(before));
    if (many > 1 && gain() > budget) {
        double low = 0, high = 1;
        for (int i = 0; i < 40; i++) { const double middle = (low+high)/2; run(middle); (gain() > budget ? high : low) = middle; }
        run(low);
    }
    return out;
}

void answer(Ball &ball, const Surface *surfaces, int many)
{
    const Ball before = ball; bool clear = true;
    strike(ball, surfaces[0]);
    for (int i = 1; i < many; i++) clear = clear && closing(ball, surfaces[i].normal, surfaces[i].velocity) <= 1e-12;
    if (!clear) { ball = before; strike_all(ball, surfaces, many, 1e-10); }
}

double sweep(V3 from, V3 to, V3 centre, double radius)
{
    const V3 way = to-from, off = from-centre; const double c = dot(off, off)-radius*radius, a = dot(way, way), b = dot(off, way), left = b*b-a*c;
    if (c <= 0) return 0;
    if (!a || left < 0) return NONE;
    const double t = (-b-std::sqrt(left))/a;
    return 0 <= t && t <= 1 ? t : NONE;
}

double along_bone(V3 point, V3 centre, V3 axis, double taper)
{
    const V3 d = point-centre; const double square = dot(axis, axis); double s = dot(d, axis)/square;
    // A sloping side is met square to it, so nearer the thick end.
    if (taper) s += taper*std::sqrt(std::max(0., dot(d, d)-s*s*square)/(square*(square-taper*taper)));
    return std::clamp(s, -1., 1.);
}

// When the ball first touches a moving bone, and where on it. It steps on by the gap that is left over the fastest that can
// close, so it never steps past the first touch.
static bool meets(V3 from, V3 flight, double when, double low, double high, const Collider &bone, double &at, double &s)
{
    const double fastest = apart(flight, bone.velocity)+size(bone.turn); at = low;
    for (int i = 0; i < 200; i++) {
        const V3 point = from+(at-when)*flight, centre = bone.centre+at*bone.velocity, axis = bone.axis+at*bone.turn;
        s = along_bone(point, centre, axis, bone.taper);
        const double left = apart(point, centre+s*axis)-BALL_RADIUS-bone.radius-s*bone.taper;
        if (left < 1e-10) return true;
        if (!fastest || (at += left/fastest) > high) return false;
    }
    return false;                                       // grazing past
}

// In each one's own moving frame.
Meeting first_meeting(V3 from, V3 to, double when, double dt, const Collider *zones, int many, bool cull)
{
    Meeting first = {FAR, -1, 0, {}}; const V3 flight = (1/dt)*(to-from);
    for (int i = 0; i < many; i++) {
        const Collider &z = zones[i]; const double low = std::max(when, z.from), high = std::min(when+dt, z.until);
        if (high <= low) continue;
        const V3 a = from+(low-when)*flight-z.centre-low*z.velocity, b = from+(high-when)*flight-z.centre-high*z.velocity;
        double radius = BALL_RADIUS+z.radius;
        if (z.bone()) radius += std::abs(z.taper)+std::max(size(z.axis+low*z.turn), size(z.axis+high*z.turn));
        const auto past = [&](double x, double y) { return std::min(x, y) > radius || std::max(x, y) < -radius; };
        if (cull && (past(a.x, b.x) || past(a.y, b.y) || past(a.z, b.z))) continue;
        double at, s = 0; V3 velocity = z.velocity, off;
        if (z.bone()) {
            if (!meets(from, flight, when, low, high, z, at, s)) continue;
            velocity = velocity+s*z.turn; off = from+(at-when)*flight-z.centre-s*z.axis-at*velocity;
        } else {
            const double share = sweep(a, b, {0, 0, 0}, radius);
            if (!given(share)) continue;
            at = low+share*(high-low); off = a+share*(b-a);
        }
        const double far = size(off), share = (at-when)/dt;
        if (!far || dot(flight-velocity, off) >= 0 || share >= first.share) continue;
        first = {share, i, s, (1/far)*off};
    }
    return first;
}
