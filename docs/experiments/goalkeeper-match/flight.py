"""Cross geometry and time in a temporary copy of shot_at. No simulation edits."""

import ctypes as C
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from context_values import evaluate
from matches import ROOT, lab


def probe():
    src = (lab.HERE / "mind/worth.cpp").read_text()
    start = src.index("constexpr float SHOT_RANGE")
    part = src[start : src.index("float shot(", start)]
    assert part.count("float has = along/24;") == 1
    part = part.replace("int end)", "int end, float ax, float ay)").replace(
        "float has = along/24;",
        "float has = (i==SIDE ? ((ax-x)*dx+(ay-y)*dy)/len : along)/24;",
    )
    with tempfile.TemporaryDirectory() as d:
        code = Path(d) / "flight.cpp"
        out = code.with_suffix(".so")
        code.write_text(
            '#include "mind/worth.hpp"\n#include <algorithm>\nnamespace mind {\n'
            + part
            + """
extern "C" float check(float* p,float* b,float* pos,float* clock,float hurry,int end){
    Scene s{};
    for(int i=0;i<SIDE;i++){
        float* q=i ? p+2*i : pos;
        s.x[i+SIDE]=LONG-q[0]; s.y[i+SIDE]=WIDE-q[1];
    }
    return shot_at(s,LONG-b[0],WIDE-b[1],.75f,hurry,nullptr,end,LONG-clock[0],WIDE-clock[1]);
}
}
"""
        )
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O2",
                "-shared",
                "-fPIC",
                "-I" + str(lab.HERE),
                str(code),
                lab.lib()._name,
                "-o",
                str(out),
            ],
            check=True,
        )
        f = C.CDLL(str(out)).check
        f.argtypes = [np.ctypeslib.ndpointer(np.float32, flags="C_CONTIGUOUS")] * 4 + [
            C.c_float,
            C.c_int,
        ]
        f.restype = C.c_float
        return f


def cross(f, p, b, poses, hurry):
    p, b, poses = [np.ascontiguousarray(a, np.float32) for a in (p, b, poses)]
    return [f(p, b, x, y, hurry, end) for end in (22, 12) for x in poses for y in poses]


def professional():
    from measure import GERMAN

    from practice import real

    f = probe()
    tracks = [
        (i // 2, real.mine(x, b, side)[1])
        for i, (x, b, _, _) in enumerate(real.real(GERMAN))
        for side in (0, 1)
    ]
    for r in json.loads((ROOT / "REPLAYS.json").read_text()):
        if r["mode"] != "off" or r["lo"] not in (0, 20):
            continue
        start = np.asarray(r["ball"][:3])
        (game,) = {
            i
            for i, B in tracks
            for a in np.flatnonzero(B[:, 0] == start[0, 0])
            if np.array_equal(B[a : a + 3], start)
        }
        P = np.concatenate([r["us"], r["them"]], axis=1)
        for j in (5, 10, 15):
            if j >= len(r["ours"]) or r["has"][j] <= 0 or r["ball"][j][2] > 1:
                continue
            p = P[j].copy()
            v = (P[j] - P[j - 1]) * 5
            v[0] = 0
            b = np.array(r["ball"][j][:2])
            h = r["has"][j] + 11
            real = p[0].copy()
            p[0] = r["ours"][j]
            a = evaluate(p, v, h, b)
            # Hold hurry fixed even when the keeper moves.
            values = cross(f, p, b, [p[0], real], a[3])
            assert abs(values[0] - a[1]) < 1e-6
            # Shift parallel to the ball-centre ray, retaining lateral error.
            if b[0] <= 0:
                continue
            depth = p[0] + (real[0] - p[0]) * np.array([1, (b[1] - 34) / b[0]])
            aligned = cross(f, p, b, [p[0], depth], a[3])
            yield [
                game,
                r["seed"],
                j / 5,
                *b,
                *p[0],
                *real,
                a[3],
                *values,
                *aligned[1:4],
                *aligned[5:],
            ]


if __name__ == "__main__":
    print(
        "game,seed,t,bx,by,kx,ky,rx,ry,hurry,KK,KR,RK,RR,aloneKK,aloneKR,aloneRK,aloneRR,KD,DK,DD,aloneKD,aloneDK,aloneDD"
    )
    for row in professional():
        print(*row, sep=",")
