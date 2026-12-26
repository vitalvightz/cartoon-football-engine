// Boots: their parts, how they bend and how they rest on the turf.
#pragma once
#include "body/limbs.hpp"

struct Bar { V3 one, other; double radius, taper; };    // round a bone: from the end nearer the trunk; thicker by ``taper`` there, and thinner at the other

constexpr int BOOT_PARTS = 10;
struct BootPart { V3 ends[2]; double radius; bool toe, stud; };
// A boot in the foot's frame, the ankle at the origin: x from heel to toe, y to the foot's own left, z up. Its toes turn about ``axis`` through ``root``.
struct BootShape { BootPart part[BOOT_PARTS]; V3 root, axis; BootShape(double height, Side side); };

// Its parts in the world. pitch > 0 lifts the toes, roll > 0 the foot's right edge, toe > 0 bends the toes up at the ball of the foot.
void pose_boot(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll, double toe, Bar out[BOOT_PARTS]);
// The same, turned only as far as keeps it out of the turf, its toes bent up on it. Its studs sink in.
void fit_boot(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll, double ground, Bar out[BOOT_PARTS]);
// Where the ankle goes as the boot tips by ``roll`` onto an edge of its sole that stays where it is.
V3 on_edge(const BootShape &boot, V3 ankle, V2 forward, double pitch, double roll);
