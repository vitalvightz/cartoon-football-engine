#include "body/upper.hpp"
#include "constants.hpp"

Build::Build(double height, double mass, const double limbs[4]) : wide{}
{
    const double heavy = mass/(height*height)/AVERAGE_BUILD, slim = height*std::pow(height/AVERAGE_STATURE, SLIMMER);
    for (int i = 0; i < PARTS; i++) radius[i] = slim*THICK[2*i]*std::pow(heavy, THICK[2*i+1]);
    const Part own[] = {THIGH_, SHIN_, UPPER, FORE}, girth[] = {CHEST, RIBS, WAIST, PELVIS};       // as in body.LIMB_SPREAD and body.GIRTH
    for (int i = 0; i < 4; i++) radius[own[i]] *= limbs[i];
    for (int i = 0; i < 4; i++) wide[girth[i]] = (slim*GIRTH[2*i]*std::pow(heavy, GIRTH[2*i+1])-TAU*radius[girth[i]])/4;
}

static Bar bone(V3 one, V3 other, double radius, double taper = 0) { return {one, other, radius, taper*radius}; }

// Head, neck and trunk between two shoulders.
void trunk_bones(const Upper &u, V3 left, V3 right, double height, const Build &build, Solid &out)
{
    const V3 throat = middle(left, right), up = unit(u.head-throat);
    // Its crown is where the player's height is measured to.
    const V3 skull = u.head+((1-SKULL-.94)*height-build.radius[HEAD])*up;
    out.head = bone(skull+SKULL*height*up, skull-SKULL*height*up, build.radius[HEAD]);
    out.neck = bone(skull, throat, build.radius[NECK]);
    // From the hips up, between the three pairs the layout gives the trunk.
    const double levels[] = {.55, .65, .76}; const V3 pairs[3][2] = {{u.torso[0][0], u.torso[1][0]}, {u.torso[0][1], u.torso[1][1]}, {u.chest[0], u.chest[1]}};
    const Part parts[] = {PELVIS, WAIST, RIBS, CHEST};
    for (int i = 0; i < 4; i++) {
        const double at = TRUNK_LEVELS[i]; const int low = at < .65 ? 0 : 1; const double share = (at-levels[low])/(levels[low+1]-levels[low]);
        const V3 one = between(pairs[low][0], pairs[low+1][0], share), other = between(pairs[low][1], pairs[low+1][1], share), mid = middle(one, other);
        const V3 half = build.wide[parts[i]]*unit(one-other);
        out.trunk[i] = bone(mid+half, mid-half, build.radius[parts[i]]);
    }
    out.shoulders = bone(left, right, build.radius[SHOULDERS]);
}

// From an ankle's joint to the end of the shin inside of it. It faces as the toes do, the boot's part furthest from there.
static V3 shin_inside(Side side, V3 knee, V3 ankle, const Bar boot[BOOT_PARTS], double height)
{
    V3 toes = {}; double far = -1;
    for (int i = 0; i < BOOT_PARTS; i++) if (const V3 v = middle(boot[i].one, boot[i].other)-ankle; dot(v, v) > far) { toes = v; far = dot(v, v); }
    const V3 up = unit(knee-ankle);
    return (-sign(side)*SHIN_INSIDE*height)*cross(up, unit(across(toes, up)));
}

Solid bones(const Upper &u, const Leg legs[2], const Joints arms[2], double height, const Build &build)
{
    Solid out;
    trunk_bones(u, arms[LEFT].shoulder, arms[RIGHT].shoulder, height, build, out);
    // At the hip a thigh is deeper than wide: as a round bar it lies further in, so that it stands out no wider than the pelvis.
    const double hips = apart(legs[LEFT].hip, legs[RIGHT].hip);
    const double in = std::max(0., hips/2+(1+THIGH_TAPER)*build.radius[THIGH_]-build.radius[PELVIS]-build.wide[PELVIS])/hips;
    for (Side side : {LEFT, RIGHT}) {
        const Leg &leg = legs[side]; Half &half = out.side[side];
        std::copy(leg.boot, leg.boot+BOOT_PARTS, half.boot);
        half.shin = bone(leg.knee, leg.ankle+shin_inside(side, leg.knee, leg.ankle, leg.boot, height), build.radius[SHIN_], SHIN_TAPER);
        half.thigh = bone(between(leg.hip, legs[other(side)].hip, in), leg.knee, build.radius[THIGH_], THIGH_TAPER);
        half.upper = bone(arms[side].shoulder, arms[side].elbow, build.radius[UPPER], UPPER_TAPER);
        half.fore = bone(arms[side].elbow, arms[side].wrist, build.radius[FORE], FORE_TAPER);
        half.hand = {arms[side].wrist, arms[side].wrist, build.radius[HAND], 0};
    }
    return out;
}

namespace {

struct Lump { double share; V3 at; double about, over; };       // of its mass; its own inertia about the upright axis and about a level one, m2
constexpr int LUMPS = 16;

Lump lump(const Bar &b, int limb)
{
    const double *own = LIMBS+4*limb, length = dot(b.one-b.other, b.one-b.other), up = square(b.one.z-b.other.z)/length;
    return {own[0], between(b.one, b.other, own[1]), length*(square(own[2])*(1-up)+square(own[3])*up), length*square(own[2])};
}

void lumps(const Solid &s, double height, Lump *out)
{
    for (const Half &half : s.side) {
        const Bar *own[] = {&half.upper, &half.fore, &half.thigh, &half.shin};      // as in body.LIMBS
        for (int i = 0; i < 4; i++) *out++ = lump(*own[i], i);
        *out++ = {HAND_MASS, middle(half.hand.one, half.hand.other), 0, 0};
        V3 foot = {};
        for (const Bar &part : half.boot) foot = foot+(.5/BOOT_PARTS)*(part.one+part.other);
        *out++ = {FOOT_MASS, foot, square(.25*FOOT*height), square(.25*FOOT*height)};
    }
    *out++ = {HEAD_MASS, middle(s.head.one, s.head.other), square(.045*height), square(.055*height)};
    V3 at[4];
    for (int i = 0; i < 4; i++) at[i] = middle(s.trunk[i].one, s.trunk[i].other);
    const V3 thirds[] = {middle(at[0], at[0]), middle(at[1], at[2]), middle(at[3], at[3])};
    for (int i = 0; i < 3; i++) *out++ = {TRUNK_MASS[3*i], thirds[i], square(TRUNK_MASS[3*i+1]*height), square(TRUNK_MASS[3*i+2]*height)};
}

V3 centre(const Lump *all, double &whole)
{
    V3 at = {}; whole = 0;
    for (int i = 0; i < LUMPS; i++) { at = at+all[i].share*all[i].at; whole += all[i].share; }
    return (1/whole)*at;
}

}

Weight weigh(const Solid &s, double height)
{
    Lump all[LUMPS]; lumps(s, height, all); double whole, turn = 0, level = 0; const V3 at = centre(all, whole);
    for (const Lump &one : all) {
        const V3 v = one.at-at; const double level_out = dot(flat(v), flat(v));
        turn += one.share*(one.about+level_out); level += one.share*(one.over+level_out/2+v.z*v.z);
    }
    return {at, turn/whole, level/whole};
}

double swung(const Solid &was, const Solid &now, double height, double turned)
{
    Lump one[LUMPS], two[LUMPS]; lumps(was, height, one); lumps(now, height, two);
    double whole, turns = 0, inertia = 0; const V2 from = flat(centre(one, whole)), to = flat(centre(two, whole)), way = heading(turned);
    for (int i = 0; i < LUMPS; i++) {
        const V2 v = flat(one[i].at)-from, at = v.x*way+v.y*leftwards(way);
        turns += one[i].share*cross(at, flat(two[i].at)-to); inertia += one[i].share*(one[i].about+dot(at, at));
    }
    return -turns/inertia;
}

double firmness(const Solid &s, double height, V2 forward, V2 face, int bone, V3 point)
{
    const Bar &b = bars(s)[bone]; const V3 axis = .5*(b.one-b.other), mid = middle(b.one, b.other), ahead = raised(forward, 0);
    // Its skin nearest to the point.
    const double length = dot(axis, axis), along = length ? std::clamp(dot(point-mid, axis)/length, -1., 1.) : 0;
    const V3 on = mid+along*axis; const double far = apart(on, point); const V3 skin = on+((b.radius+along*b.taper)/(far ? far : 1))*(point-on);
    double hard = 0;
    // All of a spot as far as it reaches, none from half as far again.
    const auto spot = [&](double at, V3 way, double reach, double there) {
        hard += (1-smooth(2*(apart(skin, mid+at*axis+(b.radius+at*b.taper)*way)/(reach*height)-1)))*(there-hard);
    };
    if (bone >= 2+2*A_HALF) { const Part trunk[] = {PELVIS, WAIST, RIBS, CHEST, SHOULDERS}; return FIRM[trunk[bone-2-2*A_HALF]]; }
    if (bone == 1) return FIRM[NECK];
    if (bone == 0) { hard = FIRM[HEAD]; spot(-1, unit(across(raised(face, 0), unit(axis))), FACED, FACE); return hard; }
    const Side side = bone < 2+A_HALF ? LEFT : RIGHT; const int part = (bone-2)%A_HALF-BOOT_PARTS; const Half &half = s.side[side];
    if (part < 0) return FIRM[PARTS];           // a boot
    const Part own[] = {SHIN_, THIGH_, UPPER, FORE, HAND};
    hard = FIRM[own[part]];
    if (part == 4) return hard;
    // The side a joint folds to; straight, the one it would.
    const auto inside = [](V3 one, V3 joint, V3 other, V3 straight) { return unit(unit(one-joint)+unit(other-joint)+.02*straight); };
    // The points of a knee and an elbow are bone, the hollows inside them flesh.
    const bool leg = part < 2; const double end = own[part] == THIGH_ || own[part] == UPPER ? -1 : 1; V3 fold;
    if (leg) {
        const V3 in = shin_inside(side, half.shin.one, half.shin.other, half.boot, height);
        // A knee is a hinge: it folds as the toes point, not sideways.
        fold = unit(across(inside(half.thigh.one, half.shin.one, half.shin.other-in, -ahead), unit(in)));
    } else { const Joints arm = joints(s, side); fold = inside(arm.shoulder, arm.elbow, arm.wrist, forearm_frame(arm, side, forward, 0).thumb); }
    spot(end, -fold, leg ? KNEECAP_SPOT : ELBOW_SPOT, BONE); spot(end, fold, HOLLOW, MUSCLE);
    if (own[part] == SHIN_) for (double at : {.6, .2}) spot(at, unit(across(fold, unit(axis))), CALF, MUSCLE);
    return hard;
}

// A hand's place from its shoulder brought round to where arms go (body/shape.py: in_front).
V3 in_front(V3 point, Side side)
{
    const V3 first = {OUT_FRONT[0], sign(side)*OUT_FRONT[1], OUT_FRONT[2]}; const double far = std::max(1e-9, size(point)), along = std::clamp(dot(point, first)/far, -1., 1.);
    if (std::acos(along) <= REACH_ROUND) return point;
    const V3 aside = (1/far)*point-along*first;
    return far*(std::cos(REACH_ROUND)*first+(std::sin(REACH_ROUND)/std::max(1e-9, size(aside)))*aside);
}
