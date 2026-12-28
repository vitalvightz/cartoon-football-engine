// What the borrowed mathematics alone would cost for 22 players at 240 Hz: no library, the four ways a pushed limb could be let come back.
//
//     limb_springs PLAYERS TICKS
//
// Each player has two arms of four axes and a neck and trunk of three each. Every 60 ticks each is struck. Prints the ms of a tick for all players.
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

constexpr int AXES = 14;
struct Player { double q[AXES], v[AXES], k[AXES], c[AXES], m[AXES], mass[2][4][4]; };

// As now: one rate for everything (physics/constants.py: GIVE_BACK).
void as_now(Player &p, double dt) { const double kept = std::exp(-dt/.15); for (double &q : p.q) q *= kept; }

// Each axis its own damped spring, exactly.
void each_axis(Player &p, double dt)
{
    for (int i = 0; i < AXES; i++) {
        const double a = p.c[i]/(2*p.m[i]), w2 = p.k[i]/p.m[i], b = std::sqrt(w2-a*a), e = std::exp(-a*dt), c = std::cos(b*dt), s = std::sin(b*dt)/b, q = p.q[i], v = p.v[i];
        p.q[i] = e*(q*(c+a*s)+v*s); p.v[i] = e*(v*(c-a*s)-q*w2*s);
    }
}

// Each axis its own, the spring taken at the end of the tick (Catto 2011; Jolt's SpringPart.h).
void implicit_axis(Player &p, double dt)
{
    for (int i = 0; i < AXES; i++) { p.v[i] = (p.m[i]*p.v[i]-dt*p.k[i]*p.q[i])/(p.m[i]+dt*(p.c[i]+dt*p.k[i])); p.q[i] += dt*p.v[i]; }
}

// The same with an arm's four axes solved together, so that a blow to the hand turns elbow and shoulder as their masses have it.
void coupled_arms(Player &p, double dt)
{
    for (int arm = 0; arm < 2; arm++) {
        double a[4][4], b[4]; const int o = 4*arm;
        for (int i = 0; i < 4; i++) { b[i] = -dt*p.k[o+i]*p.q[o+i]; for (int j = 0; j < 4; j++) { a[i][j] = p.mass[arm][i][j]; b[i] += a[i][j]*p.v[o+j]; } a[i][i] += dt*(p.c[o+i]+dt*p.k[o+i]); }
        for (int j = 0; j < 4; j++) { for (int k = 0; k < j; k++) a[j][j] -= a[j][k]*a[j][k]; a[j][j] = std::sqrt(a[j][j]); for (int i = j+1; i < 4; i++) { for (int k = 0; k < j; k++) a[i][j] -= a[i][k]*a[j][k]; a[i][j] /= a[j][j]; } }
        for (int i = 0; i < 4; i++) { for (int k = 0; k < i; k++) b[i] -= a[i][k]*b[k]; b[i] /= a[i][i]; }
        for (int i = 3; i >= 0; i--) { for (int k = i+1; k < 4; k++) b[i] -= a[k][i]*b[k]; b[i] /= a[i][i]; }
        for (int i = 0; i < 4; i++) { p.v[o+i] = b[i]; p.q[o+i] += dt*b[i]; }
    }
    for (int i = 8; i < AXES; i++) { p.v[i] = (p.m[i]*p.v[i]-dt*p.k[i]*p.q[i])/(p.m[i]+dt*(p.c[i]+dt*p.k[i])); p.q[i] += dt*p.v[i]; }
}

int main(int argc, char **argv)
{
    const int players = argc > 1 ? atoi(argv[1]) : 22, ticks = argc > 2 ? atoi(argv[2]) : 200000; const double dt = 1./240;
    struct { const char *name; void (*step)(Player &, double); } ways[] = {{"as_now", as_now}, {"each_axis", each_axis}, {"implicit_axis", implicit_axis}, {"coupled_arms", coupled_arms}};
    printf("{\"players\":%d,\"ticks\":%d", players, ticks);
    for (const auto &way : ways) {
        std::vector<Player> all(players);
        for (int n = 0; n < players; n++) for (int i = 0; i < AXES; i++) {
            Player &p = all[n]; p.q[i] = p.v[i] = 0; p.m[i] = i < 8 ? .25-.02*(i%4) : i < 11 ? .1 : 2.; p.k[i] = i < 8 ? (i%4 < 3 ? 45+n : 10) : i < 11 ? 10 : 253; p.c[i] = 2*.3*std::sqrt(p.k[i]*p.m[i]);
            if (i < 8) for (int j = 0; j < 4; j++) p.mass[i/4][i%4][j] = i%4 == j ? p.m[i] : .04;
        }
        const auto began = std::chrono::steady_clock::now();
        for (int t = 0; t < ticks; t++) for (int n = 0; n < players; n++) { if (t%60 == 0) for (int i = 0; i < AXES; i++) { all[n].v[i] += .5; all[n].q[i] += .01; } way.step(all[n], dt); }
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now()-began).count()/ticks;
        double sum = 0; for (const Player &p : all) for (int i = 0; i < AXES; i++) sum += p.q[i]+p.v[i];
        printf(",\"%s\":{\"ms_per_tick\":%.7f,\"end\":%.17g}", way.name, ms, sum);
    }
    printf("}\n");
}
