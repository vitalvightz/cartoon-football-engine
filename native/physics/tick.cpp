// One tick of the shared clock.
#include "physics/play.hpp"

// What the ball met, as the parts it met are marked. A part that means to do something without saying what plays the ball with itself.
static Happening told(const Event &event, const Collider *zones, const Mark *marks)
{
    Happening out = {event.kind, event.side, event.time, event.at, {NONE, NONE, event.normal, {}, {}, NONE, NONE}, {}, event.along, {}};
    if (event.kind != PLAYER_CONTACT) return out;
    const Collider &z = zones[int(event.which)]; const Mark &mark = marks[int(event.which)]; const double s = z.bone() ? event.along : 0;
    out.touch = {double(mark.who), double(mark.name), event.normal, z.velocity+s*z.turn, mass_range(mark.name), mark.quality, mark.action}; out.swing = z.swing+s*z.swing_turn;
    if (given(mark.quality) && !given(mark.action)) {
        const Zone zone = zone_in(mark.name); out.touch.action = zone == AT_HEAD ? HEADER : zone == AT_THIGH ? THIGH_CONTROL : zone == AT_CHEST ? CHEST_CONTROL : FOOT_CONTROL;
    }
    return out;
}

// Everybody and the ball to the same instant: the end of the ball's tick, or where something ends it. Bodies are swept to where the tick
// would have them.
void Play::tick(const Without &without, const Rules &rules)
{
    static thread_local std::vector<Collider> zones; static thread_local std::vector<Mark> marks; static thread_local std::vector<Event> met;
    const double dt = world.tick, start = ball.elapsed(dt), from = origin+start, end = (ball.fraction < 1 ? ball.ticks : ball.ticks+1)*dt;
    swept.resize(players.size()); bodies.resize(players.size());
    if (connected) for (int i = 0; i < many(); i++) if (!players[i].strides()) { players[i].gait = starts[i].gait; players[i].luck = starts[i].luck; changed(i); }
    zones.assign(rules.more, rules.more+rules.many); marks.clear(); met.clear(); events.clear(); ball_before = ball;
    for (int i = 0; i < rules.many; i++) marks.push_back({-1-i, named(AT_POST), NONE, NONE});
    if (rules.bodies) {
        // As far as it can get in the tick: no bounce has it go faster than all its spin could.
        const double gets = (size(ball.velocity)+BALL_RADIUS*size(ball.spin)+1)*(end-start);
        for (int i = 0; i < many(); i++) {
            if (i < int(without.players.size()) && without.players[i]) continue;
            // Twice nominal stature conservatively encloses every legal limb, lean and dive about the hip, including the part's radius.
            const Player &p = players[i]; const double margin = gets+2*p.height+BALL_RADIUS+std::max(own[i].top, size(p.velocity()))*(end-start);
            if (rules.cull && (std::abs(p.at.x-ball.at.x) > margin || std::abs(p.at.y-ball.at.y) > margin)) continue;
            const Swept &s = sweep(i, from, origin+end);
            for (size_t n = 0; n < s.zones.size(); n++) {
                Mark mark = s.marks[n]; mark.who = i;
                if (without.parts && std::any_of(without.parts->begin(), without.parts->end(), [&](const Struck &hit) { return hit.who == i && hit.name == mark.name; })) continue;
                zones.push_back(s.zones[n]); marks.push_back(mark);
            }
        }
    }
    if (!step(ball, world, {rules.target, rules.landing, true, rules.cull}, zones.data(), int(zones.size()), met)) throw TOO_MANY;
    const double until = ball.elapsed(dt), gone = until-start;
    if (until < start || gone > dt+1e-10) throw BAD_CLOCK;
    for (const Event &event : met) {
        events.push_back(told(event, zones.data(), marks.data()));
        if (rules.bodies && event.kind == PLAYER_CONTACT) events.back().beside = beside(events.back());
    }
    before = players;
    for (int i = 0; i < many(); i++) {
        if (swept[i].whole && swept[i].covers(from, origin+until)) players[i] = swept[i].after; else advance(players[i], from, origin+until, own[i]);
        changed(i);
    }
    if (connected && rules.bodies && until > start) {
        Press press(many(), players.data(), before.data(), own.data(), who.data(), rank.data(), heedless.data(), origin+until, gone, ball.at, ball.velocity, grips);
        press.run(); tell(press);
    }
    if (watcher) watcher(*this);
}
