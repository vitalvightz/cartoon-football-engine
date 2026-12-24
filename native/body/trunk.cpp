#include "body/upper.hpp"
#include "constants.hpp"

V3 trunk_axis(const Upper &u) { return unit(middle(u.chest[0], u.chest[1])-middle(u.torso[0][1], u.torso[1][1])); }

double trunk_turn(const Gait &gait)
{
    const double speed = size(gait.velocity), sideways = -std::tan(gait.lean.y)*GRAVITY;
    return std::clamp(TRUNK_LEAD*(sideways/std::max(1., speed)+on_the_spot(speed)*gait.spin)+gait.guard, -TRUNK_ROTATION, TRUNK_ROTATION);
}

double shoulders_turn(const Gait &gait, double height, double look)
{
    Swing arms[2];
    arm_swing(gait, height, arms);
    const double helps = std::copysign(std::max(0., std::abs(look)-NECK_EASY), look);
    const double turn = trunk_turn(gait)-SHOULDERS_SWING*(arms[LEFT].shoulder-arms[RIGHT].shoulder)/2+helps;
    return std::clamp(std::max(look-NECK_TURN, std::min(look+NECK_TURN, turn)), -SPINE_TWIST, SPINE_TWIST);
}

void bend_spine(Upper &u, double height, V2 forward, V2 pelvis, double turn, double bend, Gaze gaze, double upright)
{
    const V2 left = leftwards(forward);
    const V3 hips = middle(u.torso[LEFT][0], u.torso[RIGHT][0]), up = trunk_axis(u), back = unit(across(raised(-1*forward, 0), up));
    // Hips and neck stay on the line it leans along; between, the low back bends evenly up to the ribs, which are straight.
    const double ribs = .10, neck = SHOULDER+.01-.55, bow = BACK_BENDS/(1-BACK_BENDS/2)*bend/2*ribs*(1-ribs/neck)*height;
    struct Turn { double c, s; };
    const Turn all = {std::cos(turn), std::sin(turn)}, low = {std::cos(LOW_TWIST*turn), std::sin(LOW_TWIST*turn)};
    auto move = [&](V3 &p, double at, Turn t) {
        const V3 v = p-hips; const double high = dot(v, up); const V3 flat = v-high*up;
        p = hips+high*up+t.c*flat+t.s*cross(up, flat)+(bow*std::max(0., (neck-at)/(neck-ribs)))*back;
    };
    const V3 over = raised(std::cos(pelvis.y)*(std::cos(pelvis.x)*left+std::sin(pelvis.x)*forward), std::sin(pelvis.y));
    const double wide = apart(u.torso[LEFT][0], u.torso[RIGHT][0])/2;
    for (Side side : {LEFT, RIGHT}) {
        u.torso[side][0] = hips+(sign(side)*wide)*over;
        move(u.torso[side][1], ribs, low);
        move(u.chest[side], .21, all);
        for (V3 &p : u.arm[side]) move(p, .22, all);
        move(u.hand[side], .22, all);
    }
    // (the skull nods on top of the neck: half of it moves the head.)
    const V3 joint = hips+neck*height*up, ribs_up = trunk_axis(u), line = unit(ribs_up+upright*NECK_LEVELS*(V3{0, 0, 1}-ribs_up));
    const V3 ahead = unit(across(raised(heading(gaze.heading), 0), line)); const double nod = upright*gaze.down/2;
    u.head = joint+apart(u.head, joint)*(std::cos(nod)*line+std::sin(nod)*ahead);
}
