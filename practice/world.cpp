// What happens on the practice pitch. Players are judged only by where they are, how fast they move and what they are good at.
#include <chrono>
#include <memory>
#include <vector>
#include <cstring>
#include "world.hpp"
#include "mind/worth.hpp"

namespace pitch {
using namespace mind;
constexpr double BACKSWING = .2;                       // s: a pass can't leave sooner after he makes up his mind (estimate)
constexpr double FOOT = 7;                             // m/s: a foot going in for the ball (estimate)
constexpr double LEG = .9, ARMS = 1.6, HELD = 2.5;      // m: a leg's reach, a keeper's, and how far the ball gets from a man who still has it
static double between(const Man& m) { return .3+.25*std::hypot(m.vx, m.vy)/m.fresh.top; }      // s from one touch to the next: a step on the ball standing, two at a run (estimate)
static double angle(double a, double b) { return std::fabs(std::remainder(a-b, 2*M_PI)); }

// Pace and tapering as match/players.py capacity. Starting, stopping and turning are set against real players (docs/TESTING_STANDARD.md, P1 to P6), so each rating has its own job:
// acceleration starts him, agility and balance stop and turn him. In the game acceleration does all three.
static Limits fresh(const Attributes& a) {
    double top = 5+5.6*std::pow(a.pace, .85), a0 = 2.6+4.1*std::pow(a.acceleration, .6), nimble = .7*a.agility+.3*a.balance, ratio = (.55+.06*a.agility+.04*a.balance)/1.3, lo = 0, hi = 1-1e-9;
    for (int i = 0; i < 40; i++) { double k = (lo+hi)/2; (k/-std::log(1-k) > ratio ? lo : hi) = k; }
    return {top, a0, 5.6+4.2*nimble, (180+320*a.agility)*M_PI/180, top*(.55+.10*a.agility), top*(.55+.12*a.agility), 3.2+4.7*nimble, 1.90-.50*a.balance, lo};
}
constexpr double REACTS = .23;      // s to see something he had no sign of: the same for everybody. Elite and sub-elite players don't differ in it, only in higher thinking (Huijgen 2015, 10.1371/journal.pone.0144580). Anticipation helps judge how a moving ball slows
static double left(const Man& m, const Attributes& a, double power) {      // fatigue, as match/players.py
    double used = .8*std::clamp((100-m.fitness)/65, 0., 1.)+.2*std::min(1., m.sprinted/36); return 1-(.42-.32*a.stamina)*(1-std::pow(1-used, power));
}

void World::tell(int what, int w, int to, int kind, double tx, double ty) { events.push_back({float(now), int8_t(what), int8_t(w), int8_t(to), int8_t(kind), float(ball.x), float(ball.y), float(tx), float(ty)}); }

void World::remember() { Past& p = past[now_tick/PAST_EVERY%PASTS]; p.t = now; std::memcpy(p.men, men, sizeof men); std::memcpy(p.playing, playing, sizeof playing); p.ball = ball; p.in_hands = in_hands; p.taker = taker; p.hits = hits; }

void World::begin(const Side* s, const Start& start, Switches w, uint64_t seed) {
    // Odd additive step: the high-bit offset starts sight half a period away from execution.
    sides[0] = s[0]; sides[1] = s[1]; changed = 0; on = w; luck.s = seed*7919+13; sight_luck.s = luck.s + (uint64_t{1}<<63); now_tick = 0; now = 0; hits = tried = 0; shot = false;
    holder = in_hands = taker = last_touch = kicker = meant_for = NOBODY; kicked_at = -9; held_since = 0; ready_at = 0;
    for (int i = 0; i < ALL; i++) {
        const Attributes& a = who(i); Man& m = men[i]; m = {}; m.x = start.x[i]; m.y = start.y[i]; m.facing = i < SIDE ? 0 : M_PI; m.fitness = 100-65*start.tired[i]; m.touched_at = m.tackled_at = -9;
        m.fresh = m.now = fresh(a); m.reaction = REACTS; playing[i] = true; off[i] = false; heard_hits[i] = 0;
        mind::begin(minds[i], uint32_t(seed*1000003+i*7919+1)); minds[i].think_at = .02f*i; for (bool& p : minds[i].sees.playing) p = true;
    }
    ball = {start.ball_x, start.ball_y, .11, 0, 0, 0, true};
    if (start.kick_off) kick_off(0); else if (start.holder >= 0) { holder = last_touch = start.holder; if (holder%SIDE == 0) in_hands = holder; }
    look_round();
}
// Before a kick-off everybody has had time to see where everyone is.
void World::look_round() {
    const int n = now_tick; for (int i = 0; i < PASTS; i++) { now_tick = n+i*PAST_EVERY; remember(); } now_tick = n;
    const bool all = on.sees_all; on.sees_all = true; for (int i = 0; i < ALL; i++) if (playing[i]) look(i); on.sees_all = all;
}

Self World::feels(int i) const {
    const Man& m = men[i]; const Attributes& a = who(i); bool away = i >= SIDE; Self s;
    s.me = i%SIDE; s.x = away ? LONG-m.x : m.x; s.y = away ? WIDE-m.y : m.y; s.vx = away ? -m.vx : m.vx; s.vy = away ? -m.vy : m.vy; s.facing = away ? m.facing+M_PI : m.facing; s.gaze = away ? m.gaze+M_PI : m.gaze;
    s.tired = 1-left(m, a, 1.4); s.legs = {float(m.now.top), float(m.now.accel), float(m.now.brake)}; s.knows = sides[i/SIDE].knows[i%SIDE]; s.can_touch = holder == i;
    s.rated = {float(a.vision), float(a.anticipation), float(a.decision), float(a.positioning), float(a.off_the_ball), float(a.teamwork), float(a.work_rate), float(a.passing), float(a.dribbling), float(a.finishing), float(a.concentration), float(a.composure), float(a.marking), float(a.first_touch)};
    return s;
}

void World::decide(int i) {
    Self s = feels(i); Mind& m = minds[i]; Shout shout; auto from = std::chrono::steady_clock::now();
    bool noting = i == watched && float(now) >= inside.t-1e-4f, thought = think(m, s, sides[i/SIDE].plan, float(now), shout, noting ? &inside.notes : nullptr, keeps);       // only a run somebody can look into has to explain itself
    thinking += std::chrono::duration<double>(std::chrono::steady_clock::now()-from).count();
    if (!thought) return;
    if (noting) { inside.t = now; inside.gaze = men[i].gaze; inside.reaction = men[i].reaction; caught = true; }
    Thought t; t.t = now; t.who = i; t.holder = m.holder; t.side_on_ball = m.side_on_ball; t.drew = m.why.drew; t.chose = m.doing; t.nearly = m.nearly; t.stay = m.why.stay; t.followed = m.why.followed; t.alone = m.why.alone; t.mates = m.why.mates; t.place_x = m.place_x; t.place_y = m.place_y; for (int j = 0; j < ALL; j++) { bool in = m.sees.playing[j]; t.sees[2*j] = in ? 10*m.sees.who[j].x : -9990; t.sees[2*j+1] = in ? 10*m.sees.who[j].y : -9990; }
    t.sees[2*(i%SIDE)] = 10*s.x; t.sees[2*(i%SIDE)+1] = 10*s.y; t.sees[44] = 10*m.sees.ball_x; t.sees[45] = 10*m.sees.ball_y; thoughts.push_back(t);
    if (shout.mine && !on.silent) for (int j = i/SIDE*SIDE, end = j+SIDE; j < end; j++) if (j != i && std::hypot(men[j].x-men[i].x, men[j].y-men[i].y) < 25) { minds[j].sees.calls = i%SIDE; }
}

void World::move(int i) {
    Man& m = men[i]; Mind& d = minds[i]; const Attributes& a = who(i); bool away = i >= SIDE; Limits l = m.now; const Option& o = d.doing;
    // His chest stays with the ball: a glance is head and eyes.
    double tx = o.x, ty = o.y, cap = l.top*(o.kind == Kind::go ? o.pace : 1), eye[2] = {holder == i ? d.look_x : d.sees.ball_x, holder == i ? d.look_y : d.sees.ball_y}; const double* watch = eye; bool faces = false;
    if (o.kind == Kind::win && holder != i) { Self s = feels(i); Point p = chase(d, s, float(now)); tx = p.x; ty = p.y; cap = l.top; if (d.first.kind >= Kind::pass && far(p.x, p.y, s.x, s.y) < LEG-.25) tx = s.x, ty = s.y; }      // means to play it as it comes, and can from here: he sets his feet
    if (away) { tx = LONG-tx; ty = WIDE-ty; eye[0] = LONG-eye[0]; eye[1] = WIDE-eye[1]; }
    if (holder == i || taker == i) {
        double bd = std::hypot(ball.x-m.x, ball.y-m.y);
        if (in_hands == i) { eye[0] = tx; eye[1] = ty; tx = m.x; ty = m.y; }
        else if (taker == i) { if (bd < .7) { eye[0] = tx; eye[1] = ty; tx = m.x; ty = m.y; } else { tx = ball.x; ty = ball.y; } cap = 4; }
        else if (o.kind == Kind::carry) { cap = l.top*(.72+.2*a.dribbling); if (bd > .8) { tx = ball.x+ball.vx*.25; ty = ball.y+ball.vy*.25; } watch = nullptr; if (std::hypot(tx-m.x, ty-m.y) < .3) watch = eye; }
        else { eye[0] = tx; eye[1] = ty; tx = ball.x+ball.vx*.2; ty = ball.y+ball.vy*.2; cap = std::min(cap, 5.); faces = true; }      // gets his feet right to kick it
    }
    if (now < m.slowed_until) { cap = std::min(cap, 1.5); l.accel *= .3; }
    double s[4] = {m.x, m.y, m.vx, m.vy}; step_legs(s, m.facing, l, tx, ty, cap, watch, TICK, faces);
    double v = std::hypot(s[2], s[3]); m.x = s[0]; m.y = s[1]; m.vx = s[2]; m.vy = s[3]; m.ran += v*TICK; if (v > 5.5) m.fast += v*TICK;
    // Tired by the work done: a usual match takes most from 100 to about 35, as match/ has it (estimate).
    double work = v/m.fresh.top; m.fitness = std::max(35., m.fitness-TICK*(.0035+.055*work*work)*(1.35-.5*a.stamina)); m.sprinted += TICK*((v > .7*m.fresh.top ? 1 : 0)-m.sprinted/45);
}

void World::collide() {                                 // two bodies can't share a place, and lose the speed they met with
    for (int i = 0; i < ALL; i++) for (int j = i+1; j < ALL; j++) {
        Man &a = men[i], &b = men[j]; double dx = b.x-a.x, dy = b.y-a.y, d = std::hypot(dx, dy); if (d >= .5 || d < 1e-9) continue;
        dx /= d; dy /= d; double closing = (a.vx-b.vx)*dx+(a.vy-b.vy)*dy, sa = .7+.6*who(i).strength, sb = .7+.6*who(j).strength, share = sb/(sa+sb);
        if (closing > 0) { a.vx -= closing*share*dx; a.vy -= closing*share*dy; b.vx += closing*(1-share)*dx; b.vy += closing*(1-share)*dy; }
        double push = .5-d; a.x -= push*share*dx; a.y -= push*share*dy; b.x += push*(1-share)*dx; b.y += push*(1-share)*dy;
    }
}

constexpr double BACKSPIN = 5*2*M_PI;
// What his foot doesn't take off a ball that comes at him: how fast it is still going, and which way. The same whether he stops it or strikes it.
Point World::spills(int i, const Ball& b) {
    const double poor = 1-who(i).first_touch, rx = b.vx-men[i].vx, ry = b.vy-men[i].vy, runs = std::hypot(rx, ry, b.vz)*(.05+.35*poor)*std::fabs(luck.normal()), dir = std::atan2(ry, rx)+(.3+1.2*poor)*luck.normal();
    return {float(runs*std::cos(dir)), float(runs*std::sin(dir))};
}
bool World::kick(int i, const Ball* coming) {
    Man& m = men[i]; const Option& o = coming ? minds[i].first : minds[i].doing; if (o.kind < Kind::pass || o.kind == Kind::carry) return false;
    if (coming && heard_hits[i] != hits) return false;      // it has been touched since he made up his mind
    bool set = in_hands == i || taker == i; if (now < ready_at || now-(coming ? minds[i].first_at : minds[i].chosen_at) < BACKSWING) return false;
    if (std::hypot(ball.x-m.x, ball.y-m.y) > (set ? 1.5 : LEG+.15) || ball.z > .9 && in_hands != i) return false;
    const Attributes& a = who(i); bool away = i >= SIDE; double tx = away ? LONG-o.x : o.x, ty = away ? WIDE-o.y : o.y, dx = tx-ball.x, dy = ty-ball.y, d = std::max(1., std::hypot(dx, dy)), dir = std::atan2(dy, dx);
    if (angle(dir, m.facing) > 1.3 || !set && gets_round(m.vx, m.vy, std::cos(dir), std::sin(dir)) > (coming ? BACKSWING : .05)) return false;     // turn first, and stop going the other way
    double crowd = 0; for (int j = (1-i/SIDE)*SIDE, end = j+SIDE; j < end; j++) crowd = std::max(crowd, 1-std::hypot(men[j].x-m.x, men[j].y-m.y)/4);
    if (set) crowd = 0; double stress = crowd*(1-.5*a.composure), poor = 1-a.passing, up = 0, v;
    if (o.kind == Kind::pass) {                                                                 // spread as match/bounded.py route_value
        double wrong = .008+.035*poor+.012*stress; dir += wrong*luck.normal();
        double lo = 8, hi = 30;                                                                 // still 30 km/h at a named mate, as in real matches (real.py)
        const double arrives = o.who == NOBODY ? 1 : 8.2;       // an in-play space clearance aims to leave the ball there, not to roll past an absent receiver
        for (int n = 0; n < 12; n++) { v = (lo+hi)/2; Ball b{0, 0, .11, v, 0, 0, true, v*5/7}; while (b.x < d && b.vx > 1) step_ball(b, 1./60); (b.x < d || b.vx < arrives ? lo : hi) = v; }
        v = std::min(30., v*(1+wrong*luck.normal()));
    } else if (o.kind == Kind::cross) {
        double wrong = .025+.10*poor+.06*stress; dir += .6*wrong*luck.normal(); d *= 1+wrong*luck.normal(); up = .45; double lo = 5, hi = 38;       // 26 degrees and 5 turns a second of backspin: then it is in the air as long as real ones, 16 to 51 m (docs/TESTING_STANDARD.md)
        for (int n = 0; n < 14; n++) { v = (lo+hi)/2; Ball b{0, 0, .11, v*std::cos(up), 0, v*std::sin(up), false, 0, BACKSPIN}; do step_ball(b, 1./60); while (b.vz > 0 || b.z > .6); (b.x < d ? lo : hi) = v; }
    } else {                                                                                    // ball/strikes.py: placed, or driven from further out
        double from = std::hypot((away ? 0 : LONG)-ball.x, MIDDLE-ball.y); v = (15+20*a.shot_power)*(from < 14 ? .74 : .92);
        constexpr double IN_PLAY = 2.5;                                                         // the engine's spread is for a still ball with nobody near; this makes real matches' share on target
        dir += IN_PLAY*(.01+.08*(1-a.finishing)+.04*(1-a.technique)+.04*(1-a.balance)+.08*stress)*luck.normal();
        double t = d/v; up = std::atan2(4.905*t*t+.9-.11, d)+IN_PLAY*(1+5*(1-a.technique)+3*(1-a.balance)+4*stress)*M_PI/180*luck.normal(); up = std::max(up, .0);
    }
    if (coming) tell(GOT, i, NOBODY, int(o.kind), o.pace);
    ball.vx = v*std::cos(up)*std::cos(dir); ball.vy = v*std::cos(up)*std::sin(dir); ball.vz = v*std::sin(up); ball.rolls = up == 0; ball.rolls_at = up == 0 ? v*5/7 : 0; if (in_hands == i) ball.z = .3;
    if (coming) { const Point more = spills(i, *coming); ball.vx += more.x; ball.vy += more.y; if (ball.rolls) ball.rolls_at = std::hypot(ball.vx, ball.vy)*5/7; }
    int side = i/SIDE; kicker = i; kicked_at = now; meant_for = o.who == NOBODY ? NOBODY : side*SIDE+o.who; shot = o.kind == Kind::shoot;
    tell(KICKED, i, meant_for, int(o.kind), tx, ty); hit(i); if (o.kind == Kind::cross) ball.back = BACKSPIN;
    // Offside is judged now, and matters if one of them touches it next.
    double way = side ? -1 : 1, last = -999, second = -999; for (int j = (1-side)*SIDE, end = j+SIDE; j < end; j++) if (playing[j]) { double x = way*(men[j].x-52.5); if (x > last) second = last, last = x; else second = std::max(second, x); }
    double line = std::max({second, way*(ball.x-52.5), 0.}); for (int j = 0; j < ALL; j++) off[j] = !set && j/SIDE == side && j != i && way*(men[j].x-52.5) > line+.2;
    holder = in_hands = taker = NOBODY; m.touched_at = now; return true;
}

void World::dribble(int i) {                            // pushes it on a little way, over and over: between touches it is anybody's
    Man& m = men[i]; const Option& o = minds[i].doing; double d = std::hypot(ball.x-m.x, ball.y-m.y); if (d > LEG || ball.z > .5 || now-m.touched_at < between(m)) return;
    const Attributes& a = who(i); bool away = i >= SIDE; double tx = away ? LONG-o.x : o.x, ty = away ? WIDE-o.y : o.y, dx = tx-m.x, dy = ty-m.y, go = std::hypot(dx, dy), wrong = .25-.2*a.dribbling;
    if (o.kind != Kind::carry || go < .8) { ball.vx = m.vx*.6; ball.vy = m.vy*.6; }                 // keeps it at his feet
    else {
        double dir = std::atan2(dy, dx)+wrong*.5*luck.normal(), v = std::max(0., m.vx*std::cos(dir)+m.vy*std::sin(dir));     // only as fast as he already goes that way: he has to turn before he can run after it
        double want = std::max(1.5, std::min({v+.9, m.now.top*(.72+.2*a.dribbling)+.2, std::sqrt(2*m.now.brake*go)*.8+.5}));
        want *= 1+wrong*luck.normal()*.6; double px = m.x+std::cos(dir)*.5-ball.x, py = m.y+std::sin(dir)*.5-ball.y;     // and in front of him
        ball.vx = std::cos(dir)*want+px*1.2; ball.vy = std::sin(dir)*want+py*1.2;
    }
    m.touched_at = now; last_touch = i;
}

// A ball above the knee meets his thigh, chest or head: a body in its way, as in the detailed engine (native/ball/contact.cpp, ball/contact.py). It comes back with .49 of the speed it closed with (restitution .55,
// 7 to 17 kg behind it against .43) and rubs along him (friction .2). Thigh and chest can go with it: at a third of its speed nothing is left. The head can't. How far off he is, in time and firmness, is
// ball.strikes.touch_spread. Says how far from him it comes down, m. Nobody jumps for a ball or aims a header yet.
constexpr double KNEE = .5, NECK = 1.5, BODY = .3, BACK = 1.49, RUBS = .2, DEEP = .15, ASIDE = 4;         // m; m; m from his middle to the ball's; share; friction; m a chest gives; m/s^2
static double steps(double seen) { return std::min(LEG-BODY, ASIDE/2*seen*seen*(seen > 0)); }       // how far he can get behind it, since he saw it coming
double World::off_the_body(int i, const Ball& b) {
    const Man& m = men[i]; const double poor = 1-who(i).first_touch, rx = b.vx-m.vx, ry = b.vy-m.vy, flat = std::hypot(rx, ry)+1e-6, ux = rx/flat, uy = ry/flat;
    const double seen = now-kicked_at-m.reaction, wide = (ball.y-m.y)*ux-(ball.x-m.x)*uy, off = std::copysign(std::clamp((std::fabs(wide)-steps(seen))/BODY, 0., .99), wide), in = std::sqrt(1-off*off), nx = -ux*in-uy*off, ny = -uy*in+ux*off, shuts = flat*in, need = shuts*(1-1/BACK);     // n: from him to the ball
    double gives = 0; if (ball.z < NECK && seen > .25) gives = need*std::max(0., 1-(.05+.5*poor)*std::fabs(luck.normal())-(.007+.045*poor)*std::fabs(luck.normal())*need/DEEP);
    const double presses = BACK*(shuts-gives), along = flat*off, slides = std::hypot(along, b.vz)+1e-6, keeps = 1-std::min(RUBS*presses/slides, .4), away = presses-shuts, side = along*keeps;
    const double vx = nx*away-ny*side, vy = ny*away+nx*side; ball.vx = m.vx+vx; ball.vy = m.vy+vy; ball.vz = b.vz*keeps; ball.rolls = false;
    return std::hypot(vx, vy)*(ball.vz+std::sqrt(ball.vz*ball.vz+19.62*(ball.z-.11)))/9.81;
}
void World::comes_off(int i, bool keeper) {             // it only comes off him, and is anybody's
    men[i].touched_at = now; tell(keeper && shot ? SAVED : BLOCKED, i, kicker); if (kicker != NOBODY && kicker/SIDE != i/SIDE) for (bool& o : off) o = false;
    hit(i); if (!keeper) shot = shot && luck.unit() < .3; kicker = i; kicked_at = now-DEFLECT_KICK_AGE; meant_for = NOBODY;
}

void World::get(int i, const Ball& before) {            // a first touch: how much of the ball's speed stays on, and where it goes
    Man& m = men[i]; const Attributes& a = who(i); int side = i/SIDE; double rx = before.vx-m.vx, ry = before.vy-m.vy, fast = std::hypot(rx, ry, before.vz);
    if (off[i] && kicker != NOBODY && kicker/SIDE == side) { tell(OFFSIDE, i); restart(1-side, ball.x, ball.y, NOBODY); return; }
    int had = holder; m.touched_at = now; bool box = std::fabs(ball.y-MIDDLE) < 20.16 && (side ? ball.x > 88.5 : ball.x < 16.5), given = kicker != NOBODY && kicker/SIDE == side && meant_for == i;
    if (i%SIDE == 0 && box && !given) { in_hands = holder = i; ball.vx = ball.vy = ball.vz = 0; ready_at = now+1.5; tell(CAUGHT, i); hit(i); shot = false; for (bool& o : off) o = false; return; }
    if (ball.z > KNEE) { if (off_the_body(i, before) > LEG) { comes_off(i, false); return; } ready_at = now+.25; }
    else {
    if (had == NOBODY && kick(i, &before)) return;         // plays it as it comes
    const Point more = spills(i, before); ball.vx = m.vx*.8+more.x; ball.vy = m.vy*.8+more.y; ball.vz = 0; ball.rolls = true; ready_at = now+.25; }
    if (had != i) held_since = now; holder = i; shot = false; kicker = NOBODY; for (bool& o : off) o = false; tell(GOT, i, had); hit(i);
}

void World::touches(const Ball& b) {
    if (taker != NOBODY) return;
    if (in_hands != NOBODY) { Man& m = men[in_hands]; ball = {m.x+.3*std::cos(m.facing), m.y+.3*std::sin(m.facing), .9, m.vx, m.vy, 0, true}; return; }
    if (holder != NOBODY) { Man& m = men[holder]; if (std::hypot(ball.x-m.x, ball.y-m.y) > HELD) { tell(LOST, holder); hits++; holder = NOBODY; } }
    int near = NOBODY; double best = 9; double sx = ball.x-b.x, sy = ball.y-b.y, len = sx*sx+sy*sy;
    for (int i = 0; i < ALL; i++) {
        if (i == holder || i == kicker && now-kicked_at < KICKER_WAIT) continue;
        Man& m = men[i]; double f = len > 0 ? std::clamp(((m.x-b.x)*sx+(m.y-b.y)*sy)/len, 0., 1.) : 0, d = std::hypot(b.x+sx*f-m.x, b.y+sy*f-m.y); if (d > ARMS) continue;
        bool keeper = i%SIDE == 0, theirs = holder != NOBODY && holder/SIDE != i/SIDE; if (holder != NOBODY && !theirs) continue;
        double since = now-kicked_at-m.reaction, stretch = std::clamp(since/CONTACT_RISE, 0., 1.), reach = contact_reach(stretch, false), top = 1.9;      // he can't stick a leg out at what he hasn't seen yet
        if (keeper && !theirs) reach = contact_reach(stretch, true), top = 2.6;
        if (ball.z > KNEE && !keeper) { const double ux = b.vx-m.vx, uy = b.vy-m.vy, ahead = -((ball.x-m.x)*ux+(ball.y-m.y)*uy)/(std::hypot(ux, uy)+1e-6); if (ahead > BODY) continue; reach = BODY+steps(since); }      // it has to come to him
        if (d > reach || ball.z > top) continue;
        const Attributes& a = who(i);
        if (theirs) {                                   // a tackle: whose foot gets to the ball first? A stand-in for the contact the real engine works out
            if (minds[i].doing.kind != Kind::win || now-m.tackled_at < .7 || !mind::lunge(minds[i], feels(i), float(now))) continue;
            Man& h = men[holder]; const Attributes& c = who(holder); double his = std::hypot(ball.x-h.x, ball.y-h.y); m.tackled_at = now;
            // His leg takes a moment to get there, and he times it more or less well; the other man's next touch is due, or he has to catch the ball up.
            // The delay after committing cannot shorten the fastest foot travel: .044 and the timing spread are provisional.
            // At rating 75 the mean preparation time stays .10 s; a less skilful player has more variable delay, not a chance of beating the minimum.
            double foot = .044+d/FOOT+(.04+.12*(1-a.defend))*std::fabs(luck.normal()), next = std::max(0., h.touched_at+between(h)-now)+std::max(0., his-LEG)/3;
            next = std::max(.05, next-.06*c.dribbling)+(.02+.06*(1-c.dribbling))*luck.normal();
            double px = ball.x-m.x, py = ball.y-m.y, along = std::clamp(((h.x-m.x)*px+(h.y-m.y)*py)/(px*px+py*py+1e-9), 0., 1.); bool body = std::hypot(m.x+px*along-h.x, m.y+py*along-h.y) < .3;    // the other man is in the way
            if (body || foot > next) { m.slowed_until = now+.55; tell(BEATEN, i, holder); continue; }
            tell(TACKLED, i, holder); h.slowed_until = now+.6; h.touched_at = h.tackled_at = now;
            if (luck.unit() < .5) { int was = holder; holder = NOBODY; get(i, ball); (void)was; }
            else { double dir = m.facing+luck.normal(), v = 2+4*luck.unit(); ball.vx = v*std::cos(dir); ball.vy = v*std::sin(dir); holder = NOBODY; kicker = NOBODY; for (bool& o : off) o = false; hit(i); m.touched_at = now; }
            return;
        }
        if (now-m.touched_at < TOUCH_AGAIN) continue;
        if (stretch <= 0 && !(d < .25)) continue;
        if (d < best) best = d, near = i;
    }
    if (near == NOBODY || holder != NOBODY) return;
    Man& m = men[near]; double fast = std::hypot(b.vx-m.vx, b.vy-m.vy, b.vz), seen = now-kicked_at-m.reaction; const Attributes& a = who(near); bool keeper = near%SIDE == 0;
    // Too hard or too sudden to bring down: it only comes off him.
    double keeps = keeper ? .6+.4*a.keeping : a.first_touch, holds = touch_control(fast, keeps, keeper, !(seen < READ_TOUCH));
    if ((keeper || ball.z <= KNEE) && luck.unit() > holds) {
        double dir = std::atan2(b.vy, b.vx)+DEFLECT_TURN*luck.normal(), v = deflect_speed(fast, luck.unit()); if (keeper) dir = std::atan2(b.vy, b.vx)+(luck.unit() < .5 ? KEEPER_DEFLECT_TURN : -KEEPER_DEFLECT_TURN);
        ball.vx = v*std::cos(dir); ball.vy = v*std::sin(dir); ball.vz = 2*luck.unit(); ball.rolls = true; comes_off(near, keeper); return;
    }
    get(near, b);
}

void World::restart(int side, double x, double y, int t) {
    ball = {std::clamp(x, .3, 104.7), std::clamp(y, .3, 67.7), .11, 0, 0, 0, true}; holder = in_hands = kicker = meant_for = NOBODY; shot = false; for (bool& o : off) o = false; hits++;
    if (t != NOBODY && !playing[t]) t = NOBODY;
    if (t == NOBODY) { double best = 999; for (int j = side*SIDE+1; j < side*SIDE+SIDE; j++) { double d = std::hypot(men[j].x-x, men[j].y-y); if (d < best) best = d, t = j; } }
    taker = t; last_touch = t; ready_at = now+3; held_since = now;
}
void World::kick_off(int side) {                        // everyone is put back in his own half, which takes no time here
    for (int i = 0; i < ALL; i++) {
        const Shape& s = sides[i/SIDE].plan.without; int k = i%SIDE; double x = k ? std::min(51., 32+.9*s.dx[k]) : 5, y = MIDDLE+(k ? s.dy[k]*1.2 : 0); Man& m = men[i];
        if (!playing[i]) continue;
        m.x = i < SIDE ? x : LONG-x; m.y = i < SIDE ? y : WIDE-y; m.vx = m.vy = 0; m.facing = i < SIDE ? 0 : M_PI;
        if (i/SIDE != side && std::hypot(m.x-52.5, m.y-MIDDLE) < 9.15) m.x = 52.5+(i < SIDE ? -9.2 : 9.2);
    }
    int t = side*SIDE+1; while (!playing[t]) t++; for (int j = t; j < side*SIDE+SIDE; j++) if (std::fabs(men[j].x-52.5) < std::fabs(men[t].x-52.5)) t = j;
    men[t].x = 52.5+(side ? .5 : -.5); men[t].y = MIDDLE; restart(side, 52.5, MIDDLE, t); ready_at = now+1.5;
}

// The keeper dives as the ball passes him, if he saw it in time. A made-up reach stands in for his body here.
bool World::dive(const Ball& b, int end) {
    int i = end ? SIDE : 0; Man& k = men[i]; double line = end ? 105 : 0, vx = ball.x-b.x; if (!playing[i]) return false;
    if (tried == hits || holder != NOBODY || std::fabs(k.x-line) > 12 || std::hypot(ball.vx, ball.vy) < 7 || (end ? vx <= 0 || ball.x < k.x-.3 : vx >= 0 || ball.x > k.x+.3)) return false;
    double to = (line-ball.x)/ball.vx, cross = ball.y+ball.vy*to; if (to < 0 || std::fabs(cross-MIDDLE) > 4.2 || ball.z > 3) return false;
    tried = hits; const Attributes& a = who(i); double has = now-kicked_at-k.reaction, reach = 1+std::clamp(has*(4.6+1.8*a.keeping), 0., 1.6+.9*a.keeping);
    if (std::hypot(ball.y-k.y, .7*std::max(0., ball.z-1.2)) > reach*(.95+.1*luck.normal())) return false;
    bool holds = luck.unit() < .35+.5*a.keeping-.02*std::hypot(b.vx, b.vy); k.touched_at = now; tell(SAVED, i, kicker); hit(i); tried = hits; shot = false;
    k.y = std::clamp(ball.y, k.y-1.5, k.y+1.5); k.slowed_until = now+1;
    if (holds) { in_hands = holder = i; ready_at = now+1.5; ball.vx = ball.vy = ball.vz = 0; tell(CAUGHT, i); return true; }
    double v = 5+6*luck.unit(), dir = (cross > MIDDLE ? 1 : -1)*(.9+1.*luck.unit()); ball.vx = (end ? -1 : 1)*v*std::cos(dir); ball.vy = v*std::sin(dir); ball.vz = 2*luck.unit(); kicker = i; kicked_at = now-DEFLECT_KICK_AGE; meant_for = NOBODY;
    return true;
}
void World::rules(const Ball& b) {
    if (taker != NOBODY || in_hands != NOBODY || dive(b, 0) || dive(b, 1)) return;
    for (int end = 0; end < 2; end++) {
        double line = end ? 105 : 0; if (end ? ball.x <= line : ball.x >= line) continue;
        double f = (line-b.x)/(ball.x-b.x), y = b.y+(ball.y-b.y)*f, z = b.z+(ball.z-b.z)*f, off_middle = y-MIDDLE; int attacks = end ? 0 : 1, keeper = (1-attacks)*SIDE;
        if (std::fabs(off_middle) < 3.66 && z < 2.44) {
            tell(GOAL, last_touch, attacks); kick_off(1-attacks); look_round(); return;
        }
        if (shot) tell(WIDE_OF, kicker);
        if (last_touch/SIDE == attacks) { tell(OUT, last_touch, 0); restart(1-attacks, end ? 99.5 : 5.5, MIDDLE+(y > MIDDLE ? 6 : -6), keeper); }
        else { tell(OUT, last_touch, 1); restart(attacks, line, y > MIDDLE ? 67.7 : .3, NOBODY); }
        return;
    }
    if (ball.y < 0 || ball.y > WIDE) { tell(OUT, last_touch, 2); restart(1-last_touch/SIDE, ball.x, ball.y < 0 ? 0 : WIDE, NOBODY); }
}

// As fast as he still is, as tired as he is.
void World::tire(int i) { Man& m = men[i]; const Attributes& a = who(i); double v = left(m, a, 1.4), p = left(m, a, 1.6), b = left(m, a, 1.9); m.now = m.fresh; m.now.top *= v; m.now.side_speed *= v; m.now.back_speed *= v; m.now.accel *= p; m.now.lateral_accel *= p; m.now.brake *= b; }

// Somebody outside alters the run. Nobody is told what to do about it: they find out by looking.
void World::change(const Change& c) {
    const int i = c.who; Man& m = men[i]; const double x = std::clamp(c.x, 0., 105.), y = std::clamp(c.y, 0., 68.);
    if (c.what == SIDES) {
        for (int j = 0; j < ALL; j++) if (std::memcmp(&who(j), &c.sides[j/SIDE].who[j%SIDE], sizeof(Attributes))) { sides[j/SIDE].who[j%SIDE] = c.sides[j/SIDE].who[j%SIDE]; men[j].fresh = fresh(who(j)); tire(j); }
        for (int t = 0; t < 2; t++) sides[t].plan = c.sides[t].plan, std::copy(c.sides[t].knows, c.sides[t].knows+SIDE, sides[t].knows);
    } else if (c.what == TIRED) { m.fitness = 100-65*std::clamp(c.x, 0., 1.); tire(i); }
    else if (c.what == BALL) { ball.x = x; ball.y = y; if (taker == NOBODY) holder = in_hands = NOBODY; hits++; }
    else if (c.what == PLACE && playing[i]) { if (holder == i) ball.x += x-m.x, ball.y += y-m.y; m.x = x; m.y = y; }        // with whatever speed he had
    else if (c.what == GIVE && playing[i]) {
        ball = {m.x+.4*std::cos(m.facing), m.y+.4*std::sin(m.facing), .11, m.vx, m.vy, 0, true}; holder = last_touch = i; in_hands = i%SIDE ? NOBODY : i; taker = kicker = meant_for = NOBODY; shot = false; for (bool& o : off) o = false;
        m.touched_at = held_since = ready_at = now; hits++; tell(GOT, i);
    } else if (c.what == ON && !playing[i]) {               // everyone is shown who comes on, and where
        playing[i] = true; m.x = x; m.y = y; m.vx = m.vy = 0; m.facing = std::atan2(MIDDLE-y, 52.5-x);
        for (int j = 0; j < ALL; j++) { bool away = j >= SIDE; minds[j].sees.who[away ? (i+SIDE)%ALL : i] = {float(away ? LONG-x : x), float(away ? WIDE-y : y), 0, 0, float(now), .3f, 0, .3f}; }
        bool all = on.sees_all; on.sees_all = true; look(i); on.sees_all = all; minds[i].started = minds[i].had_it = false;        // he has been watching, and starts afresh
    } else if (c.what == OFF && playing[i]) {
        int left = 0; for (int j = i/SIDE*SIDE+1, end = j+SIDE-1; j < end; j++) left += playing[j] && j != i; if (!left) return;        // somebody has to be able to kick off
        playing[i] = false; m.x = m.y = -999; m.vx = m.vy = 0; if (kicker == i) kicker = NOBODY; if (meant_for == i) meant_for = NOBODY; off[i] = false;
        if (holder == i) { holder = in_hands = NOBODY; ball.z = .11; hits++; } if (taker == i) restart(i/SIDE, ball.x, ball.y, NOBODY);
    }
}
void World::edit(const Change* c, int n) {
    int same = 0; while (same < n && same < int(changes.size()) && !std::memcmp(&c[same], &changes[same], sizeof(Change))) same++;
    int from = std::min(same < n ? c[same].tick : 1 << 30, same < int(changes.size()) ? changes[same].tick : 1 << 30); changes.assign(c, c+n); if (from >= now_tick && changed <= same) return;
    while (kept.size() > 1 && kept.back().state.now_tick > from) kept.pop_back();
    const Kept& k = kept.back(); static_cast<State&>(*this) = k.state; frames.resize(k.frames); thoughts.resize(k.thoughts); events.resize(k.events);
}
bool World::look_into(int who, double t, Inside& out) const {      // the same run again from the last kept state, writing down as he thinks. This one is left alone
    const Kept* k = nullptr; for (const Kept& q : kept) if (q.state.now <= t+1e-6) k = &q; if (!k) return false;
    auto w = std::make_unique<World>(); static_cast<State&>(*w) = k->state; w->changes = changes; w->watched = who; w->inside.t = t; w->run(now_tick); if (w->caught) out = w->inside; return w->caught;
}

// For replay.py. A row, five a second: side 1's eleven x, y; the ball x, y, z; which of them has it, 11 more if it is one of side 0, or -1; and whether it was touched.
void World::follow() {
    double u = now*5; int a = std::min(int(u+1e-6), rows-2); double f = std::min(1., u-a); const float *p = track+27*a, *q = p+27;
    auto put = [&](Man& m, const float* was, const float* is) { m.vx = (is[0]-was[0])*5; m.vy = (is[1]-was[1])*5; m.x = was[0]+m.vx*f/5; m.y = was[1]+m.vy*f/5; if (std::hypot(m.vx, m.vy) > 1) m.facing = std::atan2(m.vy, m.vx); };
    for (int k = 0; k < SIDE; k++) { put(men[SIDE+k], p+2*k, q+2*k); if (mates && k != only) put(men[k], mates+22*a+2*k, mates+22*(a+1)+2*k); }
    ball.vx = (q[22]-p[22])*5; ball.vy = (q[23]-p[23])*5; ball.vz = (q[24]-p[24])*5; ball.x = p[22]+ball.vx*f/5; ball.y = p[23]+ball.vy*f/5; ball.z = std::max(.11, p[24]+ball.vz*f/5); if (ball.z <= .3) ball.vz = 0;
    holder = p[25] < 0 ? NOBODY : (SIDE+int(p[25]))%ALL; for (int r = a; r < (row < 0 ? rows : a+1); r++) if (const float h = track[27*r+25]; h >= 0) { last_touch = h < SIDE ? SIDE : 0; break; }      // on its way from one to another it is still theirs; at the start, whoever gets it first
    if (a != row) { row = a; if (p[26] > .5) hits++; }
}
// Everybody starts already running as he was (22 x vx, vy), and has had a look round. Which way a man standing still faced isn't known: the ball.
void World::already_moving(const double* v) {
    for (int i = 0; i < ALL; i++) { Man& m = men[i]; m.vx = v[2*i]; m.vy = v[2*i+1]; m.facing = m.gaze = std::hypot(m.vx, m.vy) > 1 ? std::atan2(m.vy, m.vx) : std::atan2(ball.y-m.y, ball.x-m.x); }
    look_round();
}
void World::run(int until) {
    constexpr int think_every = 12;
    while (now_tick < until && !caught) {
        const int n = now_tick;
        if (keeps && n%KEEP_EVERY == 0 && (kept.empty() || kept.back().state.now_tick < n)) { kept.emplace_back(); Kept& k = kept.back(); k.state = *this; k.frames = frames.size(); k.thoughts = thoughts.size(); k.events = events.size(); }
        while (changed < int(changes.size()) && changes[changed].tick <= n) change(changes[changed++]);
        if (n%120 == 0) for (int i = 0; i < ALL; i++) tire(i);
        if (n%PAST_EVERY == 0) remember();
        if (n%12 == 0) { Frame f; f.t = now; f.bx = ball.x; f.by = ball.y; f.bz = ball.z; for (int i = 0; i < ALL; i++) f.x[i] = men[i].x, f.y[i] = men[i].y, f.tired[i] = std::lround((100-men[i].fitness)/.65), f.gaze[i] = std::lround(std::remainder(men[i].gaze, 2*M_PI)/M_PI*127); f.holder = holder; f.side = last_touch < 0 ? -1 : last_touch/SIDE; frames.push_back(f); }
        for (int i = 0, end = track ? SIDE : ALL; i < end; i++) if (playing[i] && (!mates || i == only) && (n+i)%think_every == 0) { look(i); decide(i); }
        if (caught) return;
        if (track) { for (int i = 0; i < SIDE; i++) if (playing[i] && (!mates || i == only)) move(i); now_tick++; now += TICK; follow(); continue; }
        Ball before = ball; for (int i = 0; i < ALL; i++) if (playing[i]) move(i); collide();
        if (in_hands == NOBODY && taker == NOBODY) step_ball(ball, TICK);
        now_tick++; now += TICK; touches(before); if (taker == NOBODY) rules(before);
        int has = taker != NOBODY ? taker : holder; if (has != NOBODY) { if (minds[has].doing.kind != Kind::go && minds[has].doing.kind != Kind::win && minds[has].had_it) { kick(has); } if (holder == has && in_hands == NOBODY && taker == NOBODY) dribble(has); }
    }
}
}

extern "C" {        // for lab.py
using namespace pitch;
static void count(const World& w, Counts& c) {
    c.frames = w.frames.size(); c.thoughts = w.thoughts.size(); c.events = w.events.size(); c.thinking = w.thinking;
    for (int i = 0; i < mind::ALL; i++) c.ran[i] = w.men[i].ran, c.fast[i] = w.men[i].fast, c.fitness[i] = w.men[i].fitness;
}
// keeps: hold on to a state every two seconds, so that it can be gone back into (pitch_edit) or looked into (pitch_inside). A plain run doesn't need it.
void* pitch_open(const Side* sides, const Start* start, const Switches* on, uint64_t seed, const Change* changes, int n, bool keeps) { World* w = new World{}; w->begin(sides, *start, *on, seed); w->changes.assign(changes, changes+n); w->keeps = keeps; return w; }
void pitch_go(void* p, double until, Counts* c) { World& w = *(World*)p; auto from = std::chrono::steady_clock::now(); w.run(int(std::lround(until/TICK))); count(w, *c); c->seconds = std::chrono::duration<double>(std::chrono::steady_clock::now()-from).count(); }
void pitch_edit(void* p, const Change* changes, int n, Counts* c) { World& w = *(World*)p; w.edit(changes, n); count(w, *c); }
bool pitch_inside(const void* p, int who, double t, Inside* out) { return ((const World*)p)->look_into(who, t, *out); }
// What there is from the given frame, thought and event on.
void pitch_read(const void* p, const int* from, Frame* f, Thought* t, Event* e) { const World* w = (const World*)p; std::copy(w->frames.begin()+from[0], w->frames.end(), f); std::copy(w->thoughts.begin()+from[1], w->thoughts.end(), t); std::copy(w->events.begin()+from[2], w->events.end(), e); }
// For replay.py: a real attack to play back, and a real pass struck at once.
void pitch_track(void* p, const float* t, int rows, const double* v, const float* mates, int only) { World& w = *(World*)p; w.track = t; w.rows = rows; w.mates = mates; w.only = only; w.follow(); w.already_moving(v); }
void pitch_moving(void* p, const double* v) { ((World*)p)->already_moving(v); }
// Set body orientation for a replay at its starting state, leaving gaze and velocity alone.
void pitch_face(void* p, int who, double angle) { ((World*)p)->men[who].facing = angle; }
// Controlled replays can seed a private plan without moving its author.
void pitch_private_pass(void* p, int carrier, double x, double y) {
    World& w = *(World*)p;
    mind::Mind& m = w.minds[carrier];
    m.doing = {mind::Kind::pass, mind::NOBODY, float(x), float(y), 0, 0, 0, 0, 0};
    m.chosen_at = w.now;
    m.had_it = true;
}
void pitch_ball_picture(const void* p, int who, float* out) {
    const World& w = *(const World*)p;
    const mind::Picture& picture = w.minds[who].sees;
    out[0] = picture.ball_vx;
    out[1] = picture.ball_vy;
}
void pitch_strike(void* p, int who, int to, double x, double y, bool air, const double* v) {
    World& w = *(World*)p; w.already_moving(v); Man& h = w.men[who]; h.facing = std::atan2(y-h.y, x-h.x); Mind& m = w.minds[who];
    double wrong = std::min(0., h.vx*std::cos(h.facing)+h.vy*std::sin(h.facing)); h.vx -= wrong*std::cos(h.facing); h.vy -= wrong*std::sin(h.facing);      // he did strike it, so by then he had stopped going the other way
    m.doing.kind = air ? Kind::cross : Kind::pass; m.doing.who = to; m.doing.x = x; m.doing.y = y; m.chosen_at = -9; w.ready_at = 0; w.kick(who);
}
void pitch_free(void* p) { delete (World*)p; }
// Offline diagnostics only. First reachable sample on a low ball, with the practice
// pitch's own ball and arrival laws. No access to the subsequent play.
void pitch_race(const double* men, int n, const double* kick, double* times) {
    double speed = std::hypot(kick[2], kick[3]);
    Ball b{kick[0], kick[1], .11, kick[2], kick[3], 0, true, speed*5/7};
    for (int i = 0; i < n; ++i) times[i] = 99;
    for (int tick = 1; tick <= 3*120; ++tick) {
        step_ball(b, TICK);
        if (b.x < 0 || b.x > 105 || b.y < 0 || b.y > 68) break;
        if (tick%6) continue;
        for (int i = 0; i < n; ++i) if (times[i] == 99) {
            const double* p = men+4*i;
            if (mind::soon(p[0], p[1], p[2], p[3], b.x, b.y, mind::ORDINARY.top, mind::ORDINARY.accel) <= tick*TICK)
                times[i] = tick*TICK;
        }
    }
}
void legs(double* s, double* facing, const Limits* l, double tx, double ty, const double* watch, double dt, int n) { for (int i = 0; i < n; i++) step_legs(s, *facing, *l, tx, ty, l->top, watch, dt); }
void capacity(const Attributes* a, Limits* l) { *l = fresh(*a); }
static mind::Scene scene(const float* men, int holder) {
    mind::Scene s{}; for (int i = 0; i < mind::ALL; i++) { s.x[i] = men[4*i]; s.y[i] = men[4*i+1]; s.vx[i] = men[4*i+2]; s.vy[i] = men[4*i+3]; }
    s.holder = holder; s.ball_x = s.x[holder]; s.ball_y = s.y[holder]; s.safe = false; s.late = 0; return s;
}
// Whether a moment is the very same, byte for byte, after `who` and then a defender have been tried somewhere else and put back.
bool puts_back(const float* men, int holder, int who, float x, float y) {
    mind::Moment m; m.imagine(scene(men, holder), mind::Taste{1, 0}); std::vector<char> was(sizeof m); std::memcpy(was.data(), &m, sizeof m); float worth = m.worth();
    mind::Undo undo; m.move(who, x, y, 1, 0, &undo); bool changed = m.worth() != worth; m.move(mind::SIDE+2, 60, 30, 0, 0, &undo);
    float then = m.worth(); m.costed = false; bool remembered = m.worth() == then; m.put_back(undo);       // what he remembers of it is never out of date, during or after
    return changed && remembered && m.worth() == worth && !std::memcmp(was.data(), &m, offsetof(mind::Moment, cost));
}
// What the brain makes of one moment: men[22] as x, y, vx, vy, the side with the ball first, attacking x = 105. out: its worth in goals, the chance the ball is lost soon.
void moment_worth(const float* men, int holder, float* out) {
    mind::Moment m; m.imagine(scene(men, holder), mind::Taste{1, 0}); float chance[mind::Moment::WAYS], good[mind::Moment::WAYS], harm[mind::Moment::WAYS]; m.weigh(chance, good, harm); out[0] = m.worth(); out[1] = m.loses(chance);
}
// Every pass he could play in a moment, as he would judge it if he knew where everyone was: 44 ways x (on, x, y, chance, good, harm).
void moment_ways(const float* men, int holder, float bx, float by, float passing, float* out) {
    mind::Scene s = scene(men, holder); s.ball_x = bx; s.ball_y = by; mind::Moment m; m.imagine(s, mind::Taste{1, 0}, passing); float c[mind::Moment::WAYS], g[mind::Moment::WAYS], h[mind::Moment::WAYS]; m.weigh(c, g, h);
    for (int w = 0; w < mind::Moment::CARRY; w++) for (float v : {float(m.on[w]), m.tx[w], m.ty[w], c[w], g[w], h[w]}) *out++ = v;
}
void ball_runs(Ball* b, double dt, int n) { for (int i = 0; i < n; i++) step_ball(*b, dt); }
}
