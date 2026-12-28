# Physics library comparison

The experiments behind [docs/PHYSICS_LIBRARY_INVESTIGATION.md](../../docs/PHYSICS_LIBRARY_INVESTIGATION.md). Nothing in the engine imports this folder, and it changes nothing in the engine.

```
py -3.12 benchmarks/physics_library/engine_side.py                       # the engine as it is -> results/engine.json (about 15 s)
<other env> benchmarks/physics_library/reference_side.py                 # outside libraries, same body and blows -> results/reference.json (about 5 s)
<other env> benchmarks/physics_library/runtime_cost.py [jolt=PATH]  # 22 bodies at 240 Hz -> results/runtime.json (about 2 min, nothing else running)
<other env> benchmarks/physics_library/limb_spring.py                    # the limb spring prototype against MuJoCo, then timed -> results/limb_spring.json (about 4 min, nothing else running)
<other env> benchmarks/physics_library/limb_contact.py                   # a push made into the limb's movement, against MuJoCo, then timed -> results/limb_contact.json and .png (about 5 min, nothing else running)
<other env> benchmarks/physics_library/limb_contact.py builds            # the same for any player, arms and legs, friction and joint ends -> results/limb_builds.json (about 80 s)
py -3.12 benchmarks/physics_library/limb_slow.py engine                  # a clipped arm in the engine -> results/limb_slow.json
<other env> benchmarks/physics_library/limb_slow.py                      # and in slow motion beside the prototype and MuJoCo -> results/limb_slow_*.png and .gif
py -3.12 benchmarks/physics_library/engine_cost.py                       # the engine's own tick -> results/engine_cost.json (about 30 s, nothing else running)
<other env> benchmarks/physics_library/figure.py                         # results/comparison.png
```

`<other env>` is a Python 3.12 of its own, so that the engine depends on none of this:

```
py -3.12 -m venv ENV
ENV/Scripts/python -m pip install -r benchmarks/physics_library/requirements.txt
ENV/Scripts/python -m pip install --no-deps myo-sim==0.2.5        # by itself: it asks for an older MuJoCo
```

Run `engine_side.py` first: the others take the body's build from its results. Rebuilt from nothing on 28 December 2026, `engine_side.py` and `reference_side.py` gave the saved results again bit for bit on the same machine. Timings do not repeat like that. On a processor with fast and slow cores, hold each to the same fast one (`cmd /c start /b /wait /affinity 4 ENV\Scripts\python ...`, but not for the 4-thread cases), and compare medians taken in turn; `limb_spring.py` does so by itself.

To hold something new against the reference: `reference_body.py` makes the whole jointed body for MuJoCo (`mjcf`) and RBDL (`biomod`); `limb_spring.py` makes a single limb (`jointed`) and shows how to compare, still, swinging and in the air; `limb_contact.py` adds a body that strikes it (`theirs`).

`limb_spring.cpp` builds itself with any C++17 compiler, or the one in `requirements.txt`. It is a prototype, and nothing in the engine uses it. `jolt_ragdolls.cpp` is built against [Jolt](https://github.com/jrouwe/JoltPhysics) a29021013aea0eecc5659494cd3501a8b351e822, every file under `Jolt/` compiled with the same flags (zig's clang was used here):

```
-std=c++17 -O3 -DNDEBUG -DJPH_CROSS_PLATFORM_DETERMINISTIC -DJPH_OBJECT_STREAM -DJPH_USE_AVX2 -DJPH_USE_AVX -DJPH_USE_SSE4_1 -DJPH_USE_SSE4_2
-DJPH_USE_LZCNT -DJPH_USE_TZCNT -DJPH_USE_F16C -mavx2 -mbmi -mlzcnt -mf16c -mpopcnt -ffp-contract=off -fno-exceptions -fno-rtti
```

No library code or model file is copied here. The articulated body is built from the engine's own dimensions; `reference_body.py` says which joint numbers are measured and which assumed.
