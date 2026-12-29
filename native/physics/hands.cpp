// Necks, eyes and wrists.
#include "ball/ball.hpp"
#include "physics/press.hpp"

// How far to the left of its heading its head is turned, as far as its neck and ribs let it.
double look_round(const Player &p) { return given(p.gaze.heading) ? std::clamp(wrapped(p.gaze.heading-p.at.facing), -LOOK_MOST, LOOK_MOST) : 0; }

namespace {

// A ball it can see that gets to its head, slowing and falling as balls do; what its spin does it sees only as it happens.
Danger comes_at_head(const Player &p, V3 ball, V3 flies)
{
    const V3 off = ball-raised(p.place(), .94*p.height+p.lowered()); const V2 travel = flat(flies)-p.velocity(); const double steady = -dot(flat(off), travel)/dot(travel, travel);
    // Air takes from its speed in step with its square: ``slows`` as a share of what it then has.
    const double fast = size(flies), slowing = air_drag(fast)*fast, until = slowing ? std::expm1(slowing*steady)/slowing : steady, slows = slowing*until;
    const V3 passes = raised(flat(off)+steady*travel, off.z+steady*flies.z-GRAVITY*square(until)/(2+2*slows/3));
    const V3 goes = (1/(1+slows))*raised(travel, flies.z-GRAVITY*until*(1+slows/2));
    if (!(steady > 0 && size(passes) < FLINCH_NEAR && sees(p, flat(ball)))) return {NONE, {}, {}};
    const V3 way = (1/size(goes))*goes; const double along = dot(passes, way);
    return {until, passes-(along+std::sqrt(square(along)+square(FLINCH_NEAR)-dot(passes, passes)))*way, goes};
}

}

// A rival's forearm, hand, head or boot that it can see and that gets to its head if it goes on as it does, though no further from its own shoulder
// or hip than it reaches. What comes slower hurts nobody. A head he counts on only once its owner, if on his feet, can no longer run clear of him. A man
// already down sees them too.
Danger swung_at_head(Press &press, int which)
{
    const Player &p = press.players[which]; Danger first = {NONE, {}, {}};
    if (int(press.heedless[which])&(4|16) || (p.dive.given() && press.time < p.dive.landing_at)) return first;
    const V3 head = press.body(which).rod[0].centre;
    for (int i = 0; i < press.many; i++) {
        const Player &other = press.players[i]; const double h = other.height;
        if (i == which || size(other.place()-p.place()) > (p.height+h)/2+FLINCH_SOON*size(other.velocity()-p.velocity()) || !press.body(i).person.connected) continue;
        const Limits &l = press.limits[i]; const double aside = given(l.lateral_accel) && l.lateral_accel ? std::min(l.accel, l.lateral_accel) : l.accel;
        const V3 goes = press.motion(which, 0, 0); const Rod *rods = press.body(i).rod;
        const auto comes = [&](int bone, double s, int root, double reach) {
            const V3 at = rods[bone].at(s), off = at-head, flies = press.motion(i, bone, s)-goes; const double fast = size(flies), until = -dot(off, flies)/square(fast);
            if (!(until > 0 && fast > SWUNG_SLOWEST && !(until >= first.until) && until < FLINCH_SOON) || !sees(p, flat(at))) return;
            V3 passes = off+until*flies;
            if (root) {
                const V3 from = rods[root].at(1)-head+until*(press.motion(i, root, 1)-goes), limb = passes-from; const double out = size(limb);
                if (out > reach) passes = from+(reach/out)*limb;
            }
            const double near = FLINCH_NEAR-BALL_RADIUS+rods[bone].thick(s);        // as near its skin as a ball's
            if (!root && !other.dive.given() && !off_feet(other, press.time) && until > std::sqrt(2*near/aside)) return;
            if (size(passes) < near) first = {until, (near/size(off))*off, flies};
        };
        comes(0, 0, 0, 0);
        for (Side side : {LEFT, RIGHT}) {
            const int upper = bone_of(side, 2), thigh = bone_of(side, 1);
            comes(upper+1, 1, upper, UPPER_ARM*h); comes(upper+1, -1, upper, (UPPER_ARM+FOREARM)*h); comes(upper+2, -1, upper, (UPPER_ARM+FOREARM+HAND_LENGTH)*h);
            for (int part = thigh-1-BOOT_PARTS; part < thigh-1; part++) comes(part, 0, thigh, (THIGH+SHIN+FOOT)*h);
        }
    }
    return first;
}

Danger scares(const Press &press, int which, bool &ball)
{
    const Player &p = press.players[which]; const Danger &swung = press.swung[which]; const bool plays = p.command.given() && press.time < p.command.end_at;
    Danger flies = {NONE, {}, {}};
    if (given(press.ball.x) && !p.dive.given() && !(int(press.heedless[which])&4) && !plays && !p.jump.given()) flies = comes_at_head(p, press.ball, press.flies);
    ball = flies.given() && !(swung.until < flies.until);
    return ball ? flies : swung;
}

// Its head turned further to what it looks at: the ball, or, with that behind it or itself going down, the way it is turning. From what is
// about to hit its head it turns away, chin down, unless that is a ball it means to play or goes up for. Nothing about the player changes that.
void use_neck(Press &press, int which)
{
    Player &p = press.players[which]; const V3 ball = press.ball; const double h = p.height, time = press.time, dt = press.dt; double turn = given(p.gait.aim) ? wrapped(p.gait.aim-p.at.facing) : 0, down = 0;
    if (!given(p.gaze.heading)) { p.gaze = {p.at.facing, 0}; p.gaze_rate = {0, 0}; }
    if (given(ball.x) && !p.dive.given()) {
        const V2 way = flat(ball)-p.place(); const double far = size(way), round = wrapped(std::atan2(way.y, way.x)-p.at.facing);
        const bool can = std::abs(round) < LOOK_ROUND;
        if (far > .1 && can) turn = std::copysign(std::max(0., std::abs(round)-EYES), round);
        const double drop = std::atan2(.94*h-ball.z, std::max(far, .1));
        if (can) down = std::clamp(std::copysign(std::max(0., std::abs(drop)-EYES), drop), NECK_LOOKS[0], NECK_LOOKS[1]);
    }
    // A limb it has flinched from has it flinch for as long after as it took to start. One it has not, going by, counts back down as fast as it
    // counted up: a hand and then the elbow behind it are one blow, the odd arm in a crowd is none.
    bool flies; const Danger comes = scares(press, which, flies); const double seen = p.swung.x;
    const bool still = !comes.given() && seen-p.alarmed >= FLINCH_LATENCY && time-seen < FLINCH_LATENCY;
    if (comes.given()) {
        if (!given(p.alarmed)) p.alarmed = time-dt;     // (it came through this tick)
        if (!flies) p.swung = {time, std::atan2(comes.at.y, comes.at.x)};
    } else if (!still && (seen-p.alarmed >= FLINCH_LATENCY || !((p.alarmed += 2*dt) < time) || !given(seen))) {
        p.alarmed = NONE;
        if (!p.dive.given() || p.gaze.down < .01) p.swung = {NONE, NONE};       // (laid out, its chin is still on its way back: Person)
    }
    if ((still || comes.until < FLINCH_SOON) && time-p.alarmed >= FLINCH_LATENCY) {
        const V2 way = flat(ball)-p.place(); const double round = wrapped((flies ? std::atan2(way.y, way.x) : p.swung.y)-p.at.facing), from = look_round(p)-round;
        turn = round+std::copysign(std::max(FLINCH_AWAY, std::abs(from)), from); down = NECK_LOOKS[1];
    }
    // From side to side it goes round by the front, and it stays where it looks as the body turns under it. Far off, it heads for a point as far
    // ahead as gives it its top speed.
    const double far = 2*LOOK_FASTEST/LOOK_RATE, now = look_round(p); turn = std::clamp(std::clamp(turn, -LOOK_MOST, LOOK_MOST), now-far, now+far);
    const Settling aside = settle(now-turn, p.gaze_rate.x, dt, LOOK_RATE), over = settle(p.gaze.down-down, p.gaze_rate.y, dt, LOOK_RATE);
    p.gaze = {p.at.facing+turn+aside.offset, down+over.offset}; p.gaze_rate = {aside.rate, over.rate};
}

// Both its wrists a tick later: loose when its hands do nothing, locked as they press, grip, land or stop a ball, and as it braces for a hit,
// shields or fights for its balance.
void use_wrists(Player &p, const Solid &s, double time, double dt, bool on_ball)
{
    const V2 forward = heading(p.at.facing); const Dive &d = p.dive; const Command &c = p.command; const Style &style = p.gait.style; const V3 up = {0, 0, 1};
    const double moves = std::min(1., size(p.velocity())/3), tone = share(style.hand_tone+on_ball*SHOWS*(style.hand_tone-TONE));
    // Nobody holds a hand still: each drifts over seconds, in its own time.
    const auto drifts = [&](int n) { const double own = 1e3*style.hand_brace*(n+1); return (std::sin(1.1*time+own)+std::sin(2.3*time+own))/2*style.hand_wander; };
    const double *thrown = p.gait.thrown, braced = std::max({std::min(1., (given(p.pose.low) ? p.pose.low : 0)/(BRACED_LOW*p.height)), std::min(1., 2*size(p.awaited)/p.bracing()),
                                                             std::min(1., imbalance(p)), std::min(1., size(V3{thrown[0], thrown[1], thrown[2]}))});
    // Those who make fists as they brace open their hands less for all else.
    const double opens = std::clamp(1.4-.9*style.hand_brace, .5, 1.);
    for (Side side : {LEFT, RIGHT}) {
        const V2 rests = {style.hand_back+2*drifts(side+2), drifts(side+4)}; const Joints arm = joints(s, side); const V3 along = arm.wrist-arm.elbow; const Hand &hand = p.hands[side]; const Want &want = p.wants[side];
        double does = 0, curl = CURL_FLAT, spread = .8; Hold holds = {0, rests};
        if (d.given() && (d.falls || (d.folds() && side != d.leading()))) {
            does = d.falls ? d.saves(time) : d.laid_out(time);
            holds = lay_hand(arm, side, forward, -up, raised(d.falls ? d.direction : forward, 0));
        } else if (c.kind != LEAN && c.sweeps[0].limb >= 2 && c.at(time)) {
            does = 1; holds = {lay_hand(arm, side, forward, along, up).twist, {PARRIES[0], PARRIES[1]}};
        } else if (hand.given()) {
            does = share(hand.arm.share); holds = lay_hand(arm, side, forward, raised(flat(along), 0), up); spread = 1;       // open wide, to take hold or to keep another off
            if (want.given() && hand.holds()) {
                // It shuts on what it grabs, as hard as it means to hold it; a flat hand spreads the wider the less it pushes.
                if (const double grip = std::max(want.grip, double(hand.force < 0))) {
                    holds.bend = {GRIPS[0], GRIPS[1]}; curl = CURL_FLAT+(CURL_GRIP-CURL_FLAT)*std::min(1., .5+grip/2); spread = 0;
                } else spread = 1-.7*share(want.push);
            }
            // Barring with the forearm, the hand is as it braces.
            if (const double bar = hand.arm.bar) { holds.twist *= 1-bar; curl += bar*(style.hand_brace-curl); spread *= 1-bar; holds.bend = holds.bend+bar*(rests-holds.bend); }
        }
        const double rest = share(style.hand_curl+braced*(style.hand_brace-style.hand_curl)+(.5-side)*style.hand_uneven+drifts(side)), turn = moves*style.hand_turn;
        move_wrist(p.wrists[side], arm, side, p.height, forward, {{turn+does*(holds.twist-turn), rests+does*(holds.bend-rests)}, rest+does*(curl-rest), std::max({does, braced, tone*moves}),
                                                                  opens*(does*spread+(1-does)*braced*(1-style.hand_brace))}, dt);
    }
}
