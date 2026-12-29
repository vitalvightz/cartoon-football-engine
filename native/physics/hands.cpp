// Necks, eyes and wrists.
#include "ball/ball.hpp"
#include "physics/press.hpp"

// How far to the left of its heading its head is turned, as far as its neck and ribs let it.
double look_round(const Player &p) { return given(p.gaze.heading) ? std::clamp(wrapped(p.gaze.heading-p.at.facing), -LOOK_MOST, LOOK_MOST) : 0; }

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

// Its head turned further to what it looks at: the ball, or, with that behind it or itself going down, the way it is turning. From a ball about to
// hit its head it turns away, chin down, unless it means to play it or goes up for it. Nothing about the player changes that.
void use_neck(Player &p, double time, double dt, V3 ball, V3 flies, bool heedless)
{
    const double h = p.height; double turn = given(p.gait.aim) ? wrapped(p.gait.aim-p.at.facing) : 0, down = 0;
    if (!given(p.gaze.heading)) { p.gaze = {p.at.facing, 0}; p.gaze_rate = {0, 0}; }
    if (given(ball.x) && !p.dive.given()) {
        const V2 way = flat(ball)-p.place(); const double far = size(way), round = wrapped(std::atan2(way.y, way.x)-p.at.facing);
        const bool can = std::abs(round) < LOOK_ROUND;
        if (far > .1 && can) turn = std::copysign(std::max(0., std::abs(round)-EYES), round);
        const double drop = std::atan2(.94*h-ball.z, std::max(far, .1));
        const bool plays = p.command.given() && time < p.command.end_at;
        const double until = heedless || plays || p.jump.given() ? NONE : comes_at_head(p, ball, flies).until;
        if (!given(until)) p.alarmed = NONE; else if (!given(p.alarmed)) p.alarmed = time-dt;      // (it came through this tick)
        if (until < FLINCH_SOON && time-p.alarmed >= FLINCH_LATENCY) {
            const double from = look_round(p)-round; turn = round+std::copysign(std::max(FLINCH_AWAY, std::abs(from)), from); down = NECK_LOOKS[1];
        } else if (can) down = std::clamp(std::copysign(std::max(0., std::abs(drop)-EYES), drop), NECK_LOOKS[0], NECK_LOOKS[1]);
    } else p.alarmed = NONE;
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
