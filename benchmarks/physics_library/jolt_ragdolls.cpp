// What 22 of the engine's bodies cost as Jolt ragdolls at 240 Hz, and whether they end the same each time.
//
//     jolt_ragdolls BODIES PAIRED(0/1) TICKS THREADS < body.txt
//
// body.txt (runtime_cost.py writes it) is the articulated body of reference_body.py. Joints are Jolt's six-axis constraints, whose motors are its implicit
// springs. PAIRED stands the bodies shoulder to shoulder in twos, running into each other; otherwise they are 6 m apart. Every 60 ticks each is given a shove.
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#include <Jolt/Core/JobSystemThreadPool.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <Jolt/Physics/Collision/GroupFilterTable.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/CapsuleShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Collision/Shape/RotatedTranslatedShape.h>
#include <Jolt/Physics/Constraints/SixDOFConstraint.h>
#include <Jolt/Physics/PhysicsSettings.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <string>
#include <vector>
using namespace JPH;

struct Layers final : BroadPhaseLayerInterface {
    uint GetNumBroadPhaseLayers() const override { return 2; }
    BroadPhaseLayer GetBroadPhaseLayer(ObjectLayer layer) const override { return BroadPhaseLayer(BroadPhaseLayer::Type(layer)); }
#if defined(JPH_EXTERNAL_PROFILE) || defined(JPH_PROFILE_ENABLED)
    const char *GetBroadPhaseLayerName(BroadPhaseLayer) const override { return "layer"; }
#endif
};
struct Broad final : ObjectVsBroadPhaseLayerFilter { bool ShouldCollide(ObjectLayer a, BroadPhaseLayer b) const override { return a == 1 || b == BroadPhaseLayer(1); } };
struct Narrow final : ObjectLayerPairFilter { bool ShouldCollide(ObjectLayer a, ObjectLayer b) const override { return a == 1 || b == 1; } };

struct Part { std::string name; int parent, axes; float joint[3], from[3], to[3], radius, mass, centre[3], stiffness; };

int main(int argc, char **argv)
{
    const int bodies = argc > 1 ? atoi(argv[1]) : 22, paired = argc > 2 ? atoi(argv[2]) : 0, ticks = argc > 3 ? atoi(argv[3]) : 1200, threads = argc > 4 ? atoi(argv[4]) : 1;
    int many; std::cin >> many; std::vector<Part> parts(many);
    for (Part &p : parts) {
        std::cin >> p.name >> p.parent >> p.axes; for (float *v : {p.joint, p.from, p.to}) for (int i = 0; i < 3; i++) std::cin >> v[i];
        std::cin >> p.radius >> p.mass; for (float &c : p.centre) std::cin >> c; std::cin >> p.stiffness;
    }
    if (!std::cin) { fprintf(stderr, "bad body\n"); return 1; }
    RegisterDefaultAllocator(); Factory::sInstance = new Factory(); RegisterTypes();
    TempAllocatorImpl scratch(32*1024*1024); std::unique_ptr<JobSystem> jobs;
    if (threads > 1) jobs = std::make_unique<JobSystemThreadPool>(cMaxPhysicsJobs, cMaxPhysicsBarriers, threads-1); else jobs = std::make_unique<JobSystemSingleThreaded>(cMaxPhysicsJobs);
    Layers layers; Broad broad; Narrow narrow; PhysicsSystem world; world.Init(1024, 0, 8192, 8192, layers, broad, narrow); world.SetGravity(Vec3(0, 0, -9.81f));
    BodyInterface &all = world.GetBodyInterface();
    all.CreateAndAddBody(BodyCreationSettings(new BoxShape(Vec3(60, 60, 1)), RVec3(0, 0, -1), Quat::sIdentity(), EMotionType::Static, 0), EActivation::DontActivate);
    Ref<GroupFilterTable> joined = new GroupFilterTable(many); for (int i = 0; i < many; i++) for (int j = i+1; j < many; j++) if (parts[j].parent == i || (parts[i].parent == parts[j].parent)) joined->DisableCollision(i, j);
    std::vector<BodyID> chests, ids; std::vector<Body *> made(many);
    for (int k = 0; k < bodies; k++) {
        const Vec3 shift = paired ? Vec3(6.f*float(k/2%4), 6.f*float(k/2/4)+.55f*float(k%2), 0) : Vec3(6.f*float(k%5), 6.f*float(k/5), 0);
        for (int i = 0; i < many; i++) {
            const Part &p = parts[i]; const Vec3 a(p.from[0], p.from[1], p.from[2]), b(p.to[0], p.to[1], p.to[2]); const float half = .5f*(b-a).Length();
            ShapeRefC shape = half < 1e-3f ? static_cast<Shape *>(new SphereShape(p.radius)) : new RotatedTranslatedShape(Vec3::sZero(), Quat::sFromTo(Vec3::sAxisY(), (b-a).Normalized()), new CapsuleShape(half, p.radius));
            BodyCreationSettings s(shape, RVec3(.5f*(a+b)+shift), Quat::sIdentity(), EMotionType::Dynamic, 1); s.mOverrideMassProperties = EOverrideMassProperties::CalculateInertia; s.mMassPropertiesOverride.mMass = p.mass;
            s.mFriction = .97f; s.mLinearDamping = s.mAngularDamping = 0; s.mCollisionGroup = CollisionGroup(joined, k, i); s.mAllowSleeping = false;
            if (paired) s.mLinearVelocity = Vec3(0, k%2 ? -1.f : 1.f, 0);
            made[i] = all.CreateBody(s); all.AddBody(made[i]->GetID(), EActivation::Activate); ids.push_back(made[i]->GetID());
            if (p.name == "chest") chests.push_back(made[i]->GetID());
            if (p.parent < 0) continue;
            SixDOFConstraintSettings j; j.mPosition1 = j.mPosition2 = RVec3(Vec3(p.joint[0], p.joint[1], p.joint[2])+shift);
            j.mAxisX1 = j.mAxisX2 = Vec3::sAxisY(); j.mAxisY1 = j.mAxisY2 = Vec3::sAxisZ();       // the first axis is the hinge's
            for (int t = 0; t < 3; t++) j.MakeFixedAxis(SixDOFConstraintSettings::EAxis(t));
            for (int r = 3; r < 6; r++) {
                const auto axis = SixDOFConstraintSettings::EAxis(r);
                if (r > 3 && p.axes == 1) { j.MakeFixedAxis(axis); continue; }
                j.MakeFreeAxis(axis); j.mMotorSettings[r].mSpringSettings = SpringSettings(ESpringMode::StiffnessAndDamping, p.stiffness, .06f*p.stiffness);
            }
            auto *joint = static_cast<SixDOFConstraint *>(j.Create(*made[p.parent], *made[i]));
            for (int r = 3; r < 6; r++) if (r == 3 || p.axes > 1) joint->SetMotorState(SixDOFConstraintSettings::EAxis(r), EMotorState::Position);
            world.AddConstraint(joint);
        }
    }
    world.OptimizeBroadPhase(); std::vector<double> took; took.reserve(ticks); uint most = 0;
    for (int n = 0; n < ticks; n++) {
        if (n%60 == 30) for (size_t k = 0; k < chests.size(); k++) all.AddImpulse(chests[k], Vec3(k%3 ? 20.f : -20.f, k%2 ? -30.f : 30.f, 0));
        const auto began = std::chrono::steady_clock::now(); const auto error = world.Update(1/240.f, 1, &scratch, jobs.get());
        took.push_back(std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now()-began).count()); if (error != EPhysicsUpdateError::None) { fprintf(stderr, "error %u\n", unsigned(error)); return 1; }
        most = std::max(most, world.GetNumActiveBodies(EBodyType::RigidBody));
    }
    uint64 hash = 1469598103934665603ull; bool finite = true;
    for (BodyID id : ids) { const RVec3 at = all.GetPosition(id); const Quat q = all.GetRotation(id); const float v[7] = {float(at.GetX()), float(at.GetY()), float(at.GetZ()), q.GetX(), q.GetY(), q.GetZ(), q.GetW()}; for (float x : v) { finite = finite && std::isfinite(x); for (int b = 0; b < 4; b++) hash = (hash^reinterpret_cast<const unsigned char *>(&x)[b])*1099511628211ull; } }
    double sum = 0; for (double t : took) sum += t; std::vector<double> sorted = took; std::sort(sorted.begin(), sorted.end());
    printf("{\"bodies\":%d,\"paired\":%d,\"threads\":%d,\"ticks\":%d,\"active\":%u,\"finite\":%s,\"mean_ms\":%.5f,\"median_ms\":%.5f,\"p99_ms\":%.5f,\"end\":\"%016llx\"}\n", bodies, paired, threads, ticks, most, finite ? "true" : "false", sum/ticks, sorted[ticks/2], sorted[ticks*99/100], (unsigned long long)hash);
}
