"""Engine body geometry extraction, binary frame packing, and scientific telemetry.

All geometry and physical measurements come directly from the C++/Python engine
(`physics.body_zones`, `body.fingers`, `soles`, `Gait`, `BallState`, `last_pushes`).
Nothing here simulates or approximates movement independently of the engine.
"""
from __future__ import annotations

import functools
import math
from typing import Callable

import numpy as np

from scenes import BALL_RADIUS, deep, pc
from body import JOINT_HOLD, KNEE_LIGAMENTS, STUD_TIP, arm_joints, fingers
from movement.traits import LEGS
from soles import boot_parts, plate, sole_of, studs

GRAVITY = 9.81

# Distinct kits: (shirt, shorts, socks) for Red ('a'), Blue ('b'), Green ('c')
KIT = {
    'a': ((218, 52, 48), (34, 38, 48), (218, 52, 48)),
    'b': ((38, 108, 218), (244, 246, 250), (38, 108, 218)),
    'c': ((34, 166, 92), (242, 245, 248), (34, 166, 92)),
}
DEFAULT_KIT = ((230, 165, 36), (38, 40, 48), (230, 165, 36))
HAIR = {
    'a': (32, 26, 24),
    'b': (74, 48, 32),
    'c': (116, 84, 44),
}
DEFAULT_HAIR = (50, 40, 32)
SKIN = (226, 178, 142)
BOOT = (28, 28, 34)
STUD = (204, 208, 216)

ZONE_PALETTE = {
    'head': (236, 188, 152),
    'neck': (210, 162, 128),
    'chest': (76, 146, 238),
    'torso': (58, 118, 210),
    'arm': (108, 182, 246),
    'hand': (240, 196, 160),
    'thigh': (82, 196, 136),
    'shin': (62, 168, 114),
    'foot': (242, 186, 66),
}

PART_WORD = {
    'torso': 'trunk',
    'chest': 'chest',
    'neck': 'neck',
    'thigh': 'thigh',
    'shin': 'shin',
    'foot': 'foot',
    'head': 'head',
    'arm': 'arm',
    'hand': 'hand',
}


def zone_word(z) -> str:
    if z.zone == 'torso' and z.centre[2] < 1.1:
        return 'hip'
    return PART_WORD.get(z.zone.split('_')[-1], z.zone)


def joints(zs) -> dict:
    """3D joint positions and Winter (2009) whole-body Centre of Mass from engine zones."""
    by: dict[str, list] = {}
    first: dict[str, object] = {}
    for z in zs:
        by.setdefault(z.zone, []).append((z.centre, z.radius))
        if z.zone not in first:
            first[z.zone] = z
    J: dict = {'zones': by}
    ends = lambda name: [pc.on_bone(first[name], e) for e in (-1.0, 1.0)]
    for s in ('left', 'right'):
        (J[s, 'ankle'], J[s, 'knee']), (_, J[s, 'hip']) = ends(s + '_shin'), ends(s + '_thigh')
        J[s, 'shoulder'], J[s, 'elbow'], J[s, 'wrist'] = arm_joints(zs, s)
    mean_pt = lambda *pts: tuple(sum(c) / len(pts) for c in zip(*pts))
    J['pelvis'] = mean_pt(J['left', 'hip'], J['right', 'hip'])
    J['neck'] = mean_pt(J['left', 'shoulder'], J['right', 'shoulder'])
    J['head'] = by['head'][0][0]
    tot = [(0.497, mean_pt(J['pelvis'], J['neck'])), (0.081, J['head'])]
    mix = lambda a, b, w: tuple(x + w * (y - x) for x, y in zip(a, b))
    for s in ('left', 'right'):
        foot_c = mean_pt(*[c for c, _ in by[s + '_foot']])
        tot += [
            (0.0145, foot_c),
            (0.0465, mix(J[s, 'knee'], J[s, 'ankle'], 0.433)),
            (0.1000, mix(J[s, 'hip'], J[s, 'knee'], 0.433)),
            (0.0280, mix(J[s, 'shoulder'], J[s, 'elbow'], 0.436)),
            (0.0220, mix(J[s, 'elbow'], J[s, 'wrist'], 0.680)),
        ]
    total_w = sum(w for w, _ in tot)
    J['com'] = tuple(sum(w * c[i] for w, c in tot) / total_w for i in range(3))
    return J


@functools.lru_cache(maxsize=256)
def _boot_template(name: str, height_q: float, side: str):
    """Cached local boot + stud template for vectorized rigid transformation."""
    rows = boot_parts(height_q, side)
    stud_bars = [(bool(toes), bar) for toes, stud in studs(name, height_q, side) for bar in stud]
    split = len(stud_bars)
    all_bars = stud_bars + [(bool(toes), bar) for toes, bar in plate(height_q, side)]
    points = np.asarray([(a, b) for _, (a, b, _, _) in all_bars], dtype=np.float64)
    ra_arr = np.asarray([r for _, (_, _, r, _) in all_bars], dtype=np.float32)
    rb_arr = np.asarray([q for _, (_, _, _, q) in all_bars], dtype=np.float32)
    col_arr = np.empty(len(all_bars), dtype=np.float32)
    col_arr[:split] = pack_rgb(STUD)
    col_arr[split:] = pack_rgb(BOOT)
    groups = np.asarray([toes for toes, _ in all_bars], dtype=bool)
    fits = []
    for toes in (False, True):
        pick = [n for n, row in enumerate(rows) if bool(row[3]) == toes]
        A = np.asarray([end for n in pick for end in rows[n][:2]], dtype=np.float64)
        a_mean = A.mean(axis=0)
        fits.append((pick, A - a_mean, a_mean, groups == toes))
    return points, ra_arr, rb_arr, col_arr, fits, split


def worn_fast_packed(boot, name: str, height: float, side: str, p_idx: float) -> np.ndarray:
    """Vectorized boot + stud transform returning a ready-to-concat (N, 10) float32 block."""
    points, ra_arr, rb_arr, col_arr, fits, _ = _boot_template(name, round(float(height), 4), side)
    out = np.empty_like(points)
    for pick, A_centered, a_mean, mask in fits:
        B = np.asarray([pc.on_bone(boot[n], s) for n in pick for s in (1.0, -1.0)], dtype=np.float64)
        b_mean = B.mean(axis=0)
        u, _, vt = np.linalg.svd(A_centered.T @ (B - b_mean))
        det = float(np.linalg.det(vt.T @ u.T))
        turn = vt.T @ np.diag((1.0, 1.0, det)) @ u.T
        out[mask] = (points[mask] - a_mean) @ turn.T + b_mean
    block = np.empty((len(ra_arr), 10), dtype=np.float32)
    block[:, 0:3] = out[:, 0, :]
    block[:, 3] = ra_arr
    block[:, 4:7] = out[:, 1, :]
    block[:, 7] = rb_arr
    block[:, 8] = col_arr
    block[:, 9] = p_idx
    return block


def worn_fast(boot, name: str, height: float, side: str):
    """Compatibility wrapper returning (stud_bars, plate_bars) tuples."""
    points, ra_arr, rb_arr, _, fits, split = _boot_template(name, round(float(height), 4), side)
    out = np.empty_like(points)
    for pick, A_centered, a_mean, mask in fits:
        B = np.asarray([pc.on_bone(boot[n], s) for n in pick for s in (1.0, -1.0)], dtype=np.float64)
        b_mean = B.mean(axis=0)
        u, _, vt = np.linalg.svd(A_centered.T @ (B - b_mean))
        det = float(np.linalg.det(vt.T @ u.T))
        turn = vt.T @ np.diag((1.0, 1.0, det)) @ u.T
        out[mask] = (points[mask] - a_mean) @ turn.T + b_mean
    bars = [
        (
            (float(out[i, 0, 0]), float(out[i, 0, 1]), float(out[i, 0, 2])),
            (float(out[i, 1, 0]), float(out[i, 1, 1]), float(out[i, 1, 2])),
            float(ra_arr[i]),
            float(rb_arr[i]),
        )
        for i in range(len(ra_arr))
    ]
    return bars[:split], bars[split:]


def pack_rgb(col: tuple[int, int, int]) -> float:
    r, g, b = (max(0, min(255, int(c))) for c in col)
    return float((r << 16) | (g << 8) | b)


def caps(k: str, p, t: float, *, detail: str = 'full', zones=None, joint_map=None):
    """Extract (a, b, ra, rb, rgb) capsules for player `k` at time `t` without duplicate C++ calls."""
    Z = zones if zones is not None else pc.body_zones(k, p, t)
    J = joint_map if joint_map is not None else joints(Z)

    if detail == 'zones':
        out = []
        s1, _, _ = KIT.get(k, DEFAULT_KIT)
        for z in Z:
            part = z.zone.split('_')[-1]
            base = ZONE_PALETTE.get(part, s1)
            col = tuple(int(0.65 * base[i] + 0.35 * s1[i]) for i in range(3))
            a, b = pc.on_bone(z, 1.0), pc.on_bone(z, -1.0)
            out.append((a, b, z.radius + z.taper, z.radius - z.taper, col))
        return out, J, Z

    s1, s2, s3 = KIT.get(k, DEFAULT_KIT)
    hair_col = HAIR.get(k, DEFAULT_HAIR)
    out = []
    seen = set()
    mid = lambda a, b, w: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, a[2] + (b[2] - a[2]) * w)

    for z in Z:
        side, _, part = z.zone.rpartition('_')
        r = z.radius
        if part == 'hand' or (part == 'foot' and r == STUD_TIP and detail in ('full', 'fast_no_boot')):
            continue
        a, b = pc.on_bone(z, 1.0), pc.on_bone(z, -1.0)
        lt = (lambda q: tuple(min(255, int(v + (255 - v) * 0.28)) for v in q)) if side == 'left' else (lambda q: q)
        if part == 'thigh':
            dress = ((0.6, s2), (1.0, SKIN))
        elif part == 'shin':
            dress = ((0.2, SKIN), (1.0, s3))
        elif part == 'arm':
            dress = ((0.6, s1), (1.0, SKIN)) if z.zone not in seen else ((1.0, SKIN),)
        elif part == 'foot':
            dress = ((1.0, STUD if r == STUD_TIP else BOOT),)
        elif part == 'torso':
            dress = ((1.0, s2 if 'torso' not in seen else s1),)
        else:
            dress = ((1.0, s1 if part == 'chest' else SKIN),)
        seen.add(z.zone)
        was = 0.0
        thin = r - z.taper
        r_hi = r + z.taper
        for upto, col in dress:
            out.append((
                mid(a, b, was),
                mid(a, b, upto),
                r_hi + (thin - r_hi) * was,
                r_hi + (thin - r_hi) * upto,
                lt(col),
            ))
            was = upto

    add = lambda a, b, ra, rb, col: out.append((a, b, ra, rb, col))
    h = p.height
    fan = p.gait.style.hand_fan if p.gait else 0.0
    facing_vec = (math.cos(p.facing), math.sin(p.facing), 0.0)
    for s, w in zip(('left', 'right'), p.wrists):
        five = fingers(Z, s, h, facing_vec, w.curl, w.twist, fan, w.spread)
        at = J[s, 'wrist']
        for n, f in enumerate(five):
            add(at, f[0], (0.0135 if n else 0.012) * h, (0.0085 if n else 0.0075) * h, SKIN)
            r0 = (0.0058 if n else 0.0066) * h
            r1 = (0.0048 if n else 0.0058) * h
            for fa, fb in zip(f, f[1:]):
                add(fa, fb, r0, r1, SKIN)
        for fa, fb in zip(five[1:], five[2:]):
            add(fa[0], fb[0], 0.0085 * h, 0.0085 * h, SKIN)

    if detail == 'full':
        sole_name = sole_of(k)
        for s in ('left', 'right'):
            boot_zones = [z for z in Z if z.zone == s + '_foot']
            if len(boot_zones) >= 6:
                stud_bars, plate_bars = worn_fast(boot_zones, sole_name, h, s)
                for bar in stud_bars:
                    add(*bar, STUD)
                for bar in plate_bars:
                    add(*bar, BOOT)

    hd, hr = J['head'], J['zones']['head'][0][1]
    way = p.facing if p.gaze is None else p.facing + max(
        -pc.LOOK_MOST, min(pc.LOOK_MOST, math.remainder(p.gaze[0] - p.facing, math.tau))
    )
    fw = (math.cos(way), math.sin(way))
    up = [a - b for a, b in zip(hd, J['neck'])]
    n_up = math.hypot(*up) or 1.0
    up = [v / n_up for v in up]
    f3 = (*fw, 0.0)
    dt_ = sum(a * b for a, b in zip(f3, up))
    f3 = [a - dt_ * b for a, b in zip(f3, up)]
    q = tuple(h_ - 0.025 * a + 0.025 * b for h_, a, b in zip(hd, f3, up))
    add(tuple(x - 0.02 * b for x, b in zip(q, up)), q, hr * 0.99, hr * 0.99, hair_col)
    nose = tuple(h_ + hr * a - 0.01 * b for h_, a, b in zip(hd, f3, up))
    add(nose, nose, 0.02, 0.02, SKIN)
    return out, J, Z


def _joint_torques_nm(p, J: dict, grf_xy: tuple[float, float]) -> tuple[float, float, float, float]:
    """Compute instantaneous stance joint moments (N*m) at hip, knee, ankle from actual 3D joints & GRF."""
    if p.dive is not None or p.gait is None:
        return 0.0, 0.0, 0.0, 0.0
    bw = float(p.gait.rise[2]) if (p.gait.rise is not None and math.isfinite(p.gait.rise[2])) else 1.0
    fz = max(0.0, bw) * p.mass * GRAVITY
    if fz <= 1e-3:
        return 0.0, 0.0, 0.0, 0.0

    planted = []
    for side in ('left', 'right'):
        ft = getattr(p.gait, side)
        if ft.lift is None:
            planted.append((side, ft.anchor))
    if not planted:
        return 0.0, 0.0, 0.0, 0.0

    com = J['com']
    if len(planted) == 1:
        shares = [(planted[0][0], planted[0][1], 1.0)]
    else:
        d0 = math.hypot(com[0] - planted[0][1][0], com[1] - planted[0][1][1]) + 0.03
        d1 = math.hypot(com[0] - planted[1][1][0], com[1] - planted[1][1][1]) + 0.03
        w0 = d1 / (d0 + d1)
        shares = [(planted[0][0], planted[0][1], w0), (planted[1][0], planted[1][1], 1.0 - w0)]

    hip_t = knee_t = ankle_t = 0.0
    for side, anchor, share in shares:
        fx, fy, f_z = grf_xy[0] * share, grf_xy[1] * share, fz * share
        cop = (anchor[0], anchor[1], 0.0)
        for jname in ('hip', 'knee', 'ankle'):
            jp = J[side, jname]
            rx, ry, rz = cop[0] - jp[0], cop[1] - jp[1], cop[2] - jp[2]
            tx = ry * f_z - rz * fy
            ty = rz * fx - rx * f_z
            tz = rx * fy - ry * fx
            mag = math.sqrt(tx * tx + ty * ty + tz * tz)
            if jname == 'hip':
                hip_t = max(hip_t, mag)
            elif jname == 'knee':
                knee_t = max(knee_t, mag)
            else:
                ankle_t = max(ankle_t, mag)

    strength_norm = 0.75 if p.strength is None else max(0.0, min(1.0, p.strength / 99.0))
    leg_factor = max(0.1, p.freshness * (LEGS[0] + LEGS[1] * strength_norm))
    hip_cap = JOINT_HOLD['hip'][0] * p.mass * leg_factor
    knee_cap = JOINT_HOLD['knee'][0] * p.mass * leg_factor
    ankle_cap = JOINT_HOLD['ankle'][0] * p.mass * leg_factor
    load_pct = 100.0 * max(
        hip_t / max(1.0, hip_cap),
        knee_t / max(1.0, knee_cap),
        ankle_t / max(1.0, ankle_cap),
    )
    return hip_t, knee_t, ankle_t, load_pct


def pack_simulation(
    rows: list,
    push_log: dict[int, dict[str, list]],
    *,
    fps: int = 60,
    detail: str = 'full',
    action_meta: dict | None = None,
    cancel_event=None,
    progress_cb: Callable[[float, str], None] | None = None,
    build_geometry: bool = True,
):
    """Build binary 3D capsule buffer + comprehensive 240 Hz scientific telemetry.

    ``build_geometry=False`` skips the capsule/boot meshes (CLI metrics runs); every measurement is unchanged."""
    if not rows:
        raise ValueError('Simulation produced no frames')

    n_ticks = len(rows)
    ts = np.asarray([float(r[0]) for r in rows], dtype=np.float64)
    keys = list(rows[0][1].keys())
    key_index = {k: idx for idx, k in enumerate(keys)}
    action_meta = action_meta or {}

    # --- 1. Full 240 Hz kinematic & gait footstep extraction ---
    states_by_k = {k: np.asarray([r[1][k].state for r in rows], dtype=np.float64) for k in keys}
    facings_by_k = {k: np.asarray([r[1][k].facing for r in rows], dtype=np.float64) for k in keys}
    speeds_mps = {k: np.hypot(states_by_k[k][:, 2], states_by_k[k][:, 3]) for k in keys}
    speeds_kmh = {k: speeds_mps[k] * 3.6 for k in keys}

    dt_arr = np.diff(ts)
    dt_arr = np.where(dt_arr > 1e-7, dt_arr, 1.0 / 240.0)

    acc_vec_by_k = {}
    tangential_acc_by_k = {}
    cum_dist_by_k = {}
    for k in keys:
        st = states_by_k[k]
        dv = np.diff(st[:, 2:4], axis=0) / dt_arr[:, None]
        acc_vec = np.vstack([dv[:1], dv]) if len(dv) else np.zeros((1, 2))
        acc_vec_by_k[k] = acc_vec
        ds = np.diff(speeds_mps[k]) / dt_arr
        tang = np.concatenate([[ds[0] if len(ds) else 0.0], ds])
        # Step-cycle triangular filter (~0.20 s = 49 ticks at 240 Hz) gives true CoM macro
        # acceleration (radar/timing-gate equivalent) rather than single-foot stance spikes.
        win = min(49, len(tang) if len(tang) % 2 == 1 else len(tang) - 1)
        if win >= 5:
            half = win // 2
            tri = 1.0 - np.abs(np.arange(-half, half + 1)) / (half + 1.0)
            tri /= tri.sum()
            padded = np.pad(tang, (half, half), mode='edge')
            tang = np.convolve(padded, tri, mode='valid')
        tangential_acc_by_k[k] = tang
        step_d = np.hypot(np.diff(st[:, 0]), np.diff(st[:, 1]))
        cum_dist_by_k[k] = np.concatenate([[0.0], np.cumsum(step_d)])

    # Footstep & ground contact tracking at 240 Hz
    footsteps_all = []
    gait_stats = {}
    for k in keys:
        touches = {'left': [], 'right': []}
        all_touches = []
        complete_gcts_ms = []
        slips = 0
        slip_active = {'left': False, 'right': False}
        active_plant = {'left': None, 'right': None}

        for idx, (t, pl, _) in enumerate(rows):
            p = pl[k]
            g = p.gait
            if g is None or p.dive is not None:
                for side in ('left', 'right'):
                    if active_plant[side] is not None:
                        t0, idx0, anc, sl = active_plant[side]
                        if idx0 > 0:
                            complete_gcts_ms.append((t - t0) * 1000.0)
                        footsteps_all.append({
                            'player': k, 'side': side,
                            'x': round(float(anc[0]), 3), 'y': round(float(anc[1]), 3),
                            't_land': round(float(t0), 4), 't_lift': round(float(t), 4),
                            'slipped': sl, 'complete': False,
                        })
                        active_plant[side] = None
                continue

            for side in ('left', 'right'):
                ft = getattr(g, side)
                is_slip = ft.slip is not None
                if is_slip and not slip_active[side]:
                    slips += 1
                slip_active[side] = is_slip

                if ft.lift is None:
                    if active_plant[side] is None:
                        active_plant[side] = [t, idx, ft.anchor, is_slip]
                        if idx > 0:
                            rec = (t, ft.anchor, side)
                            touches[side].append(rec)
                            all_touches.append(rec)
                    else:
                        active_plant[side][2] = ft.anchor
                        active_plant[side][3] = active_plant[side][3] or is_slip
                else:
                    if active_plant[side] is not None:
                        t0, idx0, anc, sl = active_plant[side]
                        if idx0 > 0 and (t - t0) > 0.015:
                            complete_gcts_ms.append((t - t0) * 1000.0)
                        footsteps_all.append({
                            'player': k, 'side': side,
                            'x': round(float(anc[0]), 3), 'y': round(float(anc[1]), 3),
                            't_land': round(float(t0), 4), 't_lift': round(float(t), 4),
                            'slipped': sl, 'complete': idx0 > 0,
                        })
                        active_plant[side] = None

        for side in ('left', 'right'):
            if active_plant[side] is not None:
                t0, _, anc, sl = active_plant[side]
                footsteps_all.append({
                    'player': k, 'side': side,
                    'x': round(float(anc[0]), 3), 'y': round(float(anc[1]), 3),
                    't_land': round(float(t0), 4), 't_lift': round(float(ts[-1]), 4),
                    'slipped': sl, 'complete': False,
                })

        stride_lengths, stride_freqs, stride_times = [], [], []
        for side in ('left', 'right'):
            seq = touches[side]
            for (t0, a0, _), (t1, a1, _) in zip(seq, seq[1:]):
                dt_s = t1 - t0
                dist = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
                if 0.18 <= dt_s <= 2.2 and dist > 0.05:
                    stride_lengths.append(dist)
                    stride_freqs.append(1.0 / dt_s)
                    stride_times.append((t1, dist, 1.0 / dt_s))
        stride_times.sort(key=lambda x: x[0])

        step_lengths, step_cadences = [], []
        for (t0, a0, s0), (t1, a1, s1) in zip(all_touches, all_touches[1:]):
            if s0 != s1 and 0.08 <= (t1 - t0) <= 1.4:
                step_lengths.append(math.hypot(a1[0] - a0[0], a1[1] - a0[1]))
                step_cadences.append(1.0 / (t1 - t0))

        gait_stats[k] = {
            'step_count': len(all_touches),
            'stride_lengths': stride_lengths,
            'stride_freqs': stride_freqs,
            'stride_series': stride_times,
            'step_lengths': step_lengths,
            'step_cadences': step_cadences,
            'gcts_ms': complete_gcts_ms,
            'slip_count': slips,
        }

    # Contact forces at 240 Hz from push_log
    contact_force_240 = {k: np.zeros(n_ticks, dtype=np.float64) for k in keys}
    contact_vec_240 = {k: np.zeros((n_ticks, 2), dtype=np.float64) for k in keys}
    total_impulse_ns = {k: 0.0 for k in keys}
    for tick_idx, pmap in push_log.items():
        if 0 <= tick_idx < n_ticks:
            for k, plist in pmap.items():
                if k in contact_force_240 and plist:
                    ix = sum(imp[0][0] for imp in plist)
                    iy = sum(imp[0][1] for imp in plist)
                    mag_i = math.hypot(ix, iy)
                    total_impulse_ns[k] += mag_i
                    contact_vec_240[k][tick_idx] = (ix * 240.0, iy * 240.0)
                    contact_force_240[k][tick_idx] = mag_i * 240.0

    # --- 2. Sample visual playback frames & build binary capsule stream ---
    sample_times = np.arange(ts[0], ts[-1] + 1e-9, 1.0 / max(10, fps))
    sample_ids = np.searchsorted(ts, sample_times).clip(0, n_ticks - 1)
    if len(sample_ids) == 0:
        sample_ids = np.array([0], dtype=int)

    n_frames = len(sample_ids)
    cap_chunks: list[np.ndarray] = []
    frame_offsets = [0]
    frame_times = []
    ball_frames = []
    com_frames = {k: [] for k in keys}
    player_hud_frames = {k: [] for k in keys}
    push_frames = []
    overlap_frames = []

    com_z_series = {k: [] for k in keys}
    imbalance_series = {k: [] for k in keys}
    grf_n_series = {k: [] for k in keys}
    hip_t_series = {k: [] for k in keys}
    knee_t_series = {k: [] for k in keys}
    ankle_t_series = {k: [] for k in keys}
    joint_load_series = {k: [] for k in keys}
    overlap_cm_series = []
    ball_speed_series = []
    ball_height_series = []

    peak_overlap_cm = 0.0
    peak_standing_overlap_cm = 0.0
    peak_overlap_pair = 'None'
    peak_overlap_time = 0.0

    for f_idx, r_idx in enumerate(sample_ids):
        if cancel_event is not None and cancel_event.is_set():
            raise InterruptedError('Simulation cancelled')
        if progress_cb is not None and (f_idx % 20 == 0 or f_idx == n_frames - 1):
            progress_cb(0.55 + 0.42 * ((f_idx + 1) / n_frames), f'Building 3D geometry ({f_idx + 1}/{n_frames} frames)…')

        t, pl, ball = rows[int(r_idx)]
        frame_times.append(round(float(t), 5))
        bx, by, bz = ball.position
        bvx, bvy, bvz = ball.velocity
        bsx, bsy, bsz = ball.spin
        ball_frames.append([
            round(float(bx), 4), round(float(by), 4), round(float(bz), 4),
            round(float(bvx), 3), round(float(bvy), 3), round(float(bvz), 3),
            round(float(bsx), 3), round(float(bsy), 3), round(float(bsz), 3),
        ])
        ball_speed_series.append(round(math.hypot(bvx, bvy, bvz) * 3.6, 2))
        ball_height_series.append(round(max(0.0, float(bz) - BALL_RADIUS), 3))

        zones_map = {}
        joints_map = {}
        frame_caps = []

        for k in keys:
            p = pl[k]
            Z = pc.body_zones(k, p, t)
            J = joints(Z)
            zones_map[k] = Z
            joints_map[k] = J
            p_idx = float(key_index[k])
            if build_geometry:
                body_detail = 'fast_no_boot' if detail == 'full' else detail
                cs, _, _ = caps(k, p, t, detail=body_detail, zones=Z, joint_map=J)
                if cs:
                    frame_caps.append(np.asarray([
                        (a[0], a[1], a[2], ra, b[0], b[1], b[2], rb, pack_rgb(col), p_idx)
                        for a, b, ra, rb, col in cs
                    ], dtype=np.float32))
                if detail == 'full':
                    sole_name = sole_of(k)
                    for s_side in ('left', 'right'):
                        boot_zones = [z for z in Z if z.zone == s_side + '_foot']
                        if len(boot_zones) >= 6:
                            frame_caps.append(worn_fast_packed(boot_zones, sole_name, p.height, s_side, p_idx))

            com = J['com']
            com_frames[k].append([round(float(com[0]), 4), round(float(com[1]), 4), round(float(com[2]), 4)])
            com_z_series[k].append(round(float(com[2]), 4))

            imb = float(p.imbalance) if p.dive is None else 1.0
            if not math.isfinite(imb):
                imb = 0.0
            imbalance_series[k].append(round(imb, 3))

            bw = float(p.gait.rise[2]) if (p.dive is None and p.gait and p.gait.rise and math.isfinite(p.gait.rise[2])) else (0.0 if p.dive else 1.0)
            bw = max(0.0, bw)
            ax_i, ay_i = acc_vec_by_k[k][int(r_idx)]
            cfx, cfy = contact_vec_240[k][int(r_idx)]
            grf_xy = (p.mass * ax_i - cfx, p.mass * ay_i - cfy) if p.dive is None else (0.0, 0.0)
            grf_mag = math.sqrt(grf_xy[0] ** 2 + grf_xy[1] ** 2 + (bw * p.mass * GRAVITY) ** 2) if p.dive is None else 0.0
            grf_n_series[k].append(round(grf_mag, 1))

            ht, kt, at_nm, lpct = _joint_torques_nm(p, J, grf_xy)
            hip_t_series[k].append(round(ht, 1))
            knee_t_series[k].append(round(kt, 1))
            ankle_t_series[k].append(round(at_nm, 1))
            joint_load_series[k].append(round(lpct, 1))

            player_hud_frames[k].append([
                round(float(p.position[0]), 3),
                round(float(p.position[1]), 3),
                round(float(speeds_kmh[k][int(r_idx)]), 2),
                round(float(tangential_acc_by_k[k][int(r_idx)]), 2),
                round(math.degrees(p.facing), 1),
                round(imb, 2),
                round(bw, 2),
                1 if p.dive is not None else 0,
            ])

        if frame_caps:
            arr = np.vstack(frame_caps)
            cap_chunks.append(arr)
            frame_offsets.append(frame_offsets[-1] + len(arr))
        else:
            frame_offsets.append(frame_offsets[-1])

        # Strongest push within +-2 ticks of r_idx for visual 3D arrow overlay
        f_pushes = []
        lo_t, hi_t = max(0, int(r_idx) - 2), min(n_ticks - 1, int(r_idx) + 2)
        for k in keys:
            best_f = 0.0
            best_vec = None
            for ti in range(lo_t, hi_t + 1):
                fx, fy = contact_vec_240[k][ti]
                fm = math.hypot(fx, fy)
                if fm > best_f:
                    best_f = fm
                    plist = push_log.get(ti, {}).get(k, [])
                    hz = sum(imp[1] for imp in plist) / len(plist) if plist else 1.0
                    pos = rows[ti][1][k].position
                    best_vec = [k, round(float(pos[0]), 3), round(float(pos[1]), 3), round(float(hz), 3), round(float(fx), 1), round(float(fy), 1)]
            if best_vec is not None and best_f >= 15.0:
                f_pushes.append(best_vec)
        push_frames.append(f_pushes)

        # Pairwise body penetration / overlap check
        frame_best_cm = 0.0
        f_overlaps = []
        if len(keys) >= 2:
            for i1 in range(len(keys)):
                for i2 in range(i1 + 1, len(keys)):
                    k1, k2 = keys[i1], keys[i2]
                    z1_list, z2_list = zones_map[k1], zones_map[k2]
                    p1, p2 = pl[k1], pl[k2]
                    # Broad-phase bounding check (2.4 m)
                    if math.hypot(p1.position[0] - p2.position[0], p1.position[1] - p2.position[1]) > 2.5:
                        continue
                    pair_best = (0.0, None, None)
                    for za in z1_list:
                        for zb in z2_list:
                            # Fast sphere-capsule bound before exact native meeting
                            ra = za.radius + abs(za.taper) + (math.hypot(*za.axis) if za.axis else 0.0)
                            rb = zb.radius + abs(zb.taper) + (math.hypot(*zb.axis) if zb.axis else 0.0)
                            if math.dist(za.centre, zb.centre) > ra + rb + 0.01:
                                continue
                            d_m = deep(za, zb)
                            if d_m > pair_best[0]:
                                pair_best = (d_m, za, zb)
                    if pair_best[0] > 0.0:
                        cm = pair_best[0] * 100.0
                        frame_best_cm = max(frame_best_cm, cm)
                        za, zb = pair_best[1], pair_best[2]
                        mx = 0.5 * (za.centre[0] + zb.centre[0])
                        my = 0.5 * (za.centre[1] + zb.centre[1])
                        mz = 0.5 * (za.centre[2] + zb.centre[2])
                        label = f'{k1.upper()} {zone_word(za)} / {k2.upper()} {zone_word(zb)}'
                        f_overlaps.append([round(mx, 3), round(my, 3), round(mz, 3), round(cm, 2), label])
                        if cm > peak_overlap_cm:
                            peak_overlap_cm = cm
                            peak_overlap_pair = label
                            peak_overlap_time = float(t)
                        if p1.dive is None and p2.dive is None and cm > peak_standing_overlap_cm:
                            peak_standing_overlap_cm = cm
        overlap_cm_series.append(round(frame_best_cm, 2))
        overlap_frames.append(f_overlaps)

    packed_buffer = np.vstack(cap_chunks) if cap_chunks else np.zeros((0, 10), dtype=np.float32)

    # --- 3. Assemble per-player scientific summary metrics ---
    metrics_players = {}
    for k in keys:
        sp_kmh = speeds_kmh[k]
        sp_mps = speeds_mps[k]
        acc_t = tangential_acc_by_k[k]
        dist_arr = cum_dist_by_k[k]
        fac = facings_by_k[k]

        # Interpolated distance split times (s) from first movement (t=0)
        splits = {}
        for mark in (5.0, 10.0, 15.0, 20.0, 30.0, 40.0, 50.0, 100.0):
            hits = np.flatnonzero(dist_arr >= mark)
            if len(hits):
                hi = int(hits[0])
                if hi == 0:
                    splits[f'{int(mark)}m'] = round(float(ts[0]), 3)
                else:
                    d0, d1 = dist_arr[hi - 1], dist_arr[hi]
                    frac = (mark - d0) / max(1e-9, d1 - d0)
                    splits[f'{int(mark)}m'] = round(float(ts[hi - 1] + frac * (ts[hi] - ts[hi - 1]) - ts[0]), 3)
            else:
                splits[f'{int(mark)}m'] = None

        # Timing-gate splits (s) clocked from gate_offset_m ahead of start (B1=0.3 m, B2=0.5 m)
        act_info = action_meta.get(k, {})
        gate_off = max(0.0, float(act_info.get('gate_offset_m', 0.0)))
        gate_dist = dist_arr
        if gate_off > 0:
            # Gate beams cross the initial lane. Lateral or return travel
            # does not count towards reaching a beam further along that lane.
            xy = states_by_k[k][:, :2]
            axis = np.asarray(rows[0][1][k].active.target) - xy[0]
            length = math.hypot(*axis)
            if not length:
                axis = np.array([math.cos(fac[0]), math.sin(fac[0])])
                length = 1.
            gate_dist = (xy - xy[0]) @ (axis / length)

        def _crossing_time(d_target: float):
            hits = np.flatnonzero(gate_dist >= d_target)
            if not len(hits):
                return None
            hi = int(hits[0])
            if hi == 0:
                return float(ts[0])
            d0, d1 = gate_dist[hi - 1], gate_dist[hi]
            frac = (d_target - d0) / max(1e-9, d1 - d0)
            return float(ts[hi - 1] + frac * (ts[hi] - ts[hi - 1]))

        t_gate0 = _crossing_time(gate_off) if gate_off > 0.0 else float(ts[0])
        gate_entry = None
        if gate_off > 0 and t_gate0 is not None:
            gate_entry = {
                'time_s': round(t_gate0 - float(ts[0]), 3),
                'speed_kmh': round(float(np.interp(t_gate0, ts, sp_kmh)), 2),
            }
        gate_splits = {}
        for mark in (5.0, 10.0, 15.0, 20.0, 30.0, 40.0, 50.0, 100.0):
            t_mark = _crossing_time(gate_off + mark) if t_gate0 is not None else None
            gate_splits[f'{int(mark)}m'] = round(t_mark - t_gate0, 3) if (t_gate0 is not None and t_mark is not None) else None

        # Best flying 10 m average speed (km/h), matching Haugen et al. (2014)
        flying_10m_kmh = None
        if dist_arr[-1] >= 10.5:
            # Sample at 0.25 m increments from 0 to dist_end - 10 m
            starts_m = np.arange(0.0, float(dist_arr[-1]) - 10.0 + 1e-6, 0.25)
            t_starts = np.interp(starts_m, dist_arr, ts)
            t_ends = np.interp(starts_m + 10.0, dist_arr, ts)
            dts_10 = t_ends - t_starts
            valid_dts = dts_10[dts_10 > 0.2]
            if len(valid_dts):
                flying_10m_kmh = round(float(10.0 / np.min(valid_dts) * 3.6), 2)

        # Time to speed thresholds (km/h)
        speed_marks = {}
        for target_kmh in (15.0, 20.0, 25.0, 30.0):
            if sp_kmh[0] < target_kmh - 0.5:
                hits = np.flatnonzero(sp_kmh >= target_kmh)
                if len(hits):
                    hi = int(hits[0])
                    v0, v1 = sp_kmh[hi - 1], sp_kmh[hi]
                    frac = (target_kmh - v0) / max(1e-9, v1 - v0)
                    speed_marks[f'{int(target_kmh)}kmh'] = round(float(ts[hi - 1] + frac * (ts[hi] - ts[hi - 1]) - ts[0]), 3)
                else:
                    speed_marks[f'{int(target_kmh)}kmh'] = None
            else:
                speed_marks[f'{int(target_kmh)}kmh'] = None

        # Braking analysis (full stop + Lin 2025 / Harper radar 99% v_peak -> <0.70 m/s window)
        brake_start_idx = None
        if act_info.get('action') == 'Brake':
            trig_t = act_info.get('trigger_time_s', act_info.get('time'))
            if trig_t is not None:
                brake_start_idx = int(np.searchsorted(ts, float(trig_t)).clip(0, n_ticks - 1))
        else:
            peak_idx = int(np.argmax(sp_kmh))
            if peak_idx < n_ticks - 12 and (sp_kmh[peak_idx] - float(np.min(sp_kmh[peak_idx:]))) >= 5.0:
                brake_start_idx = peak_idx

        braking = {
            'measured': False,
            'entry_speed_kmh': None,
            'min_speed_kmh': None,
            'braking_distance_m': None,
            'braking_time_s': None,
            'mean_brake_decel_mps2': None,
            'radar_entry_speed_kmh': None,
            'radar_window_s': None,
            'radar_decel_mps2': None,
            'stopped': False,
        }
        if brake_start_idx is not None and brake_start_idx < n_ticks - 2:
            sub_sp = sp_kmh[brake_start_idx:]
            sub_mps = sp_mps[brake_start_idx:]
            stop_hits = np.flatnonzero(sub_sp <= 0.6)
            end_offset = int(stop_hits[0]) if len(stop_hits) else int(np.argmin(sub_sp))
            end_idx = brake_start_idx + max(1, end_offset)
            b_dist = float(dist_arr[end_idx] - dist_arr[brake_start_idx])
            b_time = float(ts[end_idx] - ts[brake_start_idx])
            dv_mps = float(sp_mps[brake_start_idx] - sp_mps[end_idx])

            # Radar window (B3 Lin 2025): last tick >= 99% of peak approach speed to first tick < 0.70 m/s
            radar_decel = None
            radar_window = None
            radar_entry = None
            v_peak_win = float(np.max(sub_mps))
            under_07 = np.flatnonzero(sub_mps < 0.70)
            if len(under_07) and v_peak_win > 1.5:
                r_end = int(under_07[0])
                at_peak = np.flatnonzero(sub_mps[:r_end + 1] >= 0.99 * v_peak_win)
                if len(at_peak):
                    r_beg = int(at_peak[-1])
                    r_dt = float(ts[brake_start_idx + r_end] - ts[brake_start_idx + r_beg])
                    if r_dt > 0.05:
                        radar_window = round(r_dt, 3)
                        radar_entry = round(float(sub_mps[r_beg] * 3.6), 2)
                        radar_decel = round(float((sub_mps[r_beg] - sub_mps[r_end]) / r_dt), 2)

            braking = {
                'measured': True,
                'entry_speed_kmh': round(float(sp_kmh[brake_start_idx]), 2),
                'min_speed_kmh': round(float(sp_kmh[end_idx]), 2),
                'braking_distance_m': round(b_dist, 2),
                'braking_time_s': round(b_time, 3),
                'mean_brake_decel_mps2': round(dv_mps / max(1e-6, b_time), 2),
                'radar_entry_speed_kmh': radar_entry,
                'radar_window_s': radar_window,
                'radar_decel_mps2': radar_decel,
                'stopped': bool(len(stop_hits) > 0),
            }

        # Turning analysis (signed wrap to [-pi, pi]; np.remainder is [0, 2*pi)!)
        dfac = np.abs((np.diff(fac) + math.pi) % math.tau - math.pi)
        facing_rates_dps = np.degrees(dfac / dt_arr)
        if len(facing_rates_dps) >= 5:
            facing_rates_dps = np.convolve(facing_rates_dps, np.ones(5) / 5.0, mode='same')

        st = states_by_k[k]
        moving_mask = sp_mps > 0.75
        headings = np.arctan2(st[:, 3], st[:, 2])
        dhead = (np.diff(headings) + math.pi) % math.tau - math.pi
        valid_turn = moving_mask[:-1] & moving_mask[1:]
        vel_turn_rates = np.where(valid_turn, np.degrees(np.abs(dhead) / dt_arr), 0.0)
        if len(vel_turn_rates) >= 5:
            vel_turn_rates = np.convolve(vel_turn_rates, np.ones(5) / 5.0, mode='same')

        valid_headings = headings[moving_mask]
        if len(valid_headings) >= 2:
            net_heading_deg = abs(math.degrees(math.remainder(float(valid_headings[-1] - valid_headings[0]), math.tau)))
        else:
            net_heading_deg = 0.0

        turn_min_kmh = None
        retention_pct = None
        turn_complete_s = None
        cod_505_s = None
        turn_approach_m = None
        plant_gct_ms = None
        turn_step_count = None
        first_step_side = None

        if act_info.get('action') in ('Turn', 'Turn on spot'):
            ti_s = act_info.get('trigger_time_s', act_info.get('time'))
            if ti_s is not None:
                ti0 = int(np.searchsorted(ts, float(ti_s)).clip(0, n_ticks - 1))
                entry_v = float(sp_kmh[ti0])
                window_end = min(n_ticks, ti0 + int(1.5 * 240))
                if window_end > ti0 + 2:
                    turn_min_kmh = round(float(np.min(sp_kmh[ti0:window_end])), 2)
                    if entry_v > 1.0:
                        retention_pct = round(100.0 * turn_min_kmh / entry_v, 1)
                    aim_rad = act_info.get('turn_rad')
                    if aim_rad is not None:
                        for idx_t in range(ti0, n_ticks):
                            if sp_mps[idx_t] > 0.6 and abs(math.degrees(math.remainder(headings[idx_t] - aim_rad, math.tau))) <= 12.0:
                                turn_complete_s = round(float(ts[idx_t] - ts[ti0]), 3)
                                break

                # 505 shuttle gate time. A tested runner chooses when to brake so that a foot reaches the turn
                # line; this one is told to turn at action_x, so its line is where its furthest foot came down.
                # The gate is 5 m before that, and the approach says how far it ran from the start gate.
                reached = [f['x'] for f in footsteps_all if f['player'] == k and f['t_land'] >= float(ti_s)]
                if act_info.get('action') == 'Turn' and act_info.get('action_x') is not None and reached:
                    line_x = max(reached)
                    gate_x = line_x - 5.0
                    turn_approach_m = round(line_x - act_info['start_x'] - gate_off, 2)
                    xs = st[:, 0]
                    cross_in = np.flatnonzero(xs >= gate_x)
                    if len(cross_in):
                        i_in = int(cross_in[0])
                        t_in = float(ts[i_in - 1] + (gate_x - xs[i_in - 1]) / max(1e-9, xs[i_in] - xs[i_in - 1]) * (ts[i_in] - ts[i_in - 1])) if i_in > 0 else float(ts[0])
                        peak_x_idx = i_in + int(np.argmax(xs[i_in:]))
                        after_peak = np.flatnonzero(xs[peak_x_idx:] <= gate_x)
                        if len(after_peak):
                            i_out = peak_x_idx + int(after_peak[0])
                            t_out = float(ts[i_out - 1] + (xs[i_out - 1] - gate_x) / max(1e-9, xs[i_out - 1] - xs[i_out]) * (ts[i_out] - ts[i_out - 1])) if i_out > 0 else float(ts[i_out])
                            cod_505_s = round(t_out - t_in, 3)
                            # The forward plant supporting the reversal itself, with both
                            # touchdown and lift observed. A nearby step is not the plant.
                            t_turn = round(float(ts[peak_x_idx]), 4)
                            plants = (f for f in footsteps_all if f['player'] == k and f['complete']
                                      and f['t_land'] <= t_turn < f['t_lift'])
                            plant = max(plants, key=lambda f: (f['x'], f['t_land']), default=None)
                            if plant:
                                plant_gct_ms = round((plant['t_lift'] - plant['t_land']) * 1000.0, 1)

                # On-spot turn stepping pattern (B5 Khobkhun 2023)
                lifts = []
                for idx_r in range(ti0 + 1, n_ticks):
                    g_prev = rows[idx_r - 1][1][k].gait
                    g_now = rows[idx_r][1][k].gait
                    if g_prev is None or g_now is None:
                        continue
                    for side in ('left', 'right'):
                        if getattr(g_prev, side).lift is None and getattr(g_now, side).lift is not None:
                            lifts.append((float(ts[idx_r]), side))
                turn_step_count = len(lifts)
                first_step_side = lifts[0][1] if lifts else None

        turning = {
            'peak_turn_rate_dps': round(float(np.max(vel_turn_rates)) if len(vel_turn_rates) else 0.0, 1),
            'peak_facing_rate_dps': round(float(np.max(facing_rates_dps)) if len(facing_rates_dps) else 0.0, 1),
            'heading_change_deg': round(net_heading_deg, 1),
            'turn_min_speed_kmh': turn_min_kmh,
            'speed_retention_pct': retention_pct,
            'turn_completion_s': turn_complete_s,
            'cod_505_s': cod_505_s,
            'turn_approach_m': turn_approach_m,
            'plant_gct_ms': plant_gct_ms,
            'turn_step_count': turn_step_count,
            'first_step_side': first_step_side,
        }

        # Jump metrics: baseline CoM, apex CoM, CoM rise (cm), flight time (ms), take-off vertical speed (km/h)
        com_z_arr = np.asarray(com_z_series[k], dtype=np.float64)
        airborne_ticks = [
            idx_r for idx_r in range(n_ticks)
            if rows[idx_r][1][k].gait is not None
            and rows[idx_r][1][k].gait.hop is not None
            and len(rows[idx_r][1][k].gait.hop) > 2
            and rows[idx_r][1][k].gait.left.lift is not None
            and rows[idx_r][1][k].gait.right.lift is not None
        ]
        # Exclude ordinary running flight phases unless Jump was requested or hop tuple marks a jump
        jump_metrics = {
            'jumped': False,
            'baseline_com_m': None,
            'apex_com_m': None,
            'com_rise_cm': None,
            'flight_time_ms': None,
            'takeoff_up_kmh': None,
        }
        if airborne_ticks:
            # Find longest contiguous airborne segment
            best_seg, cur_seg = [], [airborne_ticks[0]]
            for ti_a in airborne_ticks[1:]:
                if ti_a == cur_seg[-1] + 1:
                    cur_seg.append(ti_a)
                else:
                    if len(cur_seg) > len(best_seg):
                        best_seg = cur_seg
                    cur_seg = [ti_a]
            if len(cur_seg) > len(best_seg):
                best_seg = cur_seg
            t_off = float(ts[best_seg[0]])
            t_land = float(ts[best_seg[-1]])
            f_time_s = max(0.0, t_land - t_off)
            if f_time_s > 0.08:
                # Standing reference CoM from first quiet frames or height * 0.56 fallback
                quiet_end = max(1, int(np.searchsorted(ts, min(0.25, t_off * 0.5))))
                base_com = float(np.median(com_z_arr[:quiet_end])) if len(com_z_arr) else float(rows[0][1][k].height * 0.56)
                g_rise_vals = [
                    float(rows[idx_r][1][k].gait.rise[0])
                    for idx_r in best_seg
                    if rows[idx_r][1][k].gait.rise is not None
                ]
                apex_rise_m = max(g_rise_vals) if g_rise_vals else (0.125 * GRAVITY * f_time_s * f_time_s)
                apex_com = base_com + apex_rise_m
                takeoff_up = float(rows[best_seg[0]][1][k].gait.hop[0])
                jump_metrics = {
                    'jumped': True,
                    'baseline_com_m': round(base_com, 3),
                    'apex_com_m': round(apex_com, 3),
                    'com_rise_cm': round(apex_rise_m * 100.0, 2),
                    'flight_time_ms': round(f_time_s * 1000.0, 1),
                    'takeoff_up_kmh': round(takeoff_up * 3.6, 2),
                }

        # Balance perturbation recovery step metrics (B6 PMC7815571)
        balance_metrics = {
            'step_lift_latency_s': None,
            'step_duration_s': None,
            'recovery_steps': None,
        }
        if act_info.get('action') == 'Sudden push':
            t_push = float(act_info.get('trigger_time_s', act_info.get('time', 0.2)))
            i_push = int(np.searchsorted(ts, t_push).clip(0, n_ticks - 1))
            lifts_b = []
            first_lift = None
            first_land = None
            for idx_r in range(i_push + 1, n_ticks):
                g_prev = rows[idx_r - 1][1][k].gait
                g_now = rows[idx_r][1][k].gait
                if g_prev is None or g_now is None or rows[idx_r][1][k].dive is not None:
                    continue
                for side in ('left', 'right'):
                    if getattr(g_prev, side).lift is None and getattr(g_now, side).lift is not None:
                        lifts_b.append((float(ts[idx_r]), side))
                        if first_lift is None:
                            first_lift = (float(ts[idx_r]), side)
                    elif first_lift is not None and first_land is None and side == first_lift[1]:
                        if getattr(g_prev, side).lift is not None and getattr(g_now, side).lift is None:
                            first_land = float(ts[idx_r])
            balance_metrics = {
                'step_lift_latency_s': round(first_lift[0] - t_push, 3) if first_lift else None,
                'step_duration_s': round(first_land - first_lift[0], 3) if (first_lift and first_land) else None,
                'recovery_steps': len(lifts_b),
            }

        # Hand push force (B4 Halim 2022) & contact duration above 100 N (Seminati 2017)
        peak_hand_push_n = 0.0
        for _, pl_r, _ in rows:
            p_r = pl_r[k]
            if p_r.hands:
                hf = sum(h.force for h in p_r.hands if h is not None and math.isfinite(h.force))
                if hf > peak_hand_push_n:
                    peak_hand_push_n = hf
        cf_arr = contact_force_240[k]
        contact_ticks_100n = int(np.sum(cf_arr > 100.0))
        contact_duration_ms = round(contact_ticks_100n / 240.0 * 1000.0, 1)

        # Goalkeeper dive / jump take-off speed (B7 / B8 Ibrahim 2019)
        dive_metrics = {
            'launched': False,
            'takeoff_sideways_kmh': None,
            'takeoff_up_kmh': None,
            'landing_time_s': None,
        }
        for idx_r, (t_r, pl_r, _) in enumerate(rows):
            p_r = pl_r[k]
            if p_r.dive is not None or (act_info.get('action') == 'Goalkeeper save' and p_r.jump is not None):
                act_d = p_r.dive if p_r.dive is not None else p_r.jump
                if t_r >= act_d.launched_at - 1e-6:
                    # Whole-body velocity immediately at take-off (includes step before push)
                    pre_idx = max(0, idx_r - 1)
                    pre_vx, pre_vy = rows[pre_idx][1][k].state[2:4]
                    push_xy = getattr(act_d, 'push', (0.0, 0.0))
                    side_mps = math.hypot(pre_vx + push_xy[0], pre_vy + push_xy[1])
                    up_mps = float(act_d.speed)
                    land_t = getattr(act_d, 'landing_at', None)
                    dive_metrics = {
                        'launched': True,
                        'takeoff_sideways_kmh': round(side_mps * 3.6, 2),
                        'takeoff_up_kmh': round(up_mps * 3.6, 2),
                        'landing_time_s': round(float(land_t), 3) if land_t is not None else None,
                    }
                    break

        gs = gait_stats[k]
        sl = gs['stride_lengths']
        sf = gs['stride_freqs']
        stl = gs['step_lengths']
        scad = gs['step_cadences']
        gcts = gs['gcts_ms']

        fall_idx = next((idx for idx, r in enumerate(rows) if r[1][k].dive is not None), None)

        metrics_players[k] = {
            'height_cm': round(float(rows[0][1][k].height * 100.0), 1),
            'weight_kg': round(float(rows[0][1][k].mass), 1),
            'running_style': rows[0][1][k].gait_style or 'textbook/norm',
            'peak_speed_kmh': round(float(np.max(sp_kmh)), 2),
            'final_speed_kmh': round(float(sp_kmh[-1]), 2),
            'mean_speed_kmh': round(float(np.mean(sp_kmh)), 2),
            'distance_m': round(float(dist_arr[-1]), 2),
            'peak_accel_mps2': round(float(np.max(acc_t)), 2),
            'peak_decel_mps2': round(float(np.min(acc_t)), 2),
            'flying_10m_kmh': flying_10m_kmh,
            'splits_s': splits,
            'gate_splits_s': gate_splits,
            'gate_entry': gate_entry,
            'speed_marks_s': speed_marks,
            'stride': {
                'step_count': gs['step_count'],
                'mean_stride_length_m': round(float(np.mean(sl)), 3) if sl else None,
                'peak_stride_length_m': round(float(np.max(sl)), 3) if sl else None,
                'mean_step_length_m': round(float(np.mean(stl)), 3) if stl else None,
                'mean_stride_freq_hz': round(float(np.mean(sf)), 2) if sf else None,
                'peak_stride_freq_hz': round(float(np.max(sf)), 2) if sf else None,
                'mean_cadence_sps': round(float(np.mean(scad)), 2) if scad else None,
                'mean_gct_ms': round(float(np.mean(gcts)), 1) if gcts else None,
                'min_gct_ms': round(float(np.min(gcts)), 1) if gcts else None,
                'slip_count': gs['slip_count'],
            },
            'braking': braking,
            'turning': turning,
            'jump': jump_metrics,
            'balance': balance_metrics,
            'dive': dive_metrics,
            'forces': {
                'peak_grf_n': round(float(max(grf_n_series[k])) if grf_n_series[k] else 0.0, 1),
                'peak_contact_force_n': round(float(np.max(contact_force_240[k])), 1),
                'peak_hand_push_n': round(float(peak_hand_push_n), 1),
                'contact_duration_ms': contact_duration_ms,
                'total_contact_impulse_ns': round(float(total_impulse_ns[k]), 2),
                'fell': fall_idx is not None,
                'fall_time_s': round(float(ts[fall_idx]), 3) if fall_idx is not None else None,
            },
            'torques': {
                'peak_hip_torque_nm': round(float(max(hip_t_series[k])) if hip_t_series[k] else 0.0, 1),
                'peak_knee_torque_nm': round(float(max(knee_t_series[k])) if knee_t_series[k] else 0.0, 1),
                'peak_ankle_torque_nm': round(float(max(ankle_t_series[k])) if ankle_t_series[k] else 0.0, 1),
                'max_joint_load_pct': round(float(max(joint_load_series[k])) if joint_load_series[k] else 0.0, 1),
            },
            'com': {
                'mean_height_m': round(float(np.mean(com_z_series[k])), 3),
                'min_height_m': round(float(np.min(com_z_series[k])), 3),
                'max_height_m': round(float(np.max(com_z_series[k])), 3),
                'peak_imbalance': round(float(max(imbalance_series[k])), 2),
            },
            'series': {
                'speed_kmh': [round(float(sp_kmh[int(i)]), 2) for i in sample_ids],
                'accel_mps2': [round(float(acc_t[int(i)]), 2) for i in sample_ids],
                'com_z_m': com_z_series[k],
                'imbalance': imbalance_series[k],
                'grf_n': grf_n_series[k],
                'contact_force_n': [round(float(np.max(contact_force_240[k][max(0, int(i) - 2):min(n_ticks, int(i) + 3)])), 1) for i in sample_ids],
                'hip_torque_nm': hip_t_series[k],
                'knee_torque_nm': knee_t_series[k],
                'ankle_torque_nm': ankle_t_series[k],
                'joint_load_pct': joint_load_series[k],
                'strides': [[round(t_s, 3), round(d_s, 3), round(f_s, 2)] for t_s, d_s, f_s in gs['stride_series']],
            },
        }

    telemetry = {
        'duration_s': round(float(ts[-1] - ts[0]), 3),
        'physics_ticks': n_ticks,
        'visual_frames': n_frames,
        'fps': fps,
        'players': metrics_players,
        'interaction': {
            'peak_overlap_cm': round(peak_overlap_cm, 2),
            'peak_standing_overlap_cm': round(peak_standing_overlap_cm, 2),
            'peak_overlap_pair': peak_overlap_pair,
            'peak_overlap_time_s': round(peak_overlap_time, 3),
            'peak_ball_speed_kmh': round(float(max(ball_speed_series)) if ball_speed_series else 0.0, 2),
            'max_ball_height_m': round(float(max(ball_height_series)) if ball_height_series else 0.0, 3),
        },
        'times': frame_times,
        'overlap_cm_series': overlap_cm_series,
        'ball_speed_kmh_series': ball_speed_series,
        'ball_height_m_series': ball_height_series,
    }

    overlays = {
        'keys': keys,
        'times': frame_times,
        'offsets': frame_offsets,
        'ball': ball_frames,
        'com': com_frames,
        'hud': player_hud_frames,
        'pushes': push_frames,
        'overlaps': overlap_frames,
        'footsteps': footsteps_all,
    }

    return packed_buffer, overlays, telemetry
