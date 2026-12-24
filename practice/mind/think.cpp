// Deciding. He imagines each thing he could do, what others would do about it, and how good that moment is for his side.
// There are no modes: attacking, defending, pressing and countering are what the best choice happens to be.
#include "worth.hpp"
#include <algorithm>

namespace mind {
constexpr float MEMORY = 2.3f;              // s he can carry someone on in his head (movement/traits.py)
constexpr float AHEAD[2] = {.9f, 2.4f};     // s: the two moments he imagines
constexpr float LEFT_TO_ME = 1.2f;          // s it takes to see that a ball meant for someone else won't be met (estimate)

static float chance(Mind& m) {              // 0 to 1, his own luck: nobody else's thinking changes it
    uint32_t h = m.seed*2654435761u ^ ++m.choices*2246822519u; h ^= h >> 15; h *= 3266489917u; h ^= h >> 13; h *= 668265263u; h ^= h >> 16;
    return (h & 0xffffff)/16777216.f;
}
static float luck(Mind& m) { return -std::log(-std::log(clamp(chance(m), 1e-6f, 1-1e-6f))); }

void begin(Mind& m, uint32_t seed) { m = Mind{}; m.seed = seed; m.holder = m.last = NOBODY; m.turned_over_at = -99; m.look_until = -1; m.sees.calls = m.sees.in_hands = NOBODY; }

struct Now { float x[ALL], y[ALL], vx[ALL], vy[ALL]; float p_ours; int theirs; Point mine, his, him; float t_me, t_mates, t_them, t_caller; int mate; };     // where and when I, the first team-mate and the first opponent would meet it

static float carries(float t, float dies) { return dies*(1-std::exp(-t/dies)); }

// Where he thinks everyone is this instant.
static void place_everyone(const Mind& m, const Self& s, const TeamPlan& team, float now, Now& n) {
    const Shape& shape = m.side_on_ball > 0 ? team.with : team.without;
    for (int i = 0; i < ALL; i++) {
        const Seen& w = m.sees.who[i];
        if (!m.sees.playing[i]) { n.x[i] = -999; n.y[i] = -999; n.vx[i] = n.vy[i] = 0; continue; }
        float age = now-w.at, on = carries(age, 1.f), fade = std::exp(-age);
        n.x[i] = clamp(w.x+w.vx*on, 0, LONG); n.y[i] = clamp(w.y+w.vy*on, 0, WIDE); n.vx[i] = w.vx*fade; n.vy[i] = w.vy*fade;
        if (i && i < SIDE && age > MEMORY) {            // long unseen: he'll be about where he belongs, if you know the system
            float f = s.knows*(1-std::exp(-(age-MEMORY)/2)), ox = shape.dx[i]-shape.dx[s.me], oy = shape.dy[i]-shape.dy[s.me];
            n.x[i] += f*(clamp(m.place_x+ox, 0, LONG)-n.x[i]); n.y[i] += f*(clamp(m.place_y+oy, 0, WIDE)-n.y[i]);
        }
    }
    n.x[s.me] = s.x; n.y[s.me] = s.y; n.vx[s.me] = s.vx; n.vy[s.me] = s.vy;
}
// When and where somebody could meet the ball, as he expects it to run.
static float meets(const Picture& p, float x, float y, float vx, float vy, Legs legs, float anticipation, Point& at) {
    float air = lands_in(p), was = 0, late = 0; at = {p.ball_x, p.ball_y};
    for (float t = air > .1f ? air : .1f; t < 6; t += t < 1.5f ? .2f : .5f) {
        Point b = ball_ahead(p, t, anticipation); if (b.x < 0 || b.x > LONG || b.y < 0 || b.y > WIDE) return 8;
        float by = soon(x, y, vx, vy, b.x, b.y, legs.top, legs.accel)-t;
        if (by <= 0) { if (was > 0) { t = was+(t-was)*late/(late-by); b = ball_ahead(p, t, anticipation); } at = b; return t; }
        was = t; late = by;
    }
    return 9;
}
Point chase(const Mind& m, const Self& s, float now) {
    Picture p = m.sees; carry_ball(p, now, s.rated.anticipation); Point at;
    if (m.holder == NOBODY) { meets(p, s.x, s.y, s.vx, s.vy, s.legs, s.rated.anticipation, at); return at; }
    return ball_ahead(p, .1f, s.rated.anticipation);
}
// Who gets to the ball first, as far as he can tell.
static void race(const Mind& m, const Self& s, Now& n) {
    const Point ball{m.sees.ball_x, m.sees.ball_y}; n.t_me = n.t_mates = n.t_them = n.t_caller = 9; n.mate = s.me ? 0 : 1; n.theirs = SIDE; n.mine = n.his = n.him = ball; float near[2] = {99, 99};
    bool passed = m.holder == NOBODY && std::hypot(m.sees.ball_vx, m.sees.ball_vy) > 4;     // whoever kicked it didn't mean it for himself
    for (int i = 0; i < ALL; i++) {
        if (!m.sees.playing[i]) continue;
        Point at; float got = meets(m.sees, n.x[i], n.y[i], n.vx[i], n.vy[i], i == s.me ? s.legs : ORDINARY, s.rated.anticipation, at)+(passed && i == m.last ? LEFT_TO_ME : 0), d = far(n.x[i], n.y[i], ball.x, ball.y);
        if (i == s.me) { n.t_me = got; n.mine = at; continue; }
        if (i == m.sees.calls) n.t_caller = got;
        bool them = i >= SIDE; float& t = them ? n.t_them : n.t_mates;
        if (got < t || (got == t && d < near[them])) { t = got; near[them] = d; (them ? n.theirs : n.mate) = i; (them ? n.him : n.his) = at; }
    }
}

// The moment t from now, seen from the side with the ball, if `who` has it at `at`. Everyone carries on, except the man on each side
// whose job is plain: the first to the ball goes to it, and the nearest without it closes him down. So nobody does a job already being done.
static Scene moment(const Mind& m, const Now& n, int me, float ahead, int who, Point at, float met = 0) {
    Scene s; float t = std::max(ahead, met); s.late = t-ahead; float on = carries(t, .8f), fade = std::exp(-t/.8f);
    for (int i = 0; i < ALL; i++) { s.x[i] = n.x[i]+n.vx[i]*on; s.y[i] = clamp(n.y[i]+n.vy[i]*on, 0, WIDE); s.vx[i] = n.vx[i]*fade; s.vy[i] = n.vy[i]*fade; if (s.x[i] > -50) s.x[i] = clamp(s.x[i], 0, LONG); }
    s.holder = who; s.safe = m.sees.in_hands != NOBODY || m.sees.restart; s.x[who] = s.ball_x = at.x; s.y[who] = s.ball_y = at.y;
    int keeper = who < SIDE ? SIDE : 0; float gx = keeper ? LONG : 0, away = far(at.x, at.y, gx, MIDDLE);
    if (away > 1 && away < 45) { float out = std::min(3.5f, away*.25f); s.x[keeper] = gx+(at.x-gx)/away*out; s.y[keeper] = MIDDLE+(at.y-MIDDLE)/away*out; }    // a keeper keeps in the way
    if (!s.safe) {
        int first = who < SIDE ? SIDE : 0, closer = NOBODY; float near = 25;
        for (int i = first; i < first+SIDE; i++) if (i%SIDE) { float d = far(n.x[i], n.y[i], at.x, at.y); if (d < near) near = d, closer = i; }
        if (closer != NOBODY && closer != me && near > 1.5f) {
            float f = std::min(near-1.5f, 5.5f*std::max(0.f, t-.3f))/near; s.x[closer] = n.x[closer]+(at.x-n.x[closer])*f; s.y[closer] = n.y[closer]+(at.y-n.y[closer])*f;
        }
    }
    if (who < SIDE) return s;
    Scene o = other_side(s); o.holder = s.holder-SIDE; o.safe = s.safe; return o;
}

// Where the shape says he belongs: beside the mates he has seen, and on the right part of the pitch, which stops the whole
// shape sliding off or turning as each man follows the next.
static void belongs(Mind& m, const Self& s, const TeamPlan& team, const Now& n, float now) {
    bool ours = m.side_on_ball > 0; const Shape& shape = ours ? team.with : team.without; const GamePlan& g = team.plan;
    if (s.me == 0) { m.place_x = 5; m.place_y = MIDDLE; return; }
    float middle = ours ? clamp(m.sees.ball_x-6+10*g.risk, 28, 76) : std::min(24+36*g.height, m.sees.ball_x-4);
    float sum = 0, x = 0, y = 0;
    for (int j = 1; j < SIDE; j++) {
        if (j == s.me || !m.sees.playing[j] || now-m.sees.who[j].at > MEMORY) continue;
        float ox = shape.dx[s.me]-shape.dx[j], oy = shape.dy[s.me]-shape.dy[j], w = std::exp(-std::hypot(ox, oy)/20);
        sum += w; x += w*(n.x[j]+ox); y += w*(n.y[j]+oy);
    }
    // Without the ball the middle of the team belongs on the line from the ball to their own goal; with it, on the middle of the pitch.
    float across = ours ? MIDDLE : MIDDLE+(m.sees.ball_y-MIDDLE)*std::min(1.f, middle/std::max(m.sees.ball_x, 1.f)), pitch = W.pitch*sum+.02f; sum += pitch;
    x += pitch*(middle+shape.dx[s.me]); y += pitch*(across+shape.dy[s.me]);
    m.place_x = clamp(x/sum, 2, 103); m.place_y = clamp(y/sum, 1, 67);
}

struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; };     // [0] we have it, [1] they do

// How the next moments look if he does this. Attackers ask twice: the man minding him comes along, or lets him go.
static float imagine(const Imagined& im, const Self& s, float x, float y, float pace, float p, Mind::Why* why = nullptr) {
    float top = s.legs.top*pace, takes = soon(s.x, s.y, s.vx, s.vy, x, y, top, s.legs.accel)+.05f, d = far(s.x, s.y, x, y), total = 0;
    float ux = d > .5f ? (x-s.x)/d : 0, uy = d > .5f ? (y-s.y)/d : 0;
    for (int h = 0; h < 2; h++) {
        float f = clamp(AHEAD[h]/takes, 0, 1); f = f*f*(3-2*f)*.5f+f*.5f;       // slow away, as anyone is
        float mx = s.x+(x-s.x)*f, my = s.y+(y-s.y)*f, mv = takes > AHEAD[h] ? top*std::min(1.f, .4f+f) : 0, here = 0;
        if (im.worth_it[0] && im.at[0][h].s.holder == s.me) here += p*im.at[0][h].worth();      // I'll have it
        else if (im.worth_it[0]) {
            Moment a = im.at[0][h]; float was_x = a.s.x[s.me], was_y = a.s.y[s.me]; a.move(s.me, mx, my, ux*mv, uy*mv);
            float left = a.worth(), then = left; int minder = NOBODY; float near = 14;
            for (int i = SIDE+1; i < ALL; i++) { float q = far(a.s.x[i], a.s.y[i], was_x, was_y); if (q < near) near = q, minder = i; }
            if (minder != NOBODY && d > 2) {
                float can = clamp((AHEAD[h]-NOTICE*2)/AHEAD[h], 0, 1)*W.follows;
                a.move(minder, a.s.x[minder]+(mx-s.x)*can, a.s.y[minder]+(my-s.y)*can, a.s.vx[minder], a.s.vy[minder]); then = a.worth();
            }
            here += p*(.7f*std::min(left, then)+.3f*std::max(left, then));      // he'll mostly choose what hurts us least
            if (why && h) { why->drew = minder; why->followed = then; why->alone = left; a.move(s.me, -999, 0, 0, 0); why->mates = a.worth(); }
        }
        if (im.worth_it[1]) {
            Moment b = im.at[1][h]; b.move(SIDE+s.me, LONG-mx, WIDE-my, -ux*mv, -uy*mv); here -= (1-p)*b.worth();
        }
        total += .5f*here;
    }
    return total;
}

// He doesn't drop what he is doing for something barely better: doubt builds up until it is worth changing, at once if it is
// clearly wrong, slowly if it is close, and not at all if it hardly matters. That is how people settle choices (drift diffusion).
static Option choose(Mind& m, Option* o, int n, float skill, float heat, int current, float now) {
    float v[64]; for (int i = 0; i < n; i++) v[i] = o[i].worth;
    std::sort(v, v+n); float spread = .5f*(v[n-1]-v[n/2]);        // how much there is between a good choice and a middling one
    int best = 0, next = 0; float top = -1e9f;
    for (int i = 0; i < n; i++) {
        float v = o[i].worth+heat*(1.5f-skill)*spread*luck(m);
        if (v > top) top = v, best = i;
    }
    if (current >= 0) {
        m.doubt = m.doubt*(m.doubt < W.sure ? std::exp(m.doubted_at-now) : 1.f)+std::max(0.f, o[best].worth-o[current].worth)/(spread+1e-6f); m.doubted_at = now;
        if (m.doubt < W.sure) best = current;
    }
    if (best != current) m.doubt = 0;
    for (int i = 0; i < n; i++) if (i != best && (next == best || o[i].worth > o[next].worth)) next = i;
    m.nearly = o[next]; m.why = {o[0], NOBODY, 0, 0, 0}; return o[best];
}

static void without_it(Mind& m, const Self& s, const TeamPlan& team, Now& n, float now, Shout& shout) {
    const GamePlan& g = team.plan; const Ratings& r = s.rated; float since = now-m.turned_over_at, fresh = std::exp(-since/4);
    bool loose = m.holder == NOBODY && !m.sees.restart, mine = m.holder != NOBODY && m.holder < SIDE;
    // Nobody has it, and I'm the nearest of us: my mates can see that, and leave it to me, unless one has shouted for it.
    bool called = m.sees.calls != NOBODY && n.t_caller < n.t_me+1;
    if (loose && !called && n.t_me < n.t_mates) n.t_mates += LEFT_TO_ME*clamp((n.t_mates-n.t_me)/UNSURE, 0, 1);
    float p_without = loose ? likely(n.t_them-n.t_mates) : mine, p_with = loose ? likely(n.t_them-std::min(n.t_me, n.t_mates)) : mine;
    Imagined im; im.taste[0].waits = im.taste[1].waits = .1f+.2f*g.tempo;
    im.taste[0].loss = (2.2f-1.6f*g.risk)*(1+fresh*(.6f-1.2f*g.on_win));
    im.taste[1].loss = .4f+1.6f*g.press+(m.side_on_ball < 0 ? 2*g.on_loss*fresh : 0);      // what winning it there is worth to us
    im.worth_it[0] = p_without > .12f; im.worth_it[1] = p_without < .88f;
    int ours = mine ? m.holder : n.mate, theirs = m.holder >= SIDE ? m.holder : n.theirs;
    for (int h = 0; h < 2; h++) {
        auto spot = [&](int who, Point met) { if (loose) return met; float on = carries(AHEAD[h], .8f); return Point{clamp(n.x[who]+n.vx[who]*on, 0, LONG), clamp(n.y[who]+n.vy[who]*on, 0, WIDE)}; };
        if (im.worth_it[0]) im.at[0][h].imagine(moment(m, n, s.me, AHEAD[h], ours, spot(ours, n.his), loose ? n.t_mates : 0), im.taste[0]);
        if (im.worth_it[1]) im.at[1][h].imagine(moment(m, n, s.me, AHEAD[h], theirs, spot(theirs, n.him), loose ? n.t_them : 0), im.taste[1]);
    }
    Option o[48]; int k = 0, current = -1;
    float strict = g.strict*(.5f+r.teamwork)*(s.me ? 1.f : 2.5f), tired = (1.5f-r.work_rate)*(1+2*s.tired);
    auto weigh = [&](Kind kind, float x, float y, float pace, float gain) {
        float off = far(x, y, m.place_x, m.place_y), d = far(s.x, s.y, x, y);
        Option q{kind, NOBODY, x, y, pace, 0, gain, W.leaving*strict*off*off/(off*off+(s.me ? 144 : 30)), W.running*tired*d*pace*pace};
        q.worth = q.gain-q.price-q.effort; return q;
    };
    auto go = [&](float x, float y, float pace) { x = clamp(x, 1, 104); y = clamp(y, 1, 67); return weigh(Kind::go, x, y, pace, imagine(im, s, x, y, pace, p_without)); };
    if (m.started && !m.had_it && m.doing.kind == Kind::go) { current = k; o[k++] = go(m.doing.x, m.doing.y, m.doing.pace); }
    o[k++] = go(s.x+s.vx*.4f, s.y+s.vy*.4f, .5f);
    o[k++] = go(m.place_x, m.place_y, .8f);
    float turn = chance(m)*.785f;
    for (float away : {5.f, 15.f}) for (int a = 0; a < 8; a++) {
        float w = turn+a*.7854f+away; o[k++] = go(s.x+away*std::cos(w), s.y+away*std::sin(w), away < 10 ? .4f : .8f);
    }
    if (!m.sees.restart && m.sees.in_hands == NOBODY) {
        if (loose) {        // go and get it
            if (n.t_me < 8) {
                Imagined go_in = im; go_in.worth_it[0] = p_with > .05f; go_in.worth_it[1] = p_with < .95f;
                for (int h = 0; h < 2; h++) {
                    go_in.at[0][h].imagine(n.t_me < n.t_mates ? moment(m, n, s.me, AHEAD[h], s.me, n.mine, n.t_me) : moment(m, n, s.me, AHEAD[h], ours, n.his, n.t_mates), im.taste[0]);
                    if (!im.worth_it[1]) go_in.at[1][h].imagine(moment(m, n, s.me, AHEAD[h], theirs, n.him, n.t_them), im.taste[1]);
                }
                float q = imagine(go_in, s, n.mine.x, n.mine.y, 1, p_with); if (m.doing.kind == Kind::win) current = k;
                o[k++] = weigh(Kind::win, n.mine.x, n.mine.y, 1, q);
            }
        } else if (m.holder >= SIDE) {
            float bx = m.sees.ball_x, by = m.sees.ball_y, hx = n.x[m.holder], hy = n.y[m.holder], gone = far(bx, by, hx, hy);
            float to_goal = std::max(1.f, far(hx, hy, 0, MIDDLE));
            o[k++] = go(hx-hx/to_goal*2, hy+(MIDDLE-hy)/to_goal*2, 1);      // in his way
            o[k++] = go(hx+n.vx[m.holder]*.4f, hy+n.vy[m.holder]*.4f, 1);
            float mine = soon(s.x, s.y, s.vx, s.vy, bx, by, s.legs.top, s.legs.accel), again = .12f+.28f*gone;     // before he touches it again
            if (mine < 1.2f) {
                float win = W.duel*likely(again-mine), other = 0;       // and is a mate on him already?
                for (int i = 1; i < SIDE; i++) if (i != s.me && m.sees.playing[i]) other = std::max(other, likely(again-soon(n.x[i], n.y[i], n.vx[i], n.vy[i], bx, by, ORDINARY.top, ORDINARY.accel)));
                win *= 1-W.duel*other;
                Moment beaten = im.at[1][0], won; beaten.move(SIDE+s.me, beaten.s.ball_x-1.5f, beaten.s.ball_y, 0, 0);
                won.imagine(moment(m, n, s.me, .3f, s.me, {bx, by}), im.taste[0]);
                if (m.doing.kind == Kind::win) current = k;
                o[k++] = weigh(Kind::win, bx, by, 1, win*won.worth()*im.taste[1].loss-(1-win)*beaten.worth()); o[k-1].pace = win;
            }
        }
    }
    bool attacking = m.side_on_ball > 0; Option best = choose(m, o, k, attacking ? r.off_the_ball : r.positioning, .12f, current, now);
    if (best.kind == Kind::go) for (float pace : {.35f, 1.f}) { Option q = go(best.x, best.y, pace); if (q.worth > best.worth) best = q; }     // stroll or sprint?
    if (attacking && best.kind == Kind::go) imagine(im, s, best.x, best.y, best.pace, p_without, &m.why);
    shout.mine = best.kind == Kind::win && loose;
    if (!(m.started && best.kind == m.doing.kind && far(best.x, best.y, m.doing.x, m.doing.y) < .5f)) m.chosen_at = now;
    m.doing = best;
}

static void with_it(Mind& m, const Self& s, const TeamPlan& team, Now& n, float now) {
    const GamePlan& g = team.plan; const Ratings& r = s.rated; float fresh = std::exp(-(now-m.turned_over_at)/4), later = .02f+.16f*g.tempo;
    const Taste taste{(2.f-1.4f*g.directness)*(1+fresh*(.6f-1.2f*g.on_win)), 0}; float bx = m.sees.ball_x, by = m.sees.ball_y;
    Moment a, b; a.imagine(moment(m, n, s.me, .15f, s.me, {bx, by}), taste, r.passing); bool still = m.sees.restart || a.s.safe;
    float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS], hurry = a.hurried(); a.weigh(chance, good, harm);
    Option o[64]; int k = 0;
    auto add = [&](Kind kind, int who, float x, float y, float likely, float gain) { o[k++] = {kind, int8_t(who), x, y, likely, gain, gain, 0, 0}; };
    auto then = [&](float takes, int who, float x, float y, float vx, float vy) {     // how it looks once that has come off
        Scene c = moment(m, n, s.me, takes, who, {x, y}); c.safe = false; c.vx[who] = vx; c.vy[who] = vy; b.imagine(c, taste); return b.worth()*std::exp(-later*takes);
    };
    for (int w = 0; w < Moment::CARRY; w++) if (a.on[w] && chance[w] > .08f) {
        int j = w/Moment::EACH; add(a.loft[w] > 0 ? Kind::cross : Kind::pass, j, a.tx[w], a.ty[w], chance[w], chance[w]*then(a.takes[w], j, a.tx[w], a.ty[w], a.s.vx[j]*.5f, a.s.vy[j]*.5f)-(1-chance[w])*harm[w]);
    }
    if (!still) {
        for (int w = 0; w < 17; w++) {                      // run with it, or (16) stand and keep it
            float away = w == 16 ? 0 : w%2 ? 9 : 4, c = std::cos(w/2*.7854f), d = std::sin(w/2*.7854f), tx = bx+away*c, ty = by+away*d; if (tx < 1 || tx > 104 || ty < 1 || ty > 67) continue;
            float takes = away > 0 ? soon(s.x, s.y, s.vx, s.vy, tx, ty, s.legs.top*(.72f+.2f*r.dribbling), s.legs.accel)+.15f : .7f, free = 1;
            for (int i = SIDE; i < ALL; i++) { float worst = 0; for (float f : {.5f, 1.f})
                worst = std::max(worst, likely(takes*f-NOTICE-soon(a.s.x[i], a.s.y[i], a.s.vx[i], a.s.vy[i], bx+(tx-bx)*f, by+(ty-by)*f, ORDINARY.top, ORDINARY.accel))); free *= 1-W.duel*worst; }
            float v = then(takes, s.me, tx, ty, away > 0 ? 5*c : 0, away > 0 ? 5*d : 0); add(Kind::carry, s.me, tx, ty, free, free*v-(1-free)*harm[Moment::HERE]);
        }
    }
    float aim, score = shot(a.s, bx, by, r.finishing, hurry, &aim);
    if (score > .015f && !(still && bx < 70)) add(Kind::shoot, NOBODY, LONG, aim, score, score-(1-score)*taste.loss*.006f);
    if (!k) add(Kind::cross, NOBODY, clamp(bx+40, 0, 100), by < MIDDLE ? 6 : 62, 0, 0);       // nothing on: get rid of it
    int current = -1; float near = 4;                       // what he already had in mind
    if (m.had_it) for (int i = 0; i < k; i++) if (o[i].kind == m.doing.kind && o[i].who == m.doing.who) { float d = far(o[i].x, o[i].y, m.doing.x, m.doing.y); if (d < near) near = d, current = i; }
    Option best = choose(m, o, k, r.decision, .22f, current, now); if (current < 0 || best.kind != m.doing.kind || best.who != m.doing.who) m.chosen_at = now;
    m.doing = best;
}

bool think(Mind& m, const Self& s, const TeamPlan& team, float now, Shout& shout) {
    shout = {}; Picture& p = m.sees; carry_ball(p, now, s.rated.anticipation); Now n; place_everyone(m, s, team, now, n);
    int holder = NOBODY; float near = 1.4f;
    if (p.in_hands != NOBODY) holder = p.in_hands; else if (p.restart) holder = p.taker;
    else if (p.ball_z < 1.4f) for (int i = 0; i < ALL; i++) if (p.playing[i] && i != s.me) { float d = far(n.x[i], n.y[i], p.ball_x, p.ball_y); if (d < near && std::hypot(p.ball_vx-n.vx[i], p.ball_vy-n.vy[i]) < 3.5f) near = d, holder = i; }
    if (s.can_touch) holder = s.me;
    int side = holder == NOBODY ? m.side_on_ball : holder < SIDE ? 1 : -1;
    bool news = !m.started || holder != m.holder && (holder == s.me || m.holder == s.me || side != m.side_on_ball) || p.ball_new;
    if (holder != NOBODY) m.last = holder;
    if (side != m.side_on_ball) { m.side_on_ball = side; m.turned_over_at = now; }
    if (p.ball_new || holder != NOBODY) p.calls = NOBODY;       // that shout was for another ball
    m.holder = holder; p.ball_new = false;
    if (!news && now < m.think_at) return false;
    if (news) m.doubt = W.sure;                               // something happened: he looks at it afresh
    race(m, s, n);
    if (holder == NOBODY && m.side_on_ball == 0) m.side_on_ball = std::min(n.t_me, n.t_mates) < n.t_them ? 1 : -1;
    belongs(m, s, team, n, now);
    if (holder == s.me) with_it(m, s, team, n, now); else without_it(m, s, team, n, now, shout);
    m.started = true; m.had_it = holder == s.me;
    m.think_at = now+(holder == s.me ? .25f : .35f+(far(s.x, s.y, p.ball_x, p.ball_y) > 35 ? .25f : 0))+.2f*chance(m);
    return true;
}

// He keeps his eyes on the ball and, when he can spare them, looks where his picture is oldest: .44 looks a second on
// average (Premier League, Jordet et al. 2020).
void watch(Mind& m, const Self& s, float now) {
    if (now < m.look_until) return;
    m.look_x = m.sees.ball_x; m.look_y = m.sees.ball_y;
    if (now < m.scan_at || s.can_touch) return;
    float most = 0;
    for (int i = 0; i < ALL; i++) {
        if (i == s.me || !m.sees.playing[i]) continue;
        const Seen& w = m.sees.who[i]; float old = (now-w.at)/(1+far(s.x, s.y, w.x, w.y)/20);
        if (old > most) most = old, m.look_x = w.x, m.look_y = w.y;
    }
    m.look_until = now+.4f; m.scan_at = now+.4f+3.7f*chance(m);
}
}
