#include "physics/plans.hpp"

void Play::alone(const Play &play, int i, const Player &p)
{
    world = play.world; ball = play.ball; origin = play.origin; connected = play.connected; limits = play.limits;
    std::copy_n(play.grips, 4, grips);
    players.assign(1, p); starts.assign(1, play.starts[i]); own.assign(1, play.own[i]);
    who.assign(1, play.who[i]); rank.assign(1, play.rank[i]); heedless.assign(1, play.heedless[i]);
    swept.resize(1); bodies.resize(1); changed(0);
}

namespace {

int closest(const Body &b, int name, V3 point, bool connected, bool boots)
{
    int best = -1;
    double gap = FAR;
    for (int k = 0; k < b.many; ++k) if (name_of(k, connected) == name && (!boots || b.rod[k].radius != STUD_TIP)) {
        const double room = b.rod[k].room(point);
        if (room < gap) { best = k; gap = room; }
    }
    if (best < 0) throw BAD_PART;
    return best;
}

} // namespace

void receive(const Play &play, int i, Player &player, double delay, const double miss[4])
{
    if (player.dive.given() && play.now() < player.dive.ready_at()) return;
    Play trial;
    trial.alone(play, i, player); trial.heedless[0] = int(trial.heedless[0])|4;      // he means to play it
    const Ball &ball = play.ball;
    Happening contact;
    const bool stop_at_rest = dot(ball.velocity, ball.velocity) != 0 || !ball.on_turf();
    if (!trial.live_pass({}, 1920, stop_at_rest, contact) || !contact.meets()) return;
    const int name = int(contact.touch.name);
    const Zone zone = zone_in(name);
    const bool foot = zone == AT_FOOT;
    if (!foot && zone != AT_THIGH && zone != AT_CHEST && zone != AT_HEAD) return;
    const Ball predicted = trial.ball;
    const double arrival = trial.now(), available = predicted.elapsed(play.world.tick)-ball.elapsed(play.world.tick)-delay;
    if (available <= 0) return;

    const V3 point = predicted.at, body = contact.touch.velocity-contact.swing;
    const Player &at_contact = trial.players[0];
    const bool rolling = foot && predicted.on_turf() && !predicted.velocity.z;
    V3 closing = predicted.velocity-body;
    if (rolling) closing.z = 0;
    if (!foot) {
        const V2 normal = flat(contact.touch.normal);
        const double length = size(normal);
        if (!length) return;
        const double pace = -dot(flat(closing), normal)/length;
        if (pace <= 0) return;
        closing = raised((-pace/length)*normal, 0);
    }
    const double pace = size(closing);
    if (!pace) return;
    const V3 course = (1/pace)*closing;
    V3 normal = contact.touch.normal;
    if (foot) {
        constexpr double down = TOUCH_ABOVE/BALL_RADIUS;
        normal = rolling ? raised((-std::sqrt(1-down*down))*flat(course), -down) : -course;
    }
    contact.touch.normal = normal;
    const auto rebound_at = [&](double share) {
        trial.ball = predicted;
        contact.touch.velocity = body+share*closing;
        trial.resolve(contact, .5, arrival);
        return -dot(trial.ball.velocity-body, course);
    };
    const double still = rebound_at(0), half = rebound_at(.5);
    const double gives = still > half ? share(.5*still/(still-half)) : 0;
    const V3 swing = (gives*(1-miss[3]))*closing;
    const double speed = size(swing), top = play.limits.top, now = play.now()+delay;
    const V2 forward = heading(at_contact.at.facing), right = rightwards(forward);
    const auto local = [&](V3 v) { return V3{dot(flat(v), forward), dot(flat(v), right), v.z}; };

    if (foot) {
        const double flat_course = size(flat(course));
        const V3 off = raised((miss[1]/(flat_course ? flat_course : 1))*leftwards(flat(course)), miss[2]);
        const double step = std::min(available/2.5, speed ? TOUCH_GIVE*at_contact.height/speed : FAR);
        const double ready = arrival-2.5*step;
        const V3 back = (step/2)*swing;
        const bool jointed = play.connected && at_contact.strides();
        Player posed = at_contact;
        posed.command = none<Command>();
        V3 ends[2] = {};
        Body shaped;
        for (int left = jointed ? 4 : 1; left > 0; --left) {
            const V3 was[2] = {ends[0], ends[1]};
            for (int end = 0; end < 2; ++end) {
                const double at = ready+(end ? 3 : 1.5)*step;
                const V3 spot = point+(end ? 1 : -1)*back;
                pose(shaped, posed, at, true, play.connected);
                const Rod &bone = shaped.rod[closest(shaped, name, spot, play.connected, true)];
                const double along = play.connected ? bone.along(spot) : 0;
                ends[end] = ends[end]+local(spot-(BALL_RADIUS+bone.thick(along))*normal+off-bone.at(along));
            }
            posed.command = foot_out_and_back(at_contact, name%3-1, ends[0], ends[1], ready, step, top, rolling ? GROUND_RECEIVE : FOOT_CONTROL);
            if (!posed.command.given() || (jointed && left == 1 && std::max(apart(was[0], ends[0]), apart(was[1], ends[1])) > BALL_RADIUS/2)) return;
        }
        posed.command.ready_at = std::max(now, ready+miss[0]);
        posed.command.end_at = posed.command.ready_at+posed.command.sweeps[0].lasts;
        player.command = posed.command;
        return;
    }

    const Body &shaped = trial.body(0, arrival);
    const Rod &part = shaped.rod[closest(shaped, name, point, play.connected, false)];
    const double capped = std::min(top, speed), lasts = capped ? std::min(available/1.5, part.radius/capped) : available/1.5;
    const V2 offset = (-capped*lasts)*flat(local(course));
    const double z = at_contact.airborne(arrival) ? at_contact.jump.height(arrival) : 0;
    const double lever = std::abs(part.centre.z-z-.55*at_contact.height);
    if (!lever) return;
    const double sign = zone == AT_THIGH ? -1 : 1;
    const V2 lean = (sign/lever)*offset;
    const double base = sign == 1 && given(at_contact.pose.lean.x) ? size(at_contact.pose.lean) : 0;
    if (size(lean) >= PI/2-base) return;
    Command &command = player.command;
    command = none<Command>();
    command.kind = LEAN; command.ready_at = std::max(now, arrival-1.5*lasts+miss[0]); command.end_at = command.ready_at+2*lasts;
    command.lean = lean; command.crouch = 0; command.thigh = zone == AT_THIGH ? name%3-1 : NONE;
    command.action = zone; command.quality = 1;
}
