// Barring, holding and leaning in with the arms.
#include "physics/press.hpp"

namespace {

V3 in_frame(double facing, V3 v) { const V2 f = heading(facing); return {dot(flat(v), f), cross(f, flat(v)), v.z}; }
V3 from_frame(double facing, V3 v) { const V2 f = heading(facing); return raised(v.x*f+v.y*leftwards(f), v.z); }
bool knows(const Player &p, double who) { for (const Known &one : p.aware) if (one.who == who) return true; return false; }

// How far a forearm is from touching a body; negative pressed into it.
double bar_gap(V3 elbow, V3 wrist, const Rod *trunk, double radius)
{
    double least = FAR;
    for (double s : {.2, .5, .8}) { const V3 at = between(elbow, wrist, s); for (int i = 0; i < 5; i++) least = std::min(least, trunk[i].room(at)-radius*(1+FORE_TAPER*(1-2*s))); }
    return least;
}

struct Barring { bool folds; V3 elbow, wrist; bool behind; };

// An arm folded with its forearm on a body whose nearest point to the shoulder is ``spot``, and whether that is too far behind it: then the arm is
// as far round as it goes, for the body to turn into it.
Barring forearm_bar(const Player &p, Side side, V3 shoulder, V3 spot, const Rod *trunk, double radius)
{
    const V2 forward = heading(p.at.facing+trunk_turn(p.gait)), inward = sign(side)*rightwards(forward); V2 off = flat(shoulder-spot);
    if (!any(off)) return {false, {}, {}, true};
    off = (1/size(off))*off;
    const bool behind = dot(off, forward) > BAR_BEHIND;
    if (behind) off = BAR_BEHIND*forward+std::sqrt(1-square(BAR_BEHIND))*inward;
    V2 along = forward+inward; along = along-dot(along, off)*off; along = (1/size(along))*along;
    const double upper = UPPER_ARM*p.height, fore = FOREARM*p.height;
    // Those who hold their arms high in the air hold the bar high too.
    const double back = BAR_BACK+.5*(p.gait.style.air_lift-LIFTS); double depth = 0; V3 elbow, wrist;
    for (int i = 0; i < 4; i++) {       // out, or in, until it touches
        const double rest = std::sqrt(upper*upper-depth*depth);
        elbow = raised(flat(shoulder)-depth*off-(rest*std::sin(back))*along, shoulder.z-rest*std::cos(back));
        wrist = elbow+raised((fore*std::cos(BAR_UP))*along, fore*std::sin(BAR_UP));
        depth = std::max(-.5*upper, std::min(.7*upper, depth+bar_gap(elbow, wrist, trunk, radius)));
    }
    return {true, elbow, wrist, behind};
}

// ``to``, or as far on the way there from ``was``, if anywhere, as ``most`` goes.
V3 towards(V3 was, V3 to, double most) { const double step = given(was.x) ? apart(was, to) : 0; return step > most ? between(was, to, most/step) : to; }

// What its arms are meant to do; in the air one free arm also goes to a rival beside it that it sees or feels, as hard as it is brave, but gently
// if it thinks of the referee (estimates).
void holds_off(const Press &press, int which, Want arms[2])
{
    const Player &p = press.players[which]; const double push = .5*p.bravery*(1-.4*p.judgement);
    std::copy_n(p.wants, 2, arms);
    if (!p.jump.given() || !p.gait.flies() || push < .05) return;
    const V2 forward = heading(p.at.facing);
    for (int i = 0; i < press.many; i++) {
        const V2 gap = press.players[i].place()-p.place(); const double apart = size(gap);
        if (i == which || !(0 < apart && apart < .55*p.height)) continue;
        const double ahead = dot(gap, forward)/apart, across = dot(gap, rightwards(forward))/apart; Want &arm = arms[across > 0];
        if (!arm.given() && std::abs(across) > .3 && (ahead > -.2 || knows(p, press.who[i]))) arm = {press.who[i], push, 0};
    }
}

// What its hands are to stop: something nearly at its head that it has seen for as long as it takes to react. Out of the way of a ball anyone with
// time to think keeps them.
Danger wards_off(const Press &press, int which)
{
    const Player &p = press.players[which]; const Danger none = {NONE, {}, {}}; const double knew = press.time-p.alarmed;
    if (!given(p.alarmed) || int(press.heedless[which])&8 || knew < p.reaction) return none;
    bool ball, up = false; const Danger comes = scares(press, which, ball);
    for (const Hand &hand : p.hands) up |= hand.given() && hand.who == press.who[which];
    return comes.until < FLINCH_SOON && (!ball || up || knew+comes.until < p.reaction+GUARD_THINKS+FLINCH_SOON) ? comes : none;
}

struct Reached { V2 ready = {}, impulse = {}; V3 at = {}; bool sets = false, gives = false; };

// One arm a tick later. ``using_``: how many of them it uses. ``danger``: what a free hand goes up against; such a hand has its own player's number.
void use_arm(const Press &press, int which, Side side, const Want &want, int using_, const Danger &danger, Hand &hand, Reached &out)
{
    const Player &p = press.players[which]; const double h = p.height, dt = press.dt, facing = p.at.facing; const V3 here = raised(p.place(), 0);
    const int rival = want.given() && !p.dive.given() ? press.find(want.who) : -1;
    const double own = press.who[which]; const bool wards = danger.given() && rival < 0 && (!hand.given() || hand.who == own);
    if (rival < 0 && !hand.given() && !wards) { hand = none<Hand>(); return; }
    const Joints arm = joints(press.body(which).solid, side); const double full = .999*(UPPER_ARM+FOREARM)*h, palm = WRIST_OFF*h; V3 goal = {NONE, 0, 0}, root = arm.shoulder, wrist = arm.wrist; bool folds = false;
    if (p.dive.given() && wards) {      // laid out, its arms are placed as if it stood and turned with it
        Body upright; pose(upright, p, press.time, false); const Joints stood = joints(upright.solid, side); root = stood.shoulder; wrist = stood.wrist;
    }
    const auto goes_for = [&](double who, int zone) {
        const V3 off = {NONE, NONE, NONE}; return Hand{{in_frame(facing, wrist-here), 0, 0, off, off}, who, double(zone), 0, off, 0, NONE, 0, 0, 0};
    };
    const auto lets_go = [&] { hand.held = {NONE, NONE, NONE}; hand.force = 0; };
    if (rival >= 0) {
        const Player &other = press.players[rival]; const Rod *trunk = press.body(rival).rod+TRUNK_FROM;
        const auto nearest = [&](V3 point) { int best = 0; for (int i = 1; i < 5; i++) if (trunk[i].room(point) < trunk[best].room(point)) best = i; return best; };
        if (hand.given() && hand.who == own) { hand.who = want.who; hand.zone = nearest(arm.shoulder); }     // from the ball straight on to it
        if (!hand.given() || hand.who != want.who) hand = goes_for(want.who, nearest(arm.shoulder));
        const Rod &zone = trunk[int(hand.zone)]; double skin = zone.radius+palm;
        // It goes for the part of it nearest the shoulder.
        const V3 spot = zone.nearest(arm.shoulder); const double near = apart(arm.shoulder, spot)-zone.radius;
        // As a bar it lies lower, on whatever sticks out most there.
        const V3 low = arm.shoulder-V3{0, 0, BAR_LOW*h}; const Rod &block = trunk[nearest(low)]; const V3 at_bar = block.nearest(low);
        const double fore = press.body(which).solid.side[side].fore.radius;
        folds = want.push >= 0 && !want.grip && near < (hand.arm.bar > .5 ? BAR_OUT : BAR_IN)*h;
        Barring folded = {false, {}, {}, true};
        if (folds || hand.arm.bar > .005) folded = forearm_bar(p, side, arm.shoulder, at_bar, trunk, fore);
        // Where the forearm no longer gets to it, the hand goes out to it instead.
        folds = folds && folded.folds && (folded.behind || bar_gap(folded.elbow, folded.wrist, trunk, fore) < TOUCH);
        const Settling bar = settle(hand.arm.bar-folds, hand.bar_rate, dt, LEAN_STIFFNESS);
        hand.arm.bar = share(folds+bar.offset); hand.bar_rate = bar.rate;
        if (folded.folds) {
            // It slides along what it bars no faster than an arm moves.
            hand.arm.elbow = towards(hand.arm.elbow, in_frame(facing, folded.elbow-here), ARM_SPEED*dt); hand.arm.wrist = towards(hand.arm.wrist, in_frame(facing, folded.wrist-here), ARM_SPEED*dt);
        } else { hand.arm.elbow = hand.arm.wrist = {NONE, NONE, NONE}; hand.arm.bar = hand.bar_rate = 0; }
        const bool barred = hand.arm.bar > .5, rests = barred && bar_gap(arm.elbow, arm.wrist, trunk, fore) < TOUCH;
        if (barred && !rests) lets_go();
        // Its feet go where the push it means can come from, already as it reaches: they give no more until they are there. (Set for more than feet
        // keep up, they would be too far out to stand on.)
        const V2 gap = p.place()-other.place(), closes = other.velocity()-p.velocity(); const double far = size(gap);
        if (far && far-skin < full+palm) { out.sets = true; out.ready = (std::copysign(std::min(STOPS*GRAVITY, ARM_EFFORT*p.bracing()*std::min(1., std::abs(want.push))), want.push)/far)*gap; }
        if (!hand.holds()) {
            // The arm goes out for a body about to come within its reach.
            const V3 off = arm.shoulder-spot; const double length = size(off), coming = dot(closes, flat(off))/length;
            if (length-skin < full+palm+std::max(0., coming)*READY) goal = spot+(skin/length)*off;
            // A body stops a hand at its skin (solid.cpp): where the hand was going counts, as deep as flesh would let it.
            const V3 aside = press.body(which).aside[side], kept = given(aside.x) ? from_frame(facing, aside) : V3{0, 0, 0};
            const V3 went = arm.wrist-std::min(1., (FLESH[AT_HAND]+FLESH[AT_CHEST])/std::max(1e-9, size(kept)))*kept;
            // Met by the body on its way, a hand not too far round it is on it too.
            const V3 lands = went-zone.nearest(went); const double off_it = size(lands);
            if (given(goal.x) && (barred ? rests : apart(went, goal) <= TOUCH || (off_it <= skin && dot(lands, off) > SLIP*off_it*length))) {
                hand.held = in_frame(other.at.facing, goal-zone.centre); hand.since = press.time; hand.force = hand.pushed = hand.pulled = 0;
            }
        }
        if (hand.holds()) {
            if (barred) {
                // The forearm rolls round what it bars: it presses where that is nearest.
                skin = block.radius+palm; hand.held = in_frame(other.at.facing, at_bar+(skin/apart(low, at_bar))*(low-at_bar)-zone.centre);
            }
            goal = zone.centre+from_frame(other.at.facing, hand.held);
            const V3 normal = goal-zone.nearest(goal), way = goal-arm.shoulder; const double length = size(way); const V3 line = barred ? (-1/size(normal))*normal : (1/length)*way;
            const double parting = dot(closes, flat(line)); double meant;
            if (want.push >= 0) meant = want.push*ARM_PUSH*std::min(1., std::max(0., (full-length)/(.05*h)))*std::min(YIELDING, std::max(0., 1-parting/ARM_SPEED));
            else meant = want.push*ARM_PULL*std::min(1., std::max(0., (length-.4*full)/(.05*h)))*std::min(YIELDING, std::max(0., 1+parting/ARM_SPEED));
            const double able = p.bracing()*p.mass; meant *= able;
            if (!p.gait.airborne()) {
                const double level = size(flat(line)); const V2 away = level ? ((want.push >= 0 ? -1 : 1)/level)*flat(line) : V2{0, 0}, centre = p.offset();
                double holds = GRAVITY*std::min(p.grip, footing(Moment(p.gait, p.place(), {0, 0}, facing, h), away, given(centre.x) ? &centre : nullptr));
                // Moving into the push, its own momentum gives some of it too.
                if (want.push > 0) holds += std::max(0., -parting)/READY;
                holds *= p.mass/using_; meant = std::max(-holds, std::min(holds, meant));
            }
            // A closed hand also holds back what pulls it straight, until its grip gives.
            double force = hand.force+(meant-hand.force)*std::min(1., FORCE_RATE*dt);
            if (want.grip && length > full) force = std::min(force, -LIMB_STIFFNESS*(length-full));
            if (force < -want.grip*HAND_GRIP*able || (!want.grip && (length > full || -dot(line, normal)/skin < SLIP))) lets_go();     // torn loose, or slid off
            else {
                out.impulse = (force*dt)*flat(line); out.at = goal; out.gives = true; hand.force = force;
                (force > 0 ? hand.pushed : hand.pulled) += force ? size(out.impulse) : 0;
            }
        }
    } else lets_go();
    double reaches = 1;
    if (wards) {
        if (!hand.given()) hand = goes_for(own, 0);
        // Close in, not out to the ball: just over a hand's length from the middle of its head, where the ball comes at it, so that its fingers clear
        // its face. Each palm goes there from its own shoulder's side, its wrist a hand away and half a hand down as it slants in.
        const double fast = size(danger.flies), off = 1.2*HAND_LENGTH*h; const V3 way = (1/fast)*danger.flies, head = press.body(which).rod[0].centre;
        const V3 spot = head+(off/size(danger.at))*danger.at; V3 back = arm.shoulder-spot;
        back = back-dot(back, way)*way; back = (HAND_LENGTH*h/size(back))*back; back.z /= 2;
        goal = spot+back; goal = head+std::max(1., off/apart(goal, head))*(goal-head); reaches = std::min(1., fast/GUARD_FULL);
        if (p.dive.given()) { const Posed lies(press.body(which).person); goal = root+(p.dive.slide() ? lies.slid(goal-arm.shoulder, true) : lies.rotated(goal-arm.shoulder, press.time, true)); }
    }
    const bool barring = hand.arm.bar && folds;
    if (given(goal.x) && !barring) {
        // No arm goes far round behind: there it stops short, and lets go.
        const double turn = facing+trunk_turn(p.gait); const V3 to = in_frame(turn, goal-root), least = in_front(to, side);
        if (apart(to, least) > 1e-9) { goal = root+from_frame(turn, least); lets_go(); }
    }
    const bool aims = given(goal.x); const double meant = aims*reaches; const Settling left = settle(hand.arm.share-meant, hand.rate, dt, LEAN_STIFFNESS);
    hand.arm.share = meant+left.offset; hand.rate = left.rate;
    if (aims) {
        // Folding, the hand goes to where the bar has it, not into the gap that closes.
        goal = barring ? hand.arm.wrist : in_frame(facing, goal-here);
        // A hand moves no faster than its arm to a new place, also from barring to holding and back.
        if (hand.arm.share > .1) goal = towards(hand.arm.goal, goal, ARM_SPEED*dt);
        hand.arm.goal = goal;
    } else if (hand.arm.share < .005) hand = none<Hand>();
}

}

// How far it is to turn (its waist, its hips from its heading; radians, + left) for its arm to bar a body behind it: no further than it has to.
void turns_to_bar(const Press &press, const Player &p, double &waist, double &hips)
{
    waist = hips = 0;
    if (p.dive.given()) return;
    const double facing = given(p.active.watch[0]) ? p.at.facing : p.active.facing;
    for (Side side : {LEFT, RIGHT}) {
        const Want &want = p.wants[side]; const int rival = want.given() && want.push >= 0 && !want.grip ? press.find(want.who) : -1;
        if (rival < 0 || size(p.velocity()) > SIDE_ON_SPEED) continue;
        const Player &other = press.players[rival]; const V2 gap = other.place()-p.place(); const double apart = std::max(1e-9, size(gap));
        const double coming = std::max(0., dot(p.velocity()-other.velocity(), gap)/apart);
        if (apart-coming*SIDE_ON_TIME > SIDE_ON_NEAR*p.height) continue;
        int n = 0;
        for (; n < 16; n++) {
            const V2 f = heading(facing+sign(side)*(5*n*PI/180)), at = gap+(sign(side)*SHOULDER_OUT*p.height)*rightwards(f);
            if (-dot(at, f) <= BAR_BEHIND*size(at)) break;
        }
        const double turn = n ? (5*n+5)*PI/180 : 0;
        waist = sign(side)*std::min(turn, TRUNK_ROTATION); hips = sign(side)*std::max(0., turn-TRUNK_ROTATION);
        return;
    }
}

// The player tipping, as it springs, into a rival beside it that it sees or feels: the braver and stronger the more, the timid a little away. Once
// off the turf it has nothing to change that with.
void leans_in(const Press &press, int which)
{
    Player &p = press.players[which];
    if (!p.jump.given() || !p.gait.hops() || p.gait.flies()) return;
    int rival = -1; double near = FAR;
    for (int i = 0; i < press.many; i++) {
        const Player &other = press.players[i]; const double far = size(other.place()-p.place());
        if (i != which && far < near && (sees(p, other.place()) || knows(p, press.who[i]))) { near = far; rival = i; }
    }
    p.jump.lean = {0, 0};
    if (!(0 < near && near < .6*p.height)) return;
    const double strong = given(p.strength) ? share(p.strength/99) : .5, steady = (given(p.balance) ? share(p.balance/99) : .7)*p.freshness;
    const double tips = LEAN_IN*(1.25*p.bravery-.25)*(.4+.6*strong)*p.freshness+LEAN_MESS*(1.2-steady)*std::sin(97*p.jump.launched_at);
    p.jump.lean = (tips/near)*(press.players[rival].place()-p.place());
}

// What every reaching hand does this tick, its pushes on both bodies, and the push each player gets ready for by meaning to push or pull.
//
// An arm carries its force along its own line, from shoulder to hand, no more than its muscles give and none once it is straight. Nobody means to
// push or pull harder than their feet and momentum can hold.
void use_arms(Press &press)
{
    for (int i = 0; i < press.many; i++) {
        press.swung[i] = swung_at_head(press, i);
        Player &p = press.players[i]; Want arms[2]; holds_off(press, i, arms);
        const int using_ = arms[LEFT].given()+arms[RIGHT].given(); const Danger danger = wards_off(press, i);
        if (!using_ && !danger.given() && !p.hands[LEFT].given() && !p.hands[RIGHT].given()) continue;
        for (Side side : {LEFT, RIGHT}) {
            Reached out; use_arm(press, i, side, arms[side], using_, danger, p.hands[side], out);
            if (out.sets) { press.awaited[i] = press.ready[i] = out.ready; press.awaits[i] = press.sets[i] = true; }
            if (!out.gives) continue;
            const int rival = press.find(arms[side].who);
            press.notice(i, rival); press.notice(rival, i);
            for (int key : {rival, i}) {
                const V2 impulse = (key == rival ? 1. : -1.)*out.impulse;
                press.pushes[key].push_back({impulse, out.at.z, cross(flat(out.at)-press.players[key].middle(), impulse)});
            }
        }
    }
}
