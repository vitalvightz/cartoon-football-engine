#include "body/boots.hpp"
#include "constants.hpp"

BootShape::BootShape(double height, Side side)
{
    const double length = FOOT*height, out = sign(side), sole = -ANKLE*height-BOOT_SOLE;
    int n = 0;
    for (const double *row = BOOT_BARS; n < 7; row += 8, n++) {
        const double radius = row[0]*length+BOOT_UPPER;
        part[n] = {{}, radius, row[7] != 0, false};
        for (int end : {0, 1}) {
            const double *at = row+1+3*end;             // (along, across, height over the sole; 0: it rests on it)
            part[n].ends[end] = {(at[0]-ANKLE_FROM_HEEL)*length, out*at[1]*length, sole+(at[2] ? BOOT_SOLE+at[2]*length : radius)};
        }
    }
    part[2].ends[0].x += TOE_ROOM;                      // the tip of the big toe's bar
    for (const double *row = BOOT_STUDS; n < BOOT_PARTS; row += 5, n++) {
        part[n] = {{}, STUD_TIP, row[4] != 0, true};
        for (int end : {0, 1}) part[n].ends[end] = {(row[2*end]-ANKLE_FROM_HEEL)*length, out*row[2*end+1]*length, sole-STUDS+STUD_TIP};
    }
    // The roots of the big and little toes. A positive turn about the line through them bends the toes the same way on both feet.
    const V3 first = part[2].ends[1], fifth = part[3].ends[1];
    root = fifth; axis = std::copysign(1/apart(first, fifth), first.y-fifth.y)*(first-fifth);
}

namespace {

struct Turned {                                         // a boot turned by pitch and roll
    double cp, sp, cr, sr;
    Turned(double pitch, double roll) : cp(std::cos(pitch)), sp(std::sin(pitch)), cr(std::cos(roll)), sr(std::sin(roll)) {}
    double up(V3 p) const { return p.x*sp+(p.y*sr+p.z*cr)*cp; }
    V3 operator()(V3 p, V2 forward) const
    {
        const double across = p.y*cr-p.z*sr, high = p.y*sr+p.z*cr;
        return raised((p.x*cp-high*sp)*forward+across*leftwards(forward), p.x*sp+high*cp);
    }
};

struct Bent {                                           // toes bent up at the ball of the foot
    const BootShape &boot; double c, s;
    Bent(const BootShape &boot, double toe) : boot(boot), c(std::cos(toe)), s(-std::sin(toe)) {}
    V3 operator()(V3 p) const { const V3 v = p-boot.root; return boot.root+c*v+s*cross(boot.axis, v)+((1-c)*dot(v, boot.axis))*boot.axis; }
};

}

void pose_boot(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll, double toe, Bar out[BOOT_PARTS])
{
    const Turned turned(pitch, roll); const Bent bent(boot, toe);
    for (int n = 0; n < BOOT_PARTS; n++) {
        const BootPart &p = boot.part[n];
        auto place = [&](V3 end) { return ankle+turned(toe && p.toe ? bent(end) : end, forward); };
        out[n] = {place(p.ends[0]), place(p.ends[1]), p.radius, 0};
    }
}

void fit_boot(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll, double ground, Bar out[BOOT_PARTS])
{
    const double floor = ground-ankle.z-1e-12;
    // The foot gives up pitch and roll towards level until its heel, midfoot and ball clear the ground and the toes can
    // too, bent up as far as they go; then they bend only as far as needed.
    V3 low[2*BOOT_PARTS]; double least[2*BOOT_PARTS]; int ends = 0;
    const Bent most(boot, TOE_EXTENSION);
    for (const BootPart &p : boot.part) if (!p.stud) for (V3 end : p.ends) { low[ends] = p.toe ? most(end) : end; least[ends++] = floor+p.radius; }
    auto clears = [&](double scale) {
        const Turned turned(scale*pitch, scale*roll);
        for (int i = 0; i < ends; i++) if (turned.up(low[i]) < least[i]) return false;
        return true;
    };
    if (!clears(1)) {
        double fits = 0, high = 1;
        for (int i = 0; i < 30; i++) { const double mid = (fits+high)/2; (clears(mid) ? fits : high) = mid; }
        pitch *= fits; roll *= fits;
    }
    // Turning about the axis, an end of a toe part rises as a cosine of the bend: it bends to where that first has it on
    // the turf (measured so that a foot tipped past upright does not lose a whole turn). The roots are on the axis.
    const Turned turned(pitch, roll);
    double toe = 0;
    for (int n = 0; n < BOOT_PARTS; n++) {
        const BootPart &p = boot.part[n];
        if (!p.toe || p.stud) continue;
        for (int end : {0, 1}) {
            if (end == 1 && n < 4) continue;
            const V3 tip = p.ends[end];
            if (turned.up(tip)-p.radius >= floor) continue;
            const V3 off = tip-boot.root; const double along = dot(off, boot.axis);
            const double still = turned.up(boot.root+along*boot.axis)-p.radius-floor, turns = turned.up(off-along*boot.axis), rises = -turned.up(cross(boot.axis, off));
            toe = std::max(toe, PI/2-std::atan2(turns, rises)-std::acos(std::clamp(-still/std::hypot(rises, turns), -1., 1.))+1e-9);
        }
    }
    pose_boot(boot, ankle, forward, pitch, roll, std::min(toe, TOE_EXTENSION), out);
}

V3 on_edge(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll)
{
    const Turned flat(pitch, 0), tipped(pitch, roll);
    // The lowest the sole is so. (The toes bend out of the way, all but the roots of the first two bars.)
    auto lowest = [&](const Turned &turned) {
        double low = FAR;
        for (int n = 0; n < 7; n++) for (int end : {0, 1})
            if (const BootPart &p = boot.part[n]; !p.toe || (end && n < 4)) low = std::min(low, turned.up(p.ends[end])-p.radius);
        return low;
    };
    const V3 one = boot.part[0].ends[0], two = boot.part[1].ends[0], edge = one.y*roll <= two.y*roll ? one : two;
    const double ahead = (edge.y*tipped.sr+edge.z*tipped.cr-edge.z)*flat.sp, across = edge.y-(edge.y*tipped.cr-edge.z*tipped.sr);
    return ankle+raised(ahead*forward+across*leftwards(forward), lowest(flat)-lowest(tipped));
}
