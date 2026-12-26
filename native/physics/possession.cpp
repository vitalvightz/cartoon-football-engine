// Who holds the ball, and following play after a contact.
#include "physics/play.hpp"

namespace {

// The hip a foot swings from, and how far it can reach from there (ball/controls.py: foot_anchor).
constexpr double HIP_ASIDE = .095, REACHES = .55;
V3 hip_of(const Player &p, Side side) { return raised(p.place()-(sign(side)*HIP_ASIDE*p.height)*rightwards(heading(p.at.facing)), REACHES*p.height); }

// How springy it is where a ball presses into skin that hard to press (body/shape.py).
double springy(double firm) { return BALL_SPRINGS*std::sqrt(firm/(firm+BALL_FIRM)); }

// Provisional cushioning coefficient of a sole and of a keeper's hands. A foot, thigh or chest that receives a ball cushions it by moving.
constexpr double BOUNCES = .55, SKIN_DRAGS = .2;
double cushioned(const Touch &touch) { return touch.action == SOLE_CONTROL || touch.action == SAVES_BY_HAND ? BOUNCES*(1-touch.quality) : BOUNCES; }

bool in_box(V3 at, int team) { return (team ? 105-at.x : at.x) <= 16.5 && std::abs(at.y-34) <= 20.16; }
bool still(V3 v) { return !v.x && !v.y && !v.z; }

}

// On the ground, or in a hop too low to matter for control. Below this landing speed the grass takes a growing share of the bounce, so the
// ball stays under 3 cm up and soon settles.
bool Play::playable() const
{
    const double high = ball.at.z-BALL_RADIUS, up = ball.velocity.z;
    return (high <= 0 && !up) || up*up+2*GRAVITY*std::max(0., high) < square(GROUND_REST_SPEED);
}

// Whether another player's body, hands and arms aside, is on the ball.
bool Play::contested(int key, double time)
{
    for (int i = 0; i < many(); i++) {
        if (i == key || size(players[i].place()-flat(ball.at)) > 2*players[i].height+2*BALL_RADIUS) continue;
        const Body &b = body(i, time);
        for (int n = 0; n < b.many; n++) if (const Zone zone = zone_in(name_of(n, connected)); zone != AT_HAND && zone != AT_ARM && b.rod[n].room(ball.at) <= BALL_RADIUS+1e-9) return true;
    }
    return false;
}

// Whether a player can keep the ball within reach of a foot, matching its speed with the acceleration it has: a provisional estimate for a
// ball that keeps its speed, not an attachment. Both ends of that must fit inside the real leg reach.
bool Play::retains(int i, int foot, double time)
{
    const Player &p = players[i];
    if (!playable() || (p.dive.given() && p.dive.launched_at <= time && time < p.dive.ready_at()) || (p.airborne(time) && p.jump.height(time) > 0)) return false;
    const V3 relative = ball.velocity-raised(p.velocity(), 0); const double speed = size(relative);
    if (size(flat(ball.velocity)) > limits.top || (speed && limits.accel <= 0)) return false;
    const V3 hip = hip_of(p, foot%3 == 2 ? RIGHT : LEFT), then = ball.at+(speed ? speed/(2*limits.accel) : 0)*relative;
    const Body &b = body(i, time); int n = 0;
    while (name_of(n, connected) != foot) n++;
    return std::max(apart(hip, ball.at), apart(hip, then)) <= REACHES*p.height+BALL_RADIUS+b.rod[n].radius && !contested(i, time);
}

// The ball as a contact leaves it; ``bound``: how far up the range of masses its player is.
void Play::resolve(const Happening &event, double bound, double time)
{
    Surface surfaces[CONTACTS]; int n = 0; const Touch &touch = event.touch; double springs = NONE;
    // Bare skin and shirts give as the body does there; a boot is not skin.
    if (const int i = int(touch.who); connected && i >= 0 && i < many() && players[i].strides() && zone_in(int(touch.name)) != AT_FOOT) {
        const Player &p = players[i]; const Body &b = body(i, time); int bone = -1; double nearest = FAR;
        for (int k = 0; k < b.many; k++) if (name_of(k, true) == touch.name) if (const double room = b.rod[k].room(ball.at); room < nearest) { nearest = room; bone = k; }
        if (bone >= 0) springs = springy(firmness(b.solid, p.height, heading(p.at.facing), heading(p.at.facing+look_round(p)), bone, ball.at))*cushioned(touch)/BOUNCES;
    }
    const auto add = [&](const Touch &t) { surfaces[n++] = {t.normal, t.velocity, given(springs) ? springs : cushioned(t), SKIN_DRAGS, t.masses.x+bound*(t.masses.y-t.masses.x)}; };
    add(touch);
    for (const Touch &other : event.beside) if (n < CONTACTS-1) add(other);
    if (ball.at.z <= BALL_RADIUS+1e-9 && ball.velocity.z <= 0) surfaces[n++] = {{0, 0, 1}, {0, 0, 0}, world.rebound(std::abs(ball.velocity.z)), world.friction, FAR};
    answer(ball, surfaces, n);
}

// Two reachable hands, one on each side, and a bounded residual speed are required to secure the ball.
bool Play::capture(const Happening &event, double time, int team)
{
    if (!event.does(SAVES_BY_HAND) || !in_box(ball.at, team)) return false;
    const int i = int(event.touch.who); const Player &p = players[i]; const Command &c = p.command; const Dive &d = p.dive;
    if (!c.at(time) || c.kind == LEAN || !given(c.sweeps[1].limb)) return false;
    const Body &b = body(i, time); V3 right = raised(rightwards(heading(p.at.facing)), 0); double sides[2]; int hands = 0;
    if (d.given() && d.launched_at <= time && time < d.ready_at()) right = Posed(b.person).rotated(right, time);
    for (int n = 0; n < b.many; n++) if (zone_in(name_of(n, connected)) == AT_HAND) {
        if (!(b.rod[n].room(ball.at) <= BALL_RADIUS+1e-8)) return false;
        sides[hands++] = dot(b.rod[n].centre-ball.at, right);
    }
    if (sides[0]*sides[1] >= 0) return false;
    double up = 0;
    if (d.given() && d.launched_at <= time && time < d.landing_at) up = d.slides ? 0 : d.speed-GRAVITY*(time-d.launched_at);
    else if (p.airborne(time)) up = p.jump.speed-GRAVITY*(time-p.jump.launched_at);
    const V3 velocity = raised(p.velocity(), up);
    // Provisional grip capacity compared to actual post-contact translation and spin.
    if (apart(ball.velocity, velocity)+BALL_RADIUS*size(ball.spin) > c.quality*c.most) return false;
    ball.velocity = velocity; ball.spin = {0, 0, 0};
    return true;
}

bool Play::rests() const { return still(ball.velocity) && ball.on_turf(); }

// A launched ball until it meets a player, leaves the pitch or rests. Whether something ended it.
bool Play::live_pass(Without without, int most, bool stop_at_rest, Happening &event, std::vector<Happening> *impacts)
{
    for (int n = 0; n < most && !(stop_at_rest && rests() && (!world.sliding || (!ball.spin.x && !ball.spin.y))); n++) {
        let_go(without.players, now());
        tick(without);
        if (impacts) impacts->insert(impacts->end(), events.begin(), events.end());
        for (const Happening &one : events) if (one.ends()) { event = one; return true; }
    }
    return false;
}

// Successive touches at one mass bound, until a player settles the ball, it leaves the pitch or the time is up. Control needs a deliberate
// action that settles it. Whether something ended it.
bool Play::contact_response(Happening contact, double bound, Without without, int most, const int *teams, Happening &terminal, std::vector<Happening> &impacts)
{
    std::vector<Used> used; std::vector<Struck> struck; Happening last; bool waits = true, touched = false; double kept = NONE;
    // Contacts can split a tick; how far this looks must not depend on how many there are.
    const double end = ball.ticks+most-(ball.fraction < 1); contact = consume(contact, *this, used);
    const auto controlled = [&](Keeps how) {
        terminal = {CONTROLLED, double(how), ball.elapsed(world.tick), ball.at, last.touch, {}, 0, {}};
        return true;
    };
    for (int n = 0; n < most*(many()+1)+1; n++) {
        const double time = now(), at = ball.elapsed(world.tick);
        let_go(without.players, time); still_struck(struck, time);
        if (waits) {
            if (contact.does(FOOT_CONTROL) || contact.does(SOLE_CONTROL) || contact.does(GROUND_RECEIVE) || contact.does(CHEST_CONTROL) || contact.does(THIGH_CONTROL) || contact.does(HEADER)) world.sliding = 1;
            resolve(contact, bound, time);
            // A passive rebound off the receiver's own body does not erase their deliberate reception; another player or deliberate action does.
            // A re-strike by an already used command is that same touch whose cushion capacity was exceeded, resolved as a second impulse.
            if (!touched || !last.settles() || given(contact.touch.action) || contact.touch.who != last.touch.who) last = contact;
            touched = true; waits = false; kept = NONE;
            struck_now(struck, int(contact.touch.who), int(contact.touch.name), at);
        }
        const int who = int(last.touch.who);
        if (teams && teams[who] >= 0 && capture(last, time, teams[who])) return controlled(HELD);
        const bool moving = last.settles() && retains(who, int(last.touch.name), time);
        kept = !moving ? NONE : given(kept) ? kept : at;
        if (moving && at-kept >= world.tick-1e-10) return controlled(any(players[who].velocity()) ? MOVING : RETAINED);
        if ((ball.ticks >= end && ball.fraction == 1) || (!moving && rests() && !ball.spin.x && !ball.spin.y)) return false;
        without.parts = &struck;
        tick(without);
        impacts.insert(impacts.end(), events.begin(), events.end());
        for (const Happening &one : events) if (one.ends()) {
            if (!one.meets()) { terminal = one; return true; }
            contact = consume(one, *this, used); waits = true;
            break;
        }
    }
    throw TOO_OFTEN;
}
