"""Ablations in a temporary lab build only during one inspected decision."""

import ctypes as C
import json
import shutil
import tempfile
from pathlib import Path

from reaction import D, lab, sample, trace


def edit(file, old, new):
    src = file.read_text()
    assert src.count(old) == 1, old
    file.write_text(src.replace(old, new))


def build(folder):
    target = Path(folder) / "practice"
    shutil.copytree(lab.HERE, target)
    orig, here = lab.lib(), lab.HERE
    lab.HERE, lab._lib = target, None
    think = target / "mind/think.cpp"
    worth = target / "mind/worth.cpp"
    edit(
        think,
        "namespace mind {",
        """extern "C" { int mode=0, active=0, inspect_mode=0; float cx,cy; }
namespace mind {""",
    )
    edit(
        target / "world.cpp",
        "thought = think(m, s,",
        """thought = ([&](){::inspect_mode=noting ? ::mode : 0; return true;})() && think(m, s,""",
    )
    w = target / "world.cpp"
    w.write_text('extern "C" {extern int mode,inspect_mode;}\n' + w.read_text())
    edit(
        think,
        "const float value = b.worth();",
        """active=s.me==0 ? inspect_mode : 0;
                cx=LONG-s.x; cy=WIDE-s.y;
                const float value = b.worth();
                active=0;""",
    )
    edit(
        worth,
        "namespace mind {",
        """extern "C" {extern int active; extern float cx,cy;}
namespace mind {""",
    )
    edit(
        worth,
        "float has = along/24;",
        """if(active==2 && i>SIDE) continue;
            float has = active==1 && i==SIDE ? ((cx-x)*dx+(cy-y)*dy)/len/24 : along/24;""",
    )
    probe = lab.lib()
    lab.HERE, lab._lib = here, orig
    return probe, C.c_int.in_dll(probe, "mode")


def run(row, base, probe, mode):
    # Same untouched match history. Replay only the inspected thought.
    original = lab.Run.inside
    results = []

    def inspect(run, who, t):
        for flag in (1, 2, 0):
            mode.value = flag
            info = lab.Inside()
            assert probe.pitch_inside(run.w, who, t, C.byref(info))
            n = info.notes
            assert abs(info.t - base["at"]) < 0.002 and n.n == len(base["options"])
            for o, q in zip(n.options[: n.n], base["options"]):
                assert [o.x, o.y, o.price, o.effort, o.kind, o.pace] == [
                    q[i] for i in (0, 1, 3, 4, 7, 8)
                ]
            results.append([n.chosen, [o.gain for o in n.options[: n.n]]])
        assert results[-1][0] == base["chosen"]
        delta = max(abs(x - q[2]) for x, q in zip(results[-1][1], base["options"]))
        assert delta < 1e-6, delta
        return original(run, who, t)

    lab.Run.inside = inspect
    try:
        assert json.loads(json.dumps(trace(row))) == base
    finally:
        lab.Run.inside = original
    print(json.dumps(results), flush=True)


if __name__ == "__main__":
    import gzip

    with (
        tempfile.TemporaryDirectory() as folder,
        gzip.open(D / "DECISIONS.jsonl.gz", "rt") as rows,
    ):
        probe, mode = build(folder)
        for r, line in zip(sample(), rows, strict=True):
            run(r, json.loads(line), probe, mode)
