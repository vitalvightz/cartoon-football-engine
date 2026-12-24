"""Placing arms and legs: joint solving within anatomical limits. The solving is C++: native/body/limbs.cpp."""
import math
from .maths import _solve

def solve_limb(root, target, bend, upper, lower, *, max_bend=math.pi):
    """(joint, reachable end) of a two-boned limb; ``bend`` is the way its
    joint points, ``max_bend`` how far it bends from straight. Lengths are metres."""
    v = _solve('solve_limb', *root, *target, *bend, upper, lower, max_bend)
    return tuple(v[:3]), tuple(v[3:6])


def solve_leg(hip, target, floor, upper, lower, forward, side, bend=None, tilt=0.):
    """(knee, ankle) as near ``target`` as hip and knee allow, the ankle no
    lower than ``floor``; ``tilt`` is how far the pelvis is up on its left."""
    v = _solve('solve_leg', *hip, *target, floor, upper, lower, *forward[:2], side == 'right', *(bend or forward)[:2], tilt)
    return tuple(v[:3]), tuple(v[3:6])


def hip_angles(hip, knee, forward, side, tilt=0.):
    """(flexion, abduction) of a thigh on a pelvis whose left side is ``tilt`` up."""
    return tuple(_solve('hip_angles', *hip, *knee, *forward[:2], side == 'right', tilt)[:2])


def ankle_tilt(shin, forward, side, level=math.nan):
    """(pitch, roll) of a boot that tips with its shin once the ankle has bent
    as far as it goes. Off its feet (``level``: the turf's pitch to it) a shin points anywhere."""
    return tuple(_solve('ankle_tilt', *shin, *forward[:2], side == 'right', level)[:2])


def bounded_lean(lean):
    """Project trunk lean onto a coupled sagittal and lateral envelope."""
    return tuple(_solve('bounded_lean', *lean)[:2])


def arm_joints(zones, side):
    """(shoulder, elbow, wrist) of a posed arm, before or after it has its bones."""
    hand = next(z for z in zones if z.zone == side+'_hand'); wrist = hand.centre if hand.axis is None else tuple(c+a for c,a in zip(hand.centre, hand.axis))
    arm = [z for z in zones if z.zone == side+'_arm']
    if arm[0].axis is not None:
        return *(tuple(c+s*a for c,a in zip(arm[0].centre, arm[0].axis)) for s in (1, -1)), wrist
    _, upper, lower = (z.centre for z in arm)
    elbow = tuple(2*l-w for l,w in zip(lower, wrist))
    return tuple(2*u-e for u,e in zip(upper, elbow)), elbow, wrist
