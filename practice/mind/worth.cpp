#include "worth.hpp"
#include <algorithm>

namespace mind {
Weights W;
// Karun Singh's Expected Threat (passing.XT, which tests/test_mind.py checks this against).
static const float XT[8][12] = {
    {.00638f,.00780f,.00845f,.00978f,.01126f,.01248f,.01474f,.01745f,.02122f,.02756f,.03485f,.03793f},
    {.00750f,.00879f,.00942f,.01059f,.01215f,.01385f,.01612f,.01870f,.02402f,.02953f,.04067f,.04648f},
    {.00888f,.00978f,.01001f,.01110f,.01269f,.01429f,.01686f,.01935f,.02412f,.02855f,.05491f,.06443f},
    {.00941f,.01083f,.01017f,.01132f,.01263f,.01485f,.01690f,.01997f,.02385f,.03511f,.10805f,.25745f},
    {.00941f,.01083f,.01017f,.01132f,.01263f,.01485f,.01690f,.01997f,.02385f,.03511f,.10805f,.25745f},
    {.00888f,.00978f,.01001f,.01110f,.01269f,.01429f,.01686f,.01935f,.02412f,.02855f,.05491f,.06443f},
    {.00750f,.00879f,.00942f,.01059f,.01215f,.01385f,.01612f,.01870f,.02402f,.02953f,.04067f,.04648f},
    {.00638f,.00780f,.00845f,.00978f,.01126f,.01248f,.01474f,.01745f,.02122f,.02756f,.03485f,.03793f}};

float danger(float x, float y) {
    float u = clamp(x/LONG*12-.5f, 0, 11), v = clamp(y/WIDE*8-.5f, 0, 7);
    int c = std::min(int(u), 10), r = std::min(int(v), 6); float fu = u-c, fv = v-r;
    return (XT[r][c]*(1-fu)+XT[r][c+1]*fu)*(1-fv)+(XT[r+1][c]*(1-fu)+XT[r+1][c+1]*fu)*fv;
}
float shot(const Scene& s, float x, float y, float finishing, float hurry, float* at) {
    float d = far(x, y, LONG, MIDDLE); if (at) *at = MIDDLE; if (d > 38) return 0;
    float spread = (.05f+.06f*(1-finishing)+.05f*hurry)*d, best = 0;       // m it strays by at the goal (ball.strike_error's size)
    for (float aim : {-2.9f, -1.4f, 1.4f, 2.9f}) {
        float ty = MIDDLE+aim, dx = LONG-x, dy = ty-y, len = std::sqrt(dx*dx+dy*dy)+1e-3f;
        float wide = (POST-std::fabs(aim))/spread, inside = (POST+std::fabs(aim))/spread;
        float target = clamp(1/(1+std::exp(-1.7f*wide))+1/(1+std::exp(-1.7f*inside))-1, 0, 1)*.8f;       // .8: over the bar
        float open = 1;
        for (int i = SIDE; i < ALL; i++) {
            float along = ((s.x[i]-x)*dx+(s.y[i]-y)*dy)/len, off = std::fabs((s.x[i]-x)*dy-(s.y[i]-y)*dx)/len;
            if (along < .3f || along > len+1) continue;
            float has = along/24;                                       // s before it is level with him
            float covers = i == SIDE ? 1.f+clamp((has-.24f)*6, 0, 2.4f) : .45f+clamp((has-NOTICE)*2, 0, .8f);
            open *= 1-(i == SIDE ? .97f : .7f)/(1+std::exp((off-covers)/.3f));
        }
        if (target*open > best) { best = target*open; if (at) *at = ty; }
    }
    return best;
}
bool offside(const Scene& s, int who) {
    float last = -1, second = -1;
    for (int i = SIDE; i < ALL; i++) { if (s.x[i] > last) { second = last; last = s.x[i]; } else second = std::max(second, s.x[i]); }
    return s.x[who] > std::max(std::max(second, s.ball_x), LONG/2)+.3f;
}
Scene other_side(const Scene& s) {
    Scene o; o.holder = NOBODY; o.safe = false; o.late = s.late; o.ball_x = LONG-s.ball_x; o.ball_y = WIDE-s.ball_y;
    for (int i = 0; i < ALL; i++) { int j = (i+SIDE)%ALL; o.x[i] = LONG-s.x[j]; o.y[i] = WIDE-s.y[j]; o.vx[i] = -s.vx[j]; o.vy[i] = -s.vy[j]; }
    return o;
}

// How far one man gets in the way between (px, py) and the goal at `goal`, 0 to 1: can he be there before the one with the ball?
static inline float blocks(float x, float y, float px, float py, float goal, float dir) {
    float dx = goal-9*dir-px, dy = (MIDDLE-py)*.8f, d = std::sqrt(dx*dx+dy*dy), ahead = -9;
    dx = dx*dir > 0 ? dx : 0;
    for (float f : {.3f, .65f, 1.f}) { float ex = px+dx*f-x, ey = py+dy*f-y, a = (1.5f+f*d)*.14f-std::sqrt(ex*ex+ey*ey)*.13f; ahead = a > ahead ? a : ahead; }
    return clamp(ahead*1.4f+.5f, 0, 1);
}
// The map is an average, against a side that is mostly behind the ball. Fewer who can get in the way in time: worth more,
// up to a man alone with the keeper. (Estimates. Counters beat slow attacks only against a defence out of place: Tenga 2010.)
static inline float clear(float in_way, float to_goal, float value) { float alone = .36f*std::exp(-to_goal/80)-value; return value+std::exp(-1.1f*in_way)*(alone > 0 ? alone : 0); }

void Moment::ways_to(int j) {
    float bx = s.ball_x, by = s.ball_y; bool can = j != s.holder && s.x[j] > -50 && !offside(s, j);
    for (int k = 0; k < EACH; k++) {
        int w = j*EACH+k; bool air = k > 1; float d = far(bx, by, s.x[j], s.y[j]), t = .3f+d/14;
        tx[w] = clamp(s.x[j]+s.vx[j]*t*.7f+(k&1)*8, 1, 104); ty[w] = clamp(s.y[j]+s.vy[j]*t*.7f, 1, 67); d = far(bx, by, tx[w], ty[w]);
        on[w] = can && d > 3 && !(air && d < 16); float speed = air ? 17.f : 11.f+.12f*std::min(d, 40.f);
        takes[w] = .15f+d/speed+(air ? .5f : 0); float his_t = soon(s.x[j], s.y[j], s.vx[j], s.vy[j], tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
        there[w] = std::max(takes[w], his_t); his[w] = likely(takes[w]+.35f-his_t); long_[w] = d; loft[w] = air; room_counts[w] = .5f;
        for (int q = 0; q < STEPS; q++) {
            float f = air ? 1 : float(q+1)/STEPS; px[q][w] = bx+(tx[w]-bx)*f; py[q][w] = by+(ty[w]-by)*f; when[q][w] = f == 1 ? there[w] : .15f+f*d/speed;
        }
    }
    float x = s.x[j], y = s.y[j], vx = s.vx[j], vy = s.vy[j], out = can && j ? 0 : 20, *g = gets[j];
    for (int w = GROUND; w < WAYS; w++) g[w] = out+soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
}
void Moment::first_there() {
    float best[WAYS]; for (int w = GROUND; w < WAYS; w++) best[w] = 20;
    for (int j = 0; j < SIDE; j++) for (int w = GROUND; w < WAYS; w++) best[w] = gets[j][w] < best[w] ? gets[j][w] : best[w];
    for (int w = GROUND; w < WAYS; w++) { there[w] = best[w] > takes[w] ? best[w] : takes[w]; his[w] = likely(takes[w]+1-best[w]); }
}
void Moment::opponent(int i, int from, int to) {
    float x = s.x[SIDE+i], y = s.y[SIDE+i], vx = s.vx[SIDE+i], vy = s.vy[SIDE+i]; float *st = stops[i], *ro = room[i], *be = behind[i];
    float best[WAYS]; for (int w = from; w < to; w++) best[w] = -9; int whole = to; if (to > GROUND) to = GROUND;
    for (int q = 0; q < STEPS; q++) for (int w = from; w < to; w++) {
        float a = when[q][w]-NOTICE-soon(x, y, vx, vy, px[q][w], py[q][w], ORDINARY.top, ORDINARY.accel); best[w] = a > best[w] ? a : best[w];
    }
    for (int w = from; w < to; w++) st[w] = 1-.95f*likely(best[w]);
    to = whole; for (int w = from; w < to; w++) ro[w] = soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
    if (i) for (int w = from; w < to; w++) be[w] = blocks(x, y, tx[w], ty[w], LONG, 1); else for (int w = from; w < to; w++) be[w] = 0;
}
void Moment::covers(int i) { for (int w = 0; w < WAYS; w++) back[i][w] = i ? blocks(s.x[i], s.y[i], tx[w], ty[w], 0, -1) : 0; }

void Moment::imagine(const Scene& scene, const Taste& t, float skill) {
    s = scene; taste = t; passing = skill; float bx = s.ball_x, by = s.ball_y;
    for (int w = GROUND; w < WAYS; w++) {
        int k = w-GROUND; tx[w] = 5.8f+11.67f*(k/5); ty[w] = 6.8f+13.6f*(k%5); on[w] = k < 45 && s.holder >= 0; if (k >= 45) tx[w] = bx, ty[w] = by;
        long_[w] = loft[w] = 0; room_counts[w] = .5f; takes[w] = .3f+far(bx, by, tx[w], ty[w])/14;
    }
    for (int j = 0; j < SIDE; j++) ways_to(j);
    first_there();
    constexpr Point GO[5] = {{8, 0}, {6, 5}, {6, -5}, {0, 7}, {0, -7}};
    for (int w = CARRY; w < GROUND; w++) {
        int k = w-CARRY; on[w] = s.holder >= 0; tx[w] = k < 5 ? clamp(bx+GO[k].x, 1, 104) : bx; ty[w] = k < 5 ? clamp(by+GO[k].y, 1, 67) : by;
        takes[w] = there[w] = 1.4f; his[w] = 1; long_[w] = loft[w] = room_counts[w] = 0; for (int q = 0; q < STEPS; q++) px[q][w] = tx[w], py[q][w] = ty[w], when[q][w] = 1.4f;
    }
    for (int i = 0; i < SIDE; i++) opponent(i, 0, WAYS), covers(i), rush[i] = 1-likely(.75f-soon(s.x[SIDE+i], s.y[SIDE+i], s.vx[SIDE+i], s.vy[SIDE+i], bx, by, ORDINARY.top, ORDINARY.accel));
}
void Moment::move(int i, float x, float y, float vx, float vy) {
    s.x[i] = x; s.y[i] = y; s.vx[i] = vx; s.vy[i] = vy;
    if (i >= SIDE) { i -= SIDE; opponent(i, 0, WAYS); rush[i] = 1-likely(.75f-soon(x, y, vx, vy, s.ball_x, s.ball_y, ORDINARY.top, ORDINARY.accel)); }
    else if (i == s.holder) { s.ball_x = x; s.ball_y = y; imagine(Scene(s), taste, passing); }
    else { ways_to(i); first_there(); for (int k = 0; k < SIDE; k++) { opponent(k, i*EACH, i*EACH+EACH); for (int w = i*EACH; w < i*EACH+EACH; w++) back[k][w] = k ? blocks(s.x[k], s.y[k], tx[w], ty[w], 0, -1) : 0; } covers(i); }
}
float Moment::hurried() const { if (s.safe || s.holder < 0) return 0; float free = 1; for (float r : rush) free *= r; return 1-free; }
void Moment::weigh(float* chance, float* good, float* harm) const {
    float hurry = hurried(), space[WAYS], ahead[WAYS], cover[WAYS];
    for (int w = 0; w < WAYS; w++) {                            // it strays by as much as match/bounded.py has it
        float strays = long_[w]*(loft[w] > 0 ? .025f+.10f*(1-passing)+.06f*hurry : .008f+.035f*(1-passing)+.012f*hurry);
        chance[w] = his[w]/(1+strays*strays/4); space[w] = 9; ahead[w] = cover[w] = 0;
    }
    for (int i = 0; i < SIDE; i++) for (int w = 0; w < GROUND; w++) chance[w] *= stops[i][w];
    for (int i = 0; i < SIDE; i++) for (int w = GROUND; w < WAYS; w++) chance[w] *= 1-.95f*likely(there[w]-NOTICE-room[i][w]);
    for (int i = 0; i < SIDE; i++) for (int w = 0; w < WAYS; w++) { space[w] = room[i][w] < space[w] ? room[i][w] : space[w]; ahead[w] += behind[i][w]; cover[w] += back[i][w]; }
    for (int w = 0; w < WAYS; w++) {
        float x = tx[w], y = ty[w], off = (y-MIDDLE)*(y-MIDDLE)*.64f; good[w] = clear(ahead[w], std::sqrt((LONG-9-x)*(LONG-9-x)+off), danger(x, y));
        good[w] *= 1-room_counts[w]+room_counts[w]*likely(space[w]-takes[w]-.4f);
        harm[w] = taste.loss*clear(cover[w], std::sqrt((x-9)*(x-9)+off), danger(LONG-x, WIDE-y));
    }
}
float Moment::worth() const {
    struct Found { float v, x, y; } found[SIDE+7]; int n = 0; float chance[WAYS], good[WAYS], harm[WAYS], hurry = hurried(); weigh(chance, good, harm);
    for (int w = 0; w < GROUND; w += w < CARRY ? EACH : 1) {
        Found best{0, 0, 0}; for (int k = w; k < w+(w < CARRY ? EACH : 1); k++) { float v = on[k] ? chance[k]*good[k]-(1-chance[k])*harm[k] : 0; if (v > best.v) best = {v, tx[k], ty[k]}; }
        if (best.v > 0) found[n++] = best;
    }
    if (s.holder >= 0) { float v = shot(s, s.ball_x, s.ball_y, .75f, hurry); if (v > .01f) found[n++] = {v, LONG, MIDDLE}; }
    // More ways out are better, the best most of all; a second one in the same place is hardly another way.
    std::sort(found, found+n, [](const Found& a, const Found& b) { return a.v > b.v; });
    float sum = 0;
    for (int a = 0; a < n; a++) {
        float fresh = 1;
        for (int b = 0; b < a; b++) { float d = far(found[a].x, found[a].y, found[b].x, found[b].y)/10; fresh = std::min(fresh, 1-std::exp(-d*d)); }
        float v = found[a].v*fresh; sum += v*v*v;
    }
    float ground = 0; if (s.holder >= 0) for (int w = GROUND; w < WAYS; w++) { float v = chance[w]*good[w]-(1-chance[w])*harm[w]; ground += (v > 0 ? v : 0)*std::exp(-takes[w]*.5f); }
    return std::exp(-taste.waits*s.late)*(1-W.hurried*hurry)*(W.now*std::cbrt(sum)+W.ground*ground)-(W.breaks+W.pressed*hurry)*harm[HERE];
}
}
