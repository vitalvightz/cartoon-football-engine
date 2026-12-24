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
        // The shin ends inside of the ankle's joint. It faces as the toes do, the boot's part furthest from there.
        V3 toes = {}; double far = -1;
        for (const Bar &part : leg.boot) if (const V3 v = middle(part.one, part.other)-leg.ankle; dot(v, v) > far) { toes = v; far = dot(v, v); }
        const V3 up = unit(leg.knee-leg.ankle), inside = (-sign(side)*SHIN_INSIDE*height)*cross(up, unit(across(toes, up)));
        half.shin = bone(leg.knee, leg.ankle+inside, build.radius[SHIN_], SHIN_TAPER);
        half.thigh = bone(between(leg.hip, legs[other(side)].hip, in), leg.knee, build.radius[THIGH_], THIGH_TAPER);
        half.upper = bone(arms[side].shoulder, arms[side].elbow, build.radius[UPPER], UPPER_TAPER);
        half.fore = bone(arms[side].elbow, arms[side].wrist, build.radius[FORE], FORE_TAPER);
        half.hand = {arms[side].wrist, arms[side].wrist, build.radius[HAND], 0};
    }
    return out;
}
