# Physics library comparison

The experiments behind [docs/PHYSICS_LIBRARY_INVESTIGATION.md](../../docs/PHYSICS_LIBRARY_INVESTIGATION.md). Nothing in the engine imports this folder, and it changes nothing in the engine.

```
py -3.12 benchmarks/physics_library/engine_side.py                       # the engine as it is -> results/engine.json (about 15 s)
<other env> benchmarks/physics_library/reference_side.py                 # outside libraries, same body and blows -> results/reference.json (about 5 s)
<other env> benchmarks/physics_library/runtime_cost.py [jolt=PATH] [springs=PATH]  # 22 bodies at 240 Hz -> results/runtime.json (about 2 min, nothing else running)
<other env> benchmarks/physics_library/figure.py                         # results/comparison.png
```

`<other env>` is a Python 3.12 with `requirements.txt` installed (`myo-sim` with `--no-deps`: it asks for an older MuJoCo). Run `engine_side.py` first: the others take the body's build from its results.

`limb_springs.cpp` needs only a C++17 compiler: `c++ -std=c++17 -O3 limb_springs.cpp -o limb_springs`. `jolt_ragdolls.cpp` is built against [Jolt](https://github.com/jrouwe/JoltPhysics) a29021013aea0eecc5659494cd3501a8b351e822, every file under `Jolt/` compiled with the same flags (zig's clang was used here):

```
-std=c++17 -O3 -DNDEBUG -DJPH_CROSS_PLATFORM_DETERMINISTIC -DJPH_OBJECT_STREAM -DJPH_USE_AVX2 -DJPH_USE_AVX -DJPH_USE_SSE4_1 -DJPH_USE_SSE4_2
-DJPH_USE_LZCNT -DJPH_USE_TZCNT -DJPH_USE_F16C -mavx2 -mbmi -mlzcnt -mf16c -mpopcnt -ffp-contract=off -fno-exceptions -fno-rtti
```

No library code or model file is copied here. The articulated body is built from the engine's own dimensions; `reference_body.py` says which joint numbers are measured and which assumed.
