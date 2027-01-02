// Deciding. He imagines each thing he could do, what others would do about it, and how good that moment is for his side.
// There are no modes: attacking, defending, pressing and countering are what the best choice happens to be.
#include "sight.hpp"
#include "worth.hpp"
#include <algorithm>
#include <optional>
#include <functional>
#include <limits>

namespace mind {
constexpr float AHEAD[2] = {.9f, 1.6f};     // s: the two moments he imagines. No further than a man usually keeps the ball (1.6 s in our seven real matches; 1.2 s under control in 60 others, Link & Hoernig 2017, 10.1371/journal.pone.0179953): at 2.4 s it had mostly gone, so closing a man down never looked worth the run
constexpr float SOON = 1.5f;                 // s: how far ahead he puts himself for (estimate: about as long as moving 5 m takes)
constexpr float KEEPS_IT = 1.8f;             // s: how long a man keeps the ball. Measured in real matches: .61 still have it after 1 s, .25 after 2.4 s (practice/real.py)
constexpr float GUARDS = 10;                // m: about how far apart men stand who share the space between them (lines 10.2 m apart, Forcher et al. 2023)
constexpr float REACHES = 3.5f;              // m: how wrong the passer can be about where a mate is and he still gets to the ball (estimate)
// Goals an attack is worth on average, .011 a moment on the ball in seven real matches. A man's place is kept for the attacks still to come, and those are
// ordinary ones: how dangerous it is now is already in what he imagines, so it must not make leaving his place dearer.
constexpr float ORDINARY_ATTACK = .011f;
constexpr float BACK_AGAIN = .21f, SURE_BY = 7;     // share; s: how much likelier than usual a side that has just won it is to lose it again, and how long that takes to wear off: 6 s later .63 still have it, .79 once they have had it 12 s (14 real halves)
constexpr float URGENT = 3;                 // s for the pull to act to grow by e (estimate)
constexpr float SHIFTS = .28f, AT_MOST = .3f;     // m/s^2 and a share of the way: how far everyone without the ball moves towards where it is going, on top of carrying on. The same at 5 m and 40, on the ground and in the air: fitted on 16,000 men in four real matches; over 12,000 in the three kept aside he then has them .2 m too near on average, not .9 too far off
constexpr float GEARS[4] = {.17f, .35f, .6f, 1};      // a walk, a jog, a run, a sprint: 5, 12, 20 and 33 km/h for a middling man, the middle of each band football is measured in
// The chance that he is robbed: hardly ever unless somebody is on him already, and then only if that man can be on his way in time. Fitted to about 11,400 real runs of 4 and 9 m in four matches. In the three kept aside
// he is robbed on .034 of them and expects .044; when he only asked who could be there in time he expected .097, and so turned back.
constexpr float TACKLED = .39f, BY_HIM = .5f, STAYS_OFF = .46f, READY = .3f, GOES_IN = .25f;     // share; s
static float robbed(float now, float spare) { return TACKLED*likely(BY_HIM-now, STAYS_OFF)*likely(spare+READY, GOES_IN); }     // now: how soon somebody could be on him where he is. spare: how long before the ball the likeliest man could be somewhere on its way, s
constexpr float DROPS = .5f;                // m/s^2: and how far men in front of the ball drop off as it comes at them, up to the same share of the ground it would make on them. Fitted on 60,000 men in front of a real one running with it, in four matches; over 69,000 in the three kept aside he is 1.9 m out after 2.4 s, not 2.6, and it holds for a pass as well
// A man who sets off doesn't take his marker with him: only a part of the way, the less the further off that man is. Over 35,000 real moments, of what he adds to his way in 1.6 s the nearest opponent adds .32 from under 2 m,
// .26 from 2 to 4, .20 from 4 to 7 and .14 from 7 to 14, the same in the matches kept aside. Believing that he comes the whole way made every offer look useless, and mates stood still.
constexpr float FOLLOWS = .33f, LETS_GO = 12;     // share; m
// And a man with the ball who goes another way than he was heading doesn't leave the men around him where they were. They go this share of that way with him, the less the further off they are: about .5 from 1 m, .3 from 5, .1 from 14.
// Over 16,000 real moments of men running with it, fitted to four matches: in the three kept aside a man within 6 m of one who turns back is then 1.3 m out, not 1.6. Without it, turning back seemed to shake off whoever was on him: he pictured that man 3.5 m away, and he was 2.5.
constexpr float COMES_ALONG = .54f, FROM = 8.5f;     // share; m
constexpr float COMES = 2;                  // m/s: how much faster the nearest man may come than he is coming now (estimate)
// A man with the ball doesn't carry on as he is: with nobody in front of him he comes on. How much further towards the goal he gets than he was heading, by the square of the time, over 6,154 moments of
// seven real matches: .4 m in .8 s, 1.1 in 1.4, 3 in 2.4, at any speed, and nothing with somebody in front. Fitted to four; on the other three it takes a fifth off how far out he is. Not near the goal, where he looks for a shot.
constexpr float COMES_ON = .55f;            // m/s^2
constexpr float AHEAD_OF_HIM = 1;            // m: how far in front of him the ball is when he runs with it
constexpr float LEFT_BEHIND = 4;             // m: how far a man who has gone past gets while the one he beat stops and turns (estimate: over half a second lost, at 20 to 25 km/h). He is no longer pressing anybody
constexpr float NEAR = 12;                  // m: how far off someone can be and still have a part in what happens next (estimate: about 2 s of running)
constexpr float PASSES = 25;                // m: the same for a man with the ball, whose reach is a pass (estimate: most are under 25 m)
constexpr float HANGS = 3;                  // how much a man counts if everything hangs on him, beside 1 for one who is right by the ball (estimate)
constexpr float OUT_OF_PLAY = 1;             // s: a ball that runs out counts as reached by the side it goes to that long after (estimate)
constexpr float TOUCHES = .14f;             // s until a man with the ball touches it again, on average: his touches are .3 to .55 s apart, and you come upon him somewhere in between. Fitted to 40,000 moments on this pitch (the real engine will have its own); taking it for a whole step had defenders judge .62 and win .32
constexpr float SWING = .2f;                // s for a foot to go in
constexpr float LEFT_TO_ME = 1.2f;          // s it takes to see that a ball meant for someone else won't be met (estimate)

// One epoch per look, not per random call. Namespaces keep the lapse, search,
// timing and different imagined choices independent of how many options are on.
enum class Draw : uint32_t { lapse, search, cadence, movement, possession, reception };
static float chance(const Mind& m, Draw purpose, uint32_t slot = 0) {
    uint32_t h = m.seed*2654435761u ^ m.choices*2246822519u ^ (uint32_t(purpose)*256+slot)*3266489917u; h ^= h >> 15; h *= 3266489917u; h ^= h >> 13; h *= 668265263u; h ^= h >> 16;
    return (h & 0xffffff)/16777216.f;
}
static float luck(const Mind& m, Draw purpose, uint32_t slot) { return -std::log(-std::log(clamp(chance(m, purpose, slot), 1e-6f, 1-1e-6f))); }

// A second description of the same executable action is not a second choice.
// Keep the lowest semantic slot (not the most flattering evaluation). Exact
// equality only: different destinations, recipients, kicks or running gears are real alternatives.
static int offer(Option* o, uint32_t* slots, int& n, Option q, uint32_t slot) {
    for (int i = 0; i < n; i++) if (o[i].kind == q.kind && o[i].who == q.who && o[i].x == q.x && o[i].y == q.y && (q.kind != Kind::go || o[i].pace == q.pace)) {
        if (slot < slots[i]) { o[i] = q; slots[i] = slot; return i; }
        return -1;
    }
    slots[n] = slot; o[n] = q; return n++;
}

void begin(Mind& m, uint32_t seed) { m = Mind{}; m.seed = seed; m.holder = m.last = NOBODY; m.turned_over_at = -99; m.look_until = -1; m.looks_at = ALL; for (float& f : m.matters) f = 1; for (float& f : m.sees.missed) f = -99; m.sees.calls = m.sees.in_hands = NOBODY; }

struct Now { float x[ALL], y[ALL], vx[ALL], vy[ALL], doubt[ALL], both[ALL], doubt_v[ALL]; float p_ours; int theirs; Point mine, his, him; float t_me, t_mates, t_them, t_caller; int mate; float first_me, first_mates, first_them, them_at_mine, them_at_his, me_at_him, mates_at_him, out, start; };     // x_at_y: how soon x could be where y meets it. where and when I, the first team-mate and the first opponent would meet it. first_: when each would be standing there, which for a ball in the air can be well before anyone can touch it. out: how fine a race he can call, s. start: what ours have over theirs because the ball was meant for them

// The chance he is near enough to where I think, for a ball played there.
static float is_there(float doubt) { return 1-std::exp(-REACHES*REACHES/(2*doubt)); }

// A keeper's familiar role is useful evidence when his observed position is uncertain.
// Learning matches: 8,636 held-ball samples per role, per-axis MSE 7.74 m²
// defending and 21.33 m² in possession; the latter keeper offers passing support.
static void keeper_memory(Seen& w, const Mind& m, int i, float now) {
    const Picture& p = m.sees;
    if (!m.side_on_ball || p.in_hands == i || (p.restart && p.taker == i)) return;
    const bool ours = (i == 0) == (m.side_on_ball > 0);
    Point k = keeps_goal(i ? LONG-p.ball_x : p.ball_x, p.ball_y, ours);
    if (i) k.x = LONG-k.x;
    // A poorly located ball is also a poor reference for the keeper. The
    // role prior is fused into this temporary estimate, not written into
    // visual memory on every decision as though repeatedly observed.
    float variance = (ours ? 21.33f : 7.74f)+ball_doubt(p, now);
    const float reach = ORDINARY.top*std::max(0.f, now-p.clear[i])+std::sqrt(w.doubt);
    if (reach <= 0) return;
    variance = std::max(variance, w.doubt*(far(w.x,w.y,k.x,k.y)/reach-1));
    take_place(w,k.x,k.y,variance);
}

// Where he thinks everyone is this instant, and how sure he is. Of a mate he also knows where he belongs, if he knows the system, and leans on that the more the less he has seen of him.
// How much of that he uses is his teamwork: a man who plays for himself has seen the same, but doesn't think of what his mates' jobs are. From 75 up he uses all there is to know. Of real men out of sight for 3 s,
// their jobs tell where they are 1.6 s on up to 1.4 m better than the way they were going; of a man in plain sight, nothing (docs/TESTING_STANDARD.md, "What teamwork does").
static void place_everyone(const Mind& m, const Self& s, const TeamPlan& team, float now, Now& n) {
    const Shape& shape = m.side_on_ball > 0 ? team.with : team.without;
    for (int i = 0; i < ALL; i++) {
        if (!m.sees.playing[i]) { n.x[i] = -999; n.y[i] = -999; n.vx[i] = n.vy[i] = n.both[i] = n.doubt_v[i] = 0; n.doubt[i] = 1; continue; }
        Seen w = m.sees.who[i]; const float age = std::max(0.f, now-w.at);
        drift(w, age, wanders(far(w.x, w.y, m.sees.ball_x, m.sees.ball_y)));
        if (i != s.me && i%SIDE == 0 && m.started) keeper_memory(w,m,i,now);
        n.x[i] = clamp(w.x, 0, LONG); n.y[i] = clamp(w.y, 0, WIDE); n.vx[i] = w.vx; n.vy[i] = w.vy; n.doubt[i] = w.doubt; n.both[i] = w.both; n.doubt_v[i] = w.doubt_v;
        if (i && i < SIDE && s.me && m.started) {
            float leans = s.knows*std::min(1.f, .25f+s.rated.teamwork)*n.doubt[i]/(n.doubt[i]+IN_PLACE*IN_PLACE), ox = shape.dx[i]-shape.dx[s.me], oy = shape.dy[i]-shape.dy[s.me];
            n.x[i] += leans*(clamp(m.place_x+ox, 0, LONG)-n.x[i]); n.y[i] += leans*(clamp(m.place_y+oy, 0, WIDE)-n.y[i]); n.doubt[i] *= 1-leans; n.both[i] *= 1-leans;
        }
    }
    n.x[s.me] = s.x; n.y[s.me] = s.y; n.vx[s.me] = s.vx; n.vy[s.me] = s.vy; n.doubt[s.me] = n.both[s.me] = n.doubt_v[s.me] = 0;
}
// How much each man's whereabouts count for what he may have to do next: those near the ball, near him, those he could bring in if it is his or may soon be, and without the ball whoever stands
// where goals come from and he could still get to. With the ball, with_it adds whoever his choice hangs on.
static void what_matters(Mind& m, const Self& s, const Now& n) {
    const bool ours = m.side_on_ball > 0; const float bx = m.sees.ball_x, by = m.sees.ball_y;
    // A ball he is going to meet matters as much as one at his feet, however far off it still is: where he runs hangs on it. By how far off it is now he had his eyes on it a third of the time while it came to him, and
    // missed balls that no opponent could have been first to (docs/TESTING_STANDARD.md, W1 to W8).
    const float near = m.holder == NOBODY && !m.sees.restart && n.first_me < 9 && n.first_me <= n.first_mates ? 0 : far(s.x, s.y, bx, by);      // 9: he can't
    const float mine = s.can_touch || m.holder == NOBODY && n.first_me <= std::min(n.first_mates, n.first_them) ? 1 : ours ? m.comes : 0;
    for (int i = 0; i < ALL; i++) {
        float d = far(n.x[i], n.y[i], s.x, s.y), reach = std::exp(-d/PASSES);
        m.matters[i] = i == s.me ? 0 : std::exp(-far(n.x[i], n.y[i], bx, by)/NEAR)+std::exp(-d/NEAR)+reach*(ours ? mine*(1+5*danger(n.x[i], n.y[i])) : mine+5*danger(LONG-n.x[i], WIDE-n.y[i]));
    }
    m.matters[ALL] = W.ball*(1+5*std::exp(-near/5));       // to play it, or take it off somebody, he needs it exactly
}
// The ball's way ahead as he expects it, worked out once for everybody he pictures running to it.
struct Path { float air, t[24]; Point at[24]; int n = 0; };
static Path path(const Picture& p, float anticipation) {
    Path w; w.air = lands_in(p); for (float t = w.air > .1f ? w.air : .1f; t < 6; t += t < 1 ? .1f : t < 2 ? .2f : .5f) { Point b = ball_ahead(p, t, anticipation); w.t[w.n] = t; w.at[w.n++] = b; if (b.x < 0 || b.x > LONG || b.y < 0 || b.y > WIDE) break; }
    return w;
}
// When and where somebody could meet the ball, as he expects it to run.
static float meets(const Picture& p, const Path& way, float x, float y, float vx, float vy, Legs legs, float anticipation, Point& at, float* first = nullptr, float notice = 0, bool keeper = false, float available = 0) {
    float was = 0, late = 0, least = 9; Point nearly = {p.ball_x, p.ball_y}; at = nearly;
    for (int i = 0; i < way.n; i++) {
        float t = way.t[i]; if (t < available) continue; Point b = way.at[i]; if (b.x < 0 || b.x > LONG || b.y < 0 || b.y > WIDE) { at = nearly; return std::min(8.f, t+OUT_OF_PLAY+least); }        // it runs out first, as far as he can tell: but if he would only just miss it he may be wrong about that
        const float drift = std::min(t, notice), answer = t-drift;
        float dx = b.x-x-vx*t, dy = b.y-y-vy*t, shift = notice ? float(contact_reach(clamp(answer/CONTACT_RISE, 0, 1), keeper && answer > 0))+.4f*legs.accel*answer*answer : REACH+.4f*legs.accel*t*t;
        // The same swept closest approach used by physical contact: a fast
        // ball can brush a body between samples even before a leg can extend.
        if (notice && answer < CONTACT_RISE) {
            const float prev = std::max(available, i ? way.t[i-1] : 0.f);
            const Point q = ball_ahead(p,prev,anticipation);
            const float px=q.x-x-vx*prev, py=q.y-y-vy*prev, ux=dx-px, uy=dy-py, d2=ux*ux+uy*uy;
            const float f = d2 > 0 ? clamp(-(px*ux+py*uy)/d2,0,1) : 0, u=prev+(t-prev)*f, able=std::max(0.f,u-notice);
            const float reach=float(contact_reach(clamp(able/CONTACT_RISE,0,1),keeper && able > 0))+.4f*legs.accel*able*able;
            if ((px+ux*f)*(px+ux*f)+(py+uy*f)*(py+uy*f)<reach*reach) { at=ball_ahead(p,u,anticipation);return u; }
        }
        float by = notice ? soon(x+vx*drift,y+vy*drift,vx,vy,b.x,b.y,legs.top,legs.accel)-answer : soon(x,y,vx,vy,b.x,b.y,legs.top,legs.accel)-t;
        if (first && t == way.air && by < 0) *first = t+by;
        if (t < 1.1f && dx*dx+dy*dy < shift*shift) { at = b; return t; }
        // A hypothetical, not-yet-released kick cannot use full leg reach
        // before a player has noticed it and extended. A body can still be hit.
        if (notice && answer < CONTACT_RISE) { was = 0; continue; }
        if (by <= 0) { if (was > 0) { t = was+(t-was)*late/(late-by); b = ball_ahead(p, t, anticipation); } at = b; return t; }
        was = t; late = by; if (by < least) least = by, nearly = b;
    }
    return 9;
}
Point chase(const Mind& m, const Self& s, float now) {
    Picture p = m.sees; carry_ball(p, now, s.rated.anticipation); Point at;
    if (m.holder == NOBODY) {
        // The first spot he could just reach is one he misses if he is a moment late. He goes where he is surest to have it: there in good time, and before any of them.
        // Of 2,443 real passes along the ground that came off, half were taken .35 s or more after he could first have been on their line; going for the first spot, ours took them after .07.
        const Path way = path(p, s.rated.anticipation); float top = 0, first = 99; if (meets(p, way, s.x, s.y, s.vx, s.vy, s.legs, s.rated.anticipation, at) > 6) return at;
        float is[24] = {}; int best = -1;
        for (int i = 0; i < way.n; i++) {
            const Point b = way.at[i]; const float t = way.t[i], me = soon(s.x, s.y, s.vx, s.vy, b.x, b.y, s.legs.top, s.legs.accel), out = out_by(t, way.air > .1f ? GOES*t*t*t : 0); if (b.x < 0 || b.x > LONG || b.y < 0 || b.y > WIDE) break;
            for (int j = SIDE; j < ALL; j++) if (p.playing[j]) { const Seen& w = p.who[j]; const float on = carries(now-w.at); first = std::min(first, std::max(t, soon(w.x+w.vx*on, w.y+w.vy*on, w.vx, w.vy, b.x, b.y, ORDINARY.top, ORDINARY.accel))); }
            const float sure = likely(t-me, out)/likely(t, out)*likely(first-std::max(t, me), out); is[i] = sure; if (sure > top) top = sure, at = b, best = i;          // it hasn't gone past there yet: once he stands there he can't be late, and need not back off for more time
        }
        // The spots he weighs are up to 1.4 m apart. The surest lies between them: without this his aim jumped from one to the next at every step, and he set off at half the pace his legs have.
        if (best > 0 && best < way.n-1) { const float a = way.t[best]-way.t[best-1], c = way.t[best+1]-way.t[best], l = (top-is[best-1])/a, r = (top-is[best+1])/c; if (l+r > 0) at = ball_ahead(p, way.t[best]+.5f*(l*c-r*a)/(l+r), s.rated.anticipation); }
        return at;
    }
    return ball_ahead(p, .1f, s.rated.anticipation);
}
// The chance that a foot of mine gets there before he touches it again, if I'm within reach in `mine` s.
static float steals(float x, float y, float bx, float by, float hx, float hy, float mine) {
    float dx = bx-x, dy = by-y, f = clamp(((hx-x)*dx+(hy-y)*dy)/(dx*dx+dy*dy+1e-3f), 0, 1), body = far(x+dx*f, y+dy*f, hx, hy), gone = far(bx, by, hx, hy);
    return likely(TOUCHES+.07f*gone-mine-SWING)*clamp((body-.2f)/.3f, 0, 1);       // the further he lets it run the longer he needs; his body in between keeps me off it
}
bool lunge(const Mind& m, const Self& s, float now) {
    if (m.holder < SIDE) return true; Picture p = m.sees; carry_ball(p, now, s.rated.anticipation); const Seen& w = m.sees.who[m.holder]; float on = carries(now-w.at);
    return steals(s.x, s.y, p.ball_x, p.ball_y, w.x+w.vx*on, w.y+w.vy*on, 0) >= m.needs;
}
// How far ahead of theirs ours is, s. The loser is as far behind as he'd be late where the winner meets it, not where he could catch it himself in the end: a man half a second short of a ball that
// then runs away from him lost it by half a second, and if either of them has misjudged it he has it.
static float leads(float ours, float theirs, float them_there, float us_there) { return ours < theirs ? std::max(0.f, std::min(theirs, them_there)-ours) : -std::max(0.f, std::min(ours, us_there)-theirs); }
static float ours_leads(const Now& n, bool with_me) {
    return with_me && n.first_me < n.first_mates ? leads(n.first_me, n.first_them, n.them_at_mine, std::min(n.me_at_him, n.mates_at_him)) : leads(n.first_mates, n.first_them, n.them_at_his, with_me ? std::min(n.me_at_him, n.mates_at_him) : n.mates_at_him);
}
// Who gets to the ball first, as far as he can tell.
static void race(Mind& m, const Self& s, Now& n, float now, bool new_ball) {
    const Point ball{m.sees.ball_x, m.sees.ball_y}; n.t_me = n.t_mates = n.t_them = n.t_caller = 9; n.mate = s.me ? 0 : 1; n.theirs = SIDE; n.mine = n.his = n.him = ball; n.first_me = n.first_mates = n.first_them = 9; float near[2] = {99, 99};
    bool passed = m.holder == NOBODY && std::hypot(m.sees.ball_vx, m.sees.ball_vy) > 4;     // whoever kicked it didn't mean it for himself
    const Path way = path(m.sees, s.rated.anticipation);
    if (new_ball || m.holder != NOBODY || m.sees.restart) for (auto& prior : m.collecting) prior = {};
    for (int i = 0; i < ALL; i++) {
        if (!m.sees.playing[i] || i < SIDE && i != s.me && m.beyond[i] > .5f) continue;        // a mate who may well not touch it isn't one to leave it to
        const float left = passed && i == m.last ? LEFT_TO_ME : 0; Point at; float there = 99, got = meets(m.sees, way, n.x[i], n.y[i], n.vx[i], n.vy[i], i == s.me ? s.legs : ORDINARY, s.rated.anticipation, at, &there)+left, first = std::min(there+left, got), d = far(n.x[i], n.y[i], ball.x, ball.y);
        if (i == s.me) { n.t_me = got; n.first_me = first; n.mine = at; continue; }
        if (m.holder == NOBODY && !m.sees.restart) {
            // Physical arrival is possible, not a guarantee of collection.
            // Seeing the ball still unclaimed contradicts the previous
            // expectation, even when the collector is outside clear vision. Use the existing race uncertainty.
            auto& prior = m.collecting[i];
            if (i == m.sees.calls && i != m.collector_call) prior = {now+got, got, m.sees.clear[i], m.sees.ball_seen, 0};
            else if (prior.due && m.sees.ball_seen > prior.ball_seen) {
                const float observed = m.sees.ball_seen;
                const float overdue = std::max(0.f, observed-prior.due);
                const float out = out_by(got, n.doubt[i]+m.sees.ball_doubt);
                // An earlier arrival estimate is evidence of recovery. A
                // later estimate after the old expected time is evidence of
                // delay; keep genuine movement uncertainty in that inference.
                const bool movement_seen = m.sees.clear[i] > prior.seen;
                if (movement_seen && now+got <= prior.due) prior.due = now+got, prior.delay = 0;
                else prior.delay = overdue*likely(movement_seen ? got-prior.remaining : 0, out);
                if (movement_seen) prior.remaining = got, prior.seen = m.sees.clear[i];
                prior.ball_seen = m.sees.ball_seen;
            }
            if (prior.delay > 0) {
                // A delayed response changes where as well as when he can
                // reach a moving ball; keep the physical race above distinct.
                there = 99;
                got = meets(m.sees, way, n.x[i], n.y[i], n.vx[i], n.vy[i], ORDINARY,
                            s.rated.anticipation, at, &there, prior.delay, i % SIDE == 0)+left;
                first = std::min(there+left, got);
            }
        }
        if (i == m.sees.calls) n.t_caller = first;
        bool them = i >= SIDE; float& t = them ? n.first_them : n.first_mates;
        if (first < t || (first == t && d < near[them])) { t = first; (them ? n.t_them : n.t_mates) = got; near[them] = d; (them ? n.theirs : n.mate) = i; (them ? n.him : n.his) = at; }
    }
    if (m.holder == NOBODY && !m.sees.restart) {
        // Only someone we actually expected to collect is owed a prediction,
        // not every player who could theoretically reach the same ball.
        for (int i : {n.mate, n.theirs}) {
            const float t = i < SIDE ? n.t_mates : n.t_them;
            auto& prior = m.collecting[i];
            if (!prior.due && t < 9) prior = {now+t, t, m.sees.clear[i], m.sees.ball_seen, 0};
        }
    }
    m.collector_call = m.sees.calls;
    const float when = std::min({n.t_me, n.t_mates, n.t_them, 3.f}); n.out = out_by(when, lands_in(m.sees) > .1f ? GOES*when*when*when : 0); n.start = passed ? m.last < SIDE ? NOTICE : -NOTICE : 0;
    n.them_at_mine = n.them_at_his = n.me_at_him = n.mates_at_him = 99; if (m.holder != NOBODY) return;
    float at_his = 0, at_him = 0;       // a ball that has run out is met a while after it crossed the line
    if (m.last != NOBODY) for (float t = .2f; t < 6; t += .2f) {                  // let it run out and it belongs to whoever didn't touch it last
        Point b = ball_ahead(m.sees, t, s.rated.anticipation); if (b.x > 0 && b.x < LONG && b.y > 0 && b.y < WIDE) continue;
        const bool us = m.last >= SIDE; if (t+OUT_OF_PLAY < (us ? n.t_mates : n.t_them)) (us ? n.t_mates : n.t_them) = (us ? n.first_mates : n.first_them) = t+OUT_OF_PLAY, (us ? at_his : at_him) = OUT_OF_PLAY, (us ? n.his : n.him) = Point{clamp(b.x, 0, LONG), clamp(b.y, 0, WIDE)}; break;
    }
    auto there = [&](int i, Point at, float met) {
        if (!m.sees.playing[i] || passed && i == m.last) return 99.f;
        const Legs& legs = i == s.me ? s.legs : ORDINARY;
        const float direct = soon(n.x[i], n.y[i], n.vx[i], n.vy[i], at.x, at.y, legs.top, legs.accel);
        // The loser can respond to the new holder without still waiting for
        // his old expected collection. Before that event use the same
        // observed/coasting response delay as for his arrival at the ball.
        const float delay = i == s.me ? 0 : std::min(m.collecting[i].delay, met);
        if (delay <= 0 || direct == 0) return direct;
        return delay+soon(n.x[i]+n.vx[i]*delay, n.y[i]+n.vy[i]*delay,
                          n.vx[i], n.vy[i], at.x, at.y, legs.top, legs.accel);
    };
    for (int i = SIDE; i < ALL; i++) { if (n.first_me < n.first_them) n.them_at_mine = std::min(n.them_at_mine, there(i, n.mine, n.t_me)); if (n.first_mates < n.first_them) n.them_at_his = std::min(n.them_at_his, there(i, n.his, n.t_mates)+at_his); }
    if (n.first_them <= std::max(n.first_me, n.first_mates)) for (int i = 0; i < SIDE; i++) { float& t = i == s.me ? n.me_at_him : n.mates_at_him; t = std::min(t, there(i, n.him, n.t_them)+at_him); }
}

// The existing movement-option integrator: gain ground with the legs, not by
// assuming the destination is already reached.
static inline void run_on(float dt, const Legs& legs, float top, float& speed, float& distance) {
    const float fast = std::max(0.f, speed)/legs.top, then = speed < top ? std::min(top, speed+legs.accel*(1-fast*fast)*dt) : top;
    distance += .5f*(speed+then)*dt; speed = then;
}

// The scene's place error carries existing speed error and its covariance with place forward
// (Var(X+cV)); strays_by is still the measured movement error from a known starting state.
// The moment t from now, seen from the side with the ball, if `who` has it at `at`. Everyone carries on, except that the first to the ball goes to it, the nearest without it closes him down,
// and the rest of that side shift towards where it is going, the further the longer it takes. So nobody does a job already being done.
static Scene moment(const Mind& m, const Now& n, int me, float ahead, int who, Point at, float met = 0) {
    Scene s; int closer = NOBODY; float t = std::max(ahead, met); s.late = t-ahead; s.since = t; float on = carries(t), fade = std::exp(-t/KEEPS), blur = strays_by(t);
    for (int i = 0; i < ALL; i++) { s.x[i] = n.x[i]+n.vx[i]*on; s.y[i] = clamp(n.y[i]+n.vy[i]*on, 0, WIDE); s.vx[i] = n.vx[i]*fade; s.vy[i] = n.vy[i]*fade; s.unsure[i] = n.doubt[i]+2*on*n.both[i]+on*on*n.doubt_v[i]+blur; if (s.x[i] > -50) s.x[i] = clamp(s.x[i], 0, LONG); }
    s.stays = std::exp(-(t-met)/KEEPS_IT); s.holder = who; s.safe = m.sees.in_hands != NOBODY || m.sees.restart; s.x[who] = s.ball_x = at.x; s.y[who] = s.ball_y = at.y;
    int keeper = who < SIDE ? SIDE : 0;
    if (keeper != me && m.sees.playing[keeper]) {
        Point k = keeps_goal(keeper ? LONG-at.x : at.x, at.y, false);
        if (!s.safe) { // defending keeper: he may be recovering, not already there
            const float dx = (keeper ? LONG-k.x : k.x)-s.x[keeper], dy = k.y-s.y[keeper], d = std::hypot(dx, dy);
            if (d > 0) {
                const float ux = dx/d, uy = dy/d, v = n.vx[keeper]*ux+n.vy[keeper]*uy;
                float speed = v, runs = 0;
                for (int i = 0; i < 3; i++) run_on(t/3, ORDINARY, ORDINARY.top, speed, runs);
                // Coasting already counted his observed movement; add only reachable
                // progress toward the expected place. Keep the observed speed/blur.
                const float extra = clamp(runs-v*on, 0, d);
                s.x[keeper] += ux*extra; s.y[keeper] += uy*extra;
            }
        } else { s.x[keeper] = keeper ? LONG-k.x : k.x; s.y[keeper] = k.y; }
    }
    if (!s.safe) {
        int first = who < SIDE ? SIDE : 0; float near = 25; const float looks = std::min(t, 1.5f);     // whoever is heading there, not whoever is nearest now: in 2,700 real passes that names the man who is nearest at the end .77 of the time, not .66
        for (int i = first; i < first+SIDE; i++) if (i%SIDE) { float d = far(n.x[i]+n.vx[i]*looks, n.y[i]+n.vy[i]*looks, at.x, at.y); if (d < near) near = d, closer = i; }
        if (who == m.holder) closer = NOBODY;       // who has it already has them all set for him: they carry on, and hold off as they arrive. Over 7,370 real moments from .8 to 2.4 s that is nearer, at every one, than picturing somebody charging in
        if (closer != NOBODY) near = std::max(.1f, far(n.x[closer], n.y[closer], at.x, at.y));
        if (closer != NOBODY && closer != me && near > 1.5f) {
            const float now_comes = ((at.x-n.x[closer])*n.vx[closer]+(at.y-n.y[closer])*n.vy[closer])/near; float comes = clamp(now_comes+COMES, 1, 5.5f);       // about as fast as he is seen to be coming
            float runs = comes*std::max(0.f, t-.3f), f = std::min(near-1.5f, runs)/near; if (runs < near-1.5f && t > .3f) s.vx[closer] = (at.x-n.x[closer])/near*comes, s.vy[closer] = (at.y-n.y[closer])/near*comes;     // still coming
            s.x[closer] = n.x[closer]+(at.x-n.x[closer])*f; s.y[closer] = n.y[closer]+(at.y-n.y[closer])*f;
        }
    }
    // Men the ball goes past turn and run back: the further it leaves them behind, the harder. How much further back they are than they were heading, m, by the square of the time, over 1,600 good
    // passes forward in seven real matches: .3 for a man just beaten, .4 with 8 m to make up, .6 with 20, the same in the matches kept aside; about half that for a man who was the wrong side of it already.
    const int back = who < SIDE ? SIDE : 0; const float home = back ? 1 : -1;
    for (int i = back+1; i < back+SIDE; i++) if (i != me && s.x[i] > -50) {
        float past = home*(at.x-s.x[i]); if (past < -5) continue;
        float runs = clamp(past < 0 ? .3f+.06f*past : .3f+.015f*past, 0, .6f)*(home*(m.sees.ball_x-n.x[i]) > 2 ? .5f : 1), got = std::min(std::min(runs*t*t, past+3), 8*std::max(0.f, t-.5f));
        if (got > 0) s.x[i] = clamp(s.x[i]+home*got, 0, LONG), s.vx[i] = clamp(s.vx[i]+home*2*got/t, -8, 8);
    }
    if (!s.safe) for (int i = back+1; i < back+SIDE; i++) if (i != me && i != closer && s.x[i] > -50) {
        float dx = at.x-s.x[i], dy = at.y-s.y[i], d = std::sqrt(dx*dx+dy*dy)+1e-3f, got = std::min(SHIFTS*t*t, AT_MOST*d), v = got < AT_MOST*d ? 2*SHIFTS*t : 0; s.x[i] += dx/d*got; s.y[i] += dy/d*got; s.vx[i] = clamp(s.vx[i]+dx/d*v, -8, 8); s.vy[i] = clamp(s.vy[i]+dy/d*v, -8, 8);
    }
    if (!s.safe) for (int i = back+1; i < back+SIDE; i++) if (i != me && i != closer && home*(n.x[i]-m.sees.ball_x) > 0 && (who == m.holder || home*(s.x[i]-at.x) > 0)) {
        float makes = home*(at.x-m.sees.ball_x-s.x[i]+n.x[i]); if (makes <= 0) continue;
        float got = std::min(DROPS*t*t, AT_MOST*makes); s.x[i] = clamp(s.x[i]+home*got, 0, LONG); s.vx[i] = clamp(s.vx[i]+home*(got < AT_MOST*makes ? 2*DROPS*t : got/t), -8, 8);
    }
    if (!s.safe && who == m.holder && (at.x != m.sees.ball_x || at.y != m.sees.ball_y)) {        // with the ball still where it is he has gone nowhere yet
        const float ox = at.x-m.sees.ball_x-n.vx[who]*on, oy = at.y-m.sees.ball_y-n.vy[who]*on;
        for (int i = back+1; i < back+SIDE; i++) if (i != me && s.x[i] > -50) {
            const float along = COMES_ALONG*std::exp(-far(n.x[i], n.y[i], m.sees.ball_x, m.sees.ball_y)/FROM); s.x[i] = clamp(s.x[i]+ox*along, 0, LONG); s.y[i] = clamp(s.y[i]+oy*along, 0, WIDE);
            s.vx[i] = clamp(s.vx[i]+ox*along/t, -8, 8); s.vy[i] = clamp(s.vy[i]+oy*along/t, -8, 8);
        }
    }
    int with = who < SIDE ? 0 : SIDE;
    // A run is timed: a mate who is onside won't be past the line before the ball is. One who is past it already can't be back at once: he is no further past it than he is now. Of real men 1.5 to 3 m past it,
    // all still are .2 s later, .84 after 1 s and .51 after 2.4; of those up to 3 m short of it, .03 at most go past (seven matches). Believing that they were all back in time, he played it to men he had seen offside.
    const float line = last_line(s.x, at.x, with), line_now = last_line(n.x, m.sees.ball_x, with);
    for (int i = with; i < with+SIDE; i++) if (i != me && i != who && s.x[i] > -50) { float x = with ? LONG-s.x[i] : s.x[i], most = line+std::max(0.f, (with ? LONG-n.x[i] : n.x[i])-line_now); if (x > most) s.x[i] = with ? LONG-most : most; }
    if (who < SIDE) return s;
    Scene o = other_side(s); o.holder = s.holder-SIDE; o.safe = s.safe; return o;
}

// Where the shape says he belongs. He goes by the ball and the pitch alone: if his mates are late, being beside them is being late too, and each would take the others for proof
// that all is well. Real men do so: over 2 and 4 s they make for where the ball puts them, and where their mates are adds nothing, in each of seven matches (practice/RESULTS.md, tenth version).
// With the ball too: over 4 s they make up .28 of the way across to where the ball puts them and -.12 of the way to their place beside their mates, up the pitch .18 and .07.
static Point belongs(const Mind& m, const Self& s, const TeamPlan& team, const Now& n, bool ours) {
    const Shape& shape = ours ? team.with : team.without; const GamePlan& g = team.plan;
    // Where the middle of a real side settles, for where the ball is. Without it: .60 m up for each metre of the ball's, taken while the ball hardly moves (real.settles):
    // the average over every moment is of men still running back, and believing that made them late. With it: .57, taken the same way (.46 over every moment, which left them 3 to 6 m short of it in the other half). Across: .23 or .32 m. Seven Bundesliga matches (practice/real.py); the manager's dials move it.
    // He goes by where the ball is about to be: a real side keeps its distance from a moving ball without trailing behind it, so its men must see it coming.
    float bx = m.sees.ball_x, by = m.sees.ball_y; const float on = carries(SOON);
    if (m.holder != NOBODY && !m.sees.restart) bx += n.vx[m.holder]*on, by += n.vy[m.holder]*on;
    else if (m.holder == NOBODY) { Point b = ball_ahead(m.sees, std::min({SOON, n.t_me, n.t_mates, n.t_them}), s.rated.anticipation); bx = b.x; by = b.y; }
    if (s.me == 0) return keeps_goal(bx, by, ours);
    float middle = ours ? .57f*bx+28.8f+9*(g.risk-.5f) : .6f*bx+8+12*(g.height-.5f);
    const float across = MIDDLE+(by-MIDDLE)*(ours ? .23f : .32f);
    return {clamp(middle+shape.dx[s.me], 2, 103), clamp(across+shape.dy[s.me], 1, 67)};
}

// How well the team's places are looked after if he is at (x, y). A place is anyone's to fill: what counts is how far away the nearest
// man is, so a gap a mate has left pulls in whoever is beside it, and a man may go if someone has his place. Real sides are
// seen to do this: one makes up for another (reciprocal compensation, Araujo & Davids 2016).
// Without the ball their men have to be looked after the same way, by whoever is nearest: a place is guarded because of who could use it. In seven real matches a man away from the ball makes up .15 of the way to where the ball
// puts him in 3 s, and goes .44 of the way the attacker nearest to him goes, .25 if a mate is nearer to that man (.28 to .35 if he is further from our goal than the ball): 24,000 moments, 2.2 m out in the matches kept aside, 2.7 by the ball alone. Nobody is given a man.
constexpr float MINDS = 3, THREAT = .03f, BEHIND = 6;      // m he can be off a man and still be looking after him; what a man 30 m from our goal is a danger of; m
struct Places {
    float x[ALL], y[ALL], near[ALL], counts[ALL]; int n = SIDE;       // near: square of how far the closest team-mate will be. From SIDE on: their men, from 2 m goal side of them
    float unavoidable[SIDE]{};       // squared nominal gap when this role is beyond direct reach
    float mine_x, mine_y, kept;        // his own, and what is left open with him in it
    Places(const Mind& m, const Self& s, const TeamPlan& team, const Now& now, bool ours, Point mine, const Scene* scene = nullptr) : mine_x(mine.x), mine_y(mine.y) {
        const Shape& shape = ours ? team.with : team.without;
        float sum = 0;
        const float on = carries(1), men = W.men*(.25f+s.rated.marking);
        const float ball = scene && !ours ? far(LONG-scene->ball_x, WIDE-scene->ball_y, 0, MIDDLE)
                                          : far(m.sees.ball_x, m.sees.ball_y, 0, MIDDLE);
        // Conditional scenes share the same teammate positions as tactical value.
        // Defensive scenes face the other way; attacking ones already face goal.
        auto at = [&](int i) -> Point {
            if (!scene) return {now.x[i]+now.vx[i]*on, now.y[i]+now.vy[i]*on};
            if (ours) return {scene->x[i], scene->y[i]};
            int j = (i+SIDE)%ALL;
            return {LONG-scene->x[j], WIDE-scene->y[j]};
        };
        auto looked_after = [&](int p) {
            near[p] = 1e6f;
            for (int j = 1; j < SIDE; j++) if (j != s.me && m.sees.playing[j]) {
                Point mate = at(j);
                float dx = mate.x-x[p], dy = mate.y-y[p];
                near[p] = std::min(near[p], dx*dx+dy*dy);
            }
        };
        const int carrier = scene && !ours ? SIDE+scene->holder : m.holder;
        for (int p = 1; p < SIDE; p++) {
            x[p] = clamp(mine.x+shape.dx[p]-shape.dx[s.me], 2, 103); y[p] = clamp(mine.y+shape.dy[p]-shape.dy[s.me], 1, 67); looked_after(p);
            // A distant vacancy cannot pay for this move if even a direct
            // run would arrive after the event. Keep the full cost of leaving
            // a gap and the same competing teammate and marking forecasts.
            // A present-position comparison has no future run to predict.
            if (scene && !ours && scene->late > 0 && p != s.me &&
                soon(s.x, s.y, s.vx, s.vy, x[p], y[p], s.legs.top, s.legs.accel) > scene->since) {
                const float dx = mine.x-x[p], dy = mine.y-y[p];
                unavoidable[p] = std::min(near[p], dx*dx+dy*dy);
            }
            counts[p] = ours ? 1 : danger(LONG-x[p], WIDE-y[p]); sum += counts[p]*.1f;     // without the ball the places in front of goal count most
        }
        for (int p = 1; p < SIDE; p++) counts[p] /= sum;
        if (!ours) for (int i = SIDE+1; i < ALL; i++) if (i != carrier && m.sees.playing[i]) {
            const int p = n++; Point mark = at(i); x[p] = mark.x; y[p] = mark.y; const float d = far(x[p], y[p], 0, MIDDLE)+.1f, f = std::min(2.f, d)/d; x[p] -= x[p]*f; y[p] += (MIDDLE-y[p])*f; looked_after(p);
            counts[p] = men*danger(LONG-x[p], WIDE-y[p])/THREAT*likely(ball-d, BEHIND);       // further off than the ball it has to go back to him first
        }
        kept = s.me ? left_open(mine.x, mine.y) : 0;
    }
    float left_open(float mx, float my, const Point* sample = nullptr) const {
        float open = 0;
        for (int p = 1; p < n; p++) {
            const float dx = mx-x[p], dy = my-y[p], g = p < SIDE ? GUARDS : MINDS;
            float d = std::min(near[p], dx*dx+dy*dy);
            // Preserve whatever shared cover the ordinary sample already
            // earns. The continuation cannot improve an unreachable job.
            if (sample && p < SIDE && d < unavoidable[p]) {
                const float ax = sample->x-x[p], ay = sample->y-y[p];
                d = std::max(d, std::min(unavoidable[p], ax*ax+ay*ay));
            }
            open += counts[p]*(std::sqrt(1+d/(g*g))-1);
        }
        return open;
    }
    float costs(bool keeper, float px, float py, const Point* sample = nullptr) const {               // being there and not in his own place
        const float off = far(px, py, mine_x, mine_y); return keeper ? std::sqrt(1+off*off/30)-1 : (1-W.own)*(left_open(px, py, sample)-kept)+W.own*(std::sqrt(1+off*off/(GUARDS*GUARDS))-1);
    }
};

// Where he will have got to by those two moments if he sets off for (x, y).
struct Way {
    float x[2], y[2], v[2], ux, uy, d, speed;
    Way(const Self& s, float tx, float ty, float pace, float first = AHEAD[0], float second = AHEAD[1]) {
        const float top = speed = s.legs.top*pace; d = far(s.x, s.y, tx, ty); ux = d > .5f ? (tx-s.x)/d : 0; uy = d > .5f ? (ty-s.y)/d : 0;
        float v0 = s.vx*ux+s.vy*uy, on = 0, was = 0;       // his legs, as he feels them: first he has to stop going the other way, and the faster he goes the less he gains
        const float when[2] = {first, second};
        for (int h = 0; h < 2; h++) {
            for (const float dt = (when[h]-was)/3; was < when[h]-1e-3f; was += dt) run_on(dt, s.legs, top, v0, on);
            const float f = std::min(on, d); x[h] = s.x+ux*f; y[h] = s.y+uy*f; v[h] = on < d ? v0 : 0;
        }
    }
    Self state(const Self& s, int h, float elapsed) const {
        Self next = s;
        next.x = x[h]; next.y = y[h]; next.vx = ux*v[h]; next.vy = uy*v[h];
        // A terminal Way sample normally assumes he pulled up. When starting
        // a second conditional movement, keep momentum he cannot yet have lost.
        const float dx = next.vx-s.vx, dy = next.vy-s.vy, change = std::hypot(dx, dy);
        const float can = std::max(s.legs.accel, s.legs.brake)*elapsed;
        if (change > can) next.vx = s.vx+dx*can/change, next.vy = s.vy+dy*can/change;
        return next;
    }
    // Query the same feasible continuation at the conditional event clock,
    // not at the earlier sample time. An arrival forecast is still conditional.
    void at(const Self& s, int h, float t, float& px, float& py, float& pv) const {
        px=x[h]; py=y[h]; pv=v[h];
        if(t<=AHEAD[h]) return;
        int k=h;
        if (t>=AHEAD[1]) { k=1; px=x[k]; py=y[k]; pv=v[k]; }
        const float elapsed=t-AHEAD[k];
        if(elapsed<=0) return;
        float on=(px-s.x)*ux+(py-s.y)*uy;
        if(on>=d-1e-5f) return;
        for(int i=0;i<3;i++) run_on(elapsed/3,s.legs,speed,pv,on);
        if(on>=d) on=d,pv=0;
        px=s.x+ux*on; py=s.y+uy*on;
    }
};
// Way estimates a position along a run; soon also includes turning the
// current velocity. Bound any disagreement along the same proposed segment,
// using the existing arrival estimate and horizon, not a new tactical cutoff.
static Self reachable_pose(const Self& start, const Self& from, const Self& target, float by) {
    auto reachable = [&](const Self& q) { return soon(start.x,start.y,start.vx,start.vy,q.x,q.y,start.legs.top,start.legs.accel) <= by; };
    if (reachable(target)) return target;
    Self anchor = from;
    if (!reachable(anchor)) {
        // Standing exactly on the current spot need not be possible at speed.
        // Use the same coasting picture as moment when the anchor cannot hold.
        anchor = start;
        const float on = carries(by), fade = std::exp(-by/KEEPS);
        anchor.x = clamp(start.x+start.vx*on, 0, LONG); anchor.y = clamp(start.y+start.vy*on, 0, WIDE);
        anchor.vx *= fade; anchor.vy *= fade;
    }
    Self last = anchor;
    float lo = 0, hi = 1;
    // The previous approach (or ordinary coasting) is the fallback end.
    // Numerical bound: at most 1/256 of the proposed segment is unresolved.
    for (int i = 0; i < 8; i++) {
        const float f = .5f*(lo+hi);
        Self q = anchor;
        q.x += f*(target.x-anchor.x); q.y += f*(target.y-anchor.y);
        q.vx += f*(target.vx-anchor.vx); q.vy += f*(target.vy-anchor.vy);
        if (reachable(q)) lo = f, last = q; else hi = f;
    }
    return last;
}
struct Imagined { Moment at[2][2]; Taste taste[2]; bool worth_it[2]; };     // [0] we have it, [1] they do

// How the next moments look if he does this. held: how likely he is in front of their man with the ball by then. The man minding him comes some of the way.
static float imagine(Imagined& im, const Self& s, const Way& way, float p, Mind::Why* why = nullptr, float* held = nullptr,
                     Moment* successor = nullptr, float weight = 0, float* next_hold = nullptr) {
    float total = 0; Undo undo; if (held) held[0] = held[1] = 0;
    for (int h = 0; h < 2; h++) {
        float mx = way.x[h], my = way.y[h], ux = way.ux, uy = way.uy, mv = way.v[h], here = 0;
        auto attacking = [&](Moment& a, Mind::Why* explain) {
            float mx,my,mv; way.at(s,h,a.s.since,mx,my,mv);
            float was_x = a.s.x[s.me], was_y = a.s.y[s.me]; a.move(s.me, mx, my, ux*mv, uy*mv, &undo);
            const float left = explain && h ? a.worth() : 0; int minder = NOBODY; float near = 14;
            for (int i = SIDE+1; i < ALL; i++) { float q = far(a.s.x[i], a.s.y[i], was_x, was_y); if (q < near) near = q, minder = i; }
            if (minder != NOBODY && way.d > 2) {
                const float comes = W.follows*FOLLOWS*std::exp(-near/LETS_GO);
                a.move(minder, a.s.x[minder]+(mx-was_x)*comes, a.s.y[minder]+(my-was_y)*comes, a.s.vx[minder], a.s.vy[minder], &undo);
            }
            const float then = a.worth();
            if (explain && h) { explain->drew = minder; explain->followed = then; explain->alone = left; a.move(s.me, -999, 0, 0, 0, &undo); explain->mates = a.worth(); }
            a.put_back(undo);
            return then;
        };
        if (im.worth_it[0] && im.at[0][h].s.holder == s.me) here += p*im.at[0][h].worth();      // I'll have it
        else if (im.worth_it[0]) {
            float then = attacking(im.at[0][h], why);
            // A transfer is only a possibility. Replace a fraction of the late
            // attacking picture with it; the early view and all costs stay.
            if (h && successor && s.me) then += weight*(attacking(*successor, nullptr)-then);
            here += p*then;
        }
        if (im.worth_it[1]) {
            auto defending = [&](Moment& b, bool current) {
                float mx,my,mv; way.at(s,h,b.s.since,mx,my,mv);
                b.move(SIDE+s.me, LONG-mx, WIDE-my, -ux*mv, -uy*mv, &undo);
                const float value = b.worth();
                if (!current && next_hold) *next_hold = (1-p)*b.holds[s.me][Moment::HERE];
                if (current && held) held[h] = (1-p)*b.holds[s.me][Moment::HERE];
                b.put_back(undo); return value;
            };
            float then = defending(im.at[1][h], true);
            if (h && successor) then += weight*(defending(*successor, false)-then);
            here -= (1-p)*then;
        }
        total += .5f*here;
    }
    return total;
}

// Sample the reference search once. Optional extra alternatives can compete
// without changing the judgement uncertainty of the reference alternatives.
static float choice_spread(const Option* o, int n) {
    float v[64]; for (int i = 0; i < n; i++) v[i] = o[i].worth;
    std::sort(v, v+n);
    return .5f*(v[n-1]-v[n/2]);
}
// He doesn't drop what he is doing for something barely better: doubt builds up until it is worth changing, at once if it is
// clearly wrong, slowly if it is close, and not at all if it hardly matters. That is how people settle choices (drift diffusion).
static Option choose(Mind& m, Option* o, const uint32_t* slots, int n, float spread, Draw purpose, float skill, float heat, int current, float now, Notes* notes) {
    int best = 0, next = 0; float top = -1e9f, tie = -1e9f;
    for (int i = 0; i < n; i++) {
        float draw = luck(m, purpose, slots[i]), v = o[i].worth+heat*(1.5f-skill)*spread*draw;
        if (v > top || v == top && (draw > tie || draw == tie && slots[i] < slots[best])) top = v, tie = draw, best = i;
        if (notes) notes->options[i] = o[i], notes->felt[i] = v;
    }
    if (notes) notes->n = n, notes->doubt = notes->sure = 0;
    const int liked = best;
    if (current >= 0) {
        const float sure = W.sure*std::exp((m.chosen_at-now)/URGENT);        // the longer he has been at it, the less it takes: urgency (Cisek et al. 2009)
        m.doubt = m.doubt*(m.doubt < sure ? std::exp(m.doubted_at-now) : 1.f)+std::max(0.f, o[best].worth-o[current].worth)/(spread+1e-6f); m.doubted_at = now;
        if (notes) notes->doubt = m.doubt, notes->sure = sure;
        if (m.doubt < sure) best = current;
        else if (best == current) m.doubt = 0;    // he reconsidered and reaffirmed it; do not bank that permission for a later choice
    }
    if (best != current) m.doubt = 0;
    if (notes) notes->chosen = best, notes->kept = best != liked;
    for (int i = 0; i < n; i++) if (i != best && (next == best || (o[i].worth > o[next].worth || o[i].worth == o[next].worth && slots[i] < slots[next]))) next = i;
    m.nearly = o[next]; m.why = {o[0], NOBODY, 0, 0, 0}; return o[best];
}

// A moment he imagined, copied out. theirs: it is seen from the other end.
static void note(Notes& to, int h, float when, const Scene& scene, bool theirs) {
    const Scene s = theirs ? other_side(scene) : scene; to.when[h] = when; to.next_holder[h] = scene.holder < 0 ? NOBODY : scene.holder+(theirs ? SIDE : 0);
    for (int i = 0; i < ALL; i++) to.next_x[h][i] = s.x[i], to.next_y[h][i] = s.y[i];
}
static void note_press(Notes& to, const Moment& ours) { for (int i = 0; i < SIDE; i++) to.press[i] = 1-ours.near[i]; }
static void note_risks(Notes& to, const Moment& theirs) {
    float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS]; theirs.weigh(chance, good, harm);
    for (int w = 0; w < Moment::CARRY; w++) if (theirs.on[w] && chance[w]*good[w] > to.risk[w/Moment::EACH]) { int j = w/Moment::EACH; to.risk[j] = chance[w]*good[w]; to.risk_x[j] = LONG-theirs.tx[w]; to.risk_y[j] = WIDE-theirs.ty[w]; }
}
// The initial pass scene is already advanced through preparation. Route
// durations are relative to that scene; event_time restores the picture clock.
static void pass_scene(Moment& a, const Mind& m, const Now& n, int me, int holder, const Taste& taste, float passing = .75f, float rough = 0) {
    a.imagine(moment(m, n, me, Moment::PREPARE, holder, {m.sees.ball_x, m.sees.ball_y}, Moment::PREPARE), taste, passing, rough, 0);
}

static void without_it(Mind& m, const Self& s, const TeamPlan& team, Now& n, float now, Shout& shout, Notes* notes, bool explains) {
    const GamePlan& g = team.plan; const Ratings& r = s.rated; float since = now-m.turned_over_at, fresh = std::exp(-since/4);
    bool loose = m.holder == NOBODY && !m.sees.restart, mine = m.holder != NOBODY && m.holder < SIDE;
    // Nobody has it, and I'm the nearest of us: my mates can see that, and leave it to me, unless one has shouted for it.
    bool called = m.sees.calls != NOBODY && n.t_caller < n.first_me+1;
    const bool nearest = n.me_at_him <= n.mates_at_him;       // to the man of theirs it is going to, before the next line
    if (loose && !called && n.first_me < n.first_mates) { const float leaves = LEFT_TO_ME*clamp((n.first_mates-n.first_me)/UNSURE, 0, 1)*(1-m.beyond[s.me]); n.t_mates += leaves; n.first_mates += leaves; n.mates_at_him += leaves; }
    // Winning the race is worth nothing to a man who was offside when it was played: by the chance that he was, it is theirs.
    float p_without = loose ? likely(ours_leads(n, false)+n.start, n.out)*(1-m.beyond[n.mate]) : mine, p_with = loose ? likely(ours_leads(n, true)+n.start, n.out)*(1-m.beyond[n.first_me < n.first_mates ? s.me : n.mate]) : mine;
    Imagined im; im.taste[0].waits = im.taste[1].waits = .1f*g.tempo;
    im.taste[0].keeper_loss = mine && !s.me && !m.sees.restart && m.sees.in_hands == NOBODY;
    im.taste[0].loss = (1.7f-1.4f*g.risk)*(1+fresh*(.6f-1.2f*g.on_win));
    im.taste[1].loss = .4f+1.2f*g.press+(m.side_on_ball < 0 ? 2*g.on_loss*fresh : 0);      // what winning it there is worth to us
    im.worth_it[0] = p_without > .12f; im.worth_it[1] = p_without < .88f;
    int ours = mine ? m.holder : n.mate, theirs = m.holder >= SIDE ? m.holder : n.theirs;
    // Where the man with the ball will be, if I leave him to it: see COMES_ON.
    const int has = m.holder; float comes_on = 0; Point home{0, 0}; if (has != NOBODY && has%SIDE && !m.sees.restart && m.sees.in_hands == NOBODY) {
        const float goal = has < SIDE ? LONG : 0, to = far(n.x[has], n.y[has], goal, MIDDLE)+.1f; float open = 1;
        for (int i = (has < SIDE ? SIDE : 0)+1, end = i+SIDE-1; i < end; i++) if (i != s.me && m.sees.playing[i]) open *= 1-in_his_way(n.x[i], n.y[i], n.vx[i], n.vy[i], n.doubt[i], n.x[has], n.y[has], goal);
        comes_on = COMES_ON*open*clamp((to-20)/10, 0, 1); home = {(goal-n.x[has])/to, (MIDDLE-n.y[has])/to};
    }
    auto gets_to = [&](int who, float t) { const float on = carries(t), more = who == has ? comes_on*t*t : 0; return Point{n.x[who]+n.vx[who]*on+home.x*more, n.y[who]+n.vy[who]*on+home.y*more}; };
    for (int h = 0; h < 2; h++) {
        auto spot = [&](int who, Point met) { if (loose) return met; const Point p = gets_to(who, AHEAD[h]); return Point{clamp(p.x, 0, LONG), clamp(p.y, 0, WIDE)}; };
        if (im.worth_it[0]) im.at[0][h].imagine(moment(m, n, s.me, AHEAD[h], ours, spot(ours, n.his), loose ? n.t_mates : 0), im.taste[0]);
        if (im.worth_it[1]) im.at[1][h].imagine(moment(m, n, s.me, AHEAD[h], theirs, spot(theirs, n.him), loose ? n.t_them : 0), im.taste[1]);
    }
    // Could it come to him? As near as playing it to him is to being the best thing the man on the ball could do.
    m.comes = 0; if (im.worth_it[0] && s.me) {
        float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS], top = 0, me = 0; const Moment& a = im.at[0][0]; a.weigh(chance, good, harm);
        for (int w = 0; w < Moment::CARRY; w++) if (a.on[w]) { float v = chance[w]*good[w]-(1-chance[w])*harm[w]; top = std::max(top, v); if (w/Moment::EACH == s.me) me = std::max(me, v); }
        if (top > 0) m.comes = p_without*std::pow(me/top, 6.f);
    }
    // One possible next holder, inferred from the same public options a
    // carrier could see. Rank distinct receivers, not four versions of each pass.
    // Relative option value is a provisional confidence weight, NOT a calibrated
    // chance of a choice. A safer hold, carry or shot competes for that weight.
    std::optional<Moment> successor; float future_weight = 0;
    const bool next_shooter = has >= SIDE && pass_can_reach_shot(m.sees.ball_x, m.sees.ball_y, AHEAD[1]);
    if (((mine && s.me) || next_shooter) && !m.sees.restart && m.sees.in_hands == NOBODY) {
        const int offset = next_shooter ? SIDE : 0;
        const Taste& taste = im.taste[next_shooter ? 1 : 0];
        Moment launch;
        pass_scene(launch, m, n, s.me, has, taste);
        float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS]; launch.weigh(chance, good, harm);
        float alternatives = 0, best = 0, other = shot(launch.s, launch.s.ball_x, launch.s.ball_y, .75f, launch.hurried(), nullptr);
        int target = NOBODY;
        for (int j = 0; j < SIDE; j++) {
            float value = 0;
            for (int w = j*Moment::EACH; w < (j+1)*Moment::EACH; w++) if (launch.on[w]) {
                chance[w] *= is_there(n.doubt[j+offset]);
                const float q = chance[w]*good[w]-(1-chance[w])*harm[w];
                value = std::max(value, q); // all receivers, including me, still compete for confidence
                if (j+offset != s.me && launch.loft[w] == 0 && (!next_shooter || launch.event_time(launch.there[w]) <= AHEAD[1]) && q > best
                    && (!next_shooter || shot(launch.s, launch.tx[w], launch.ty[w], .75f, 0, nullptr) > 0))
                    best = q, target = w; // rank only eligible extra holders, not the direct pass
            }
            alternatives += value;
        }
        for (int w = Moment::CARRY; w < Moment::GROUND; w++) if (launch.on[w])
            other = std::max(other, chance[w]*good[w]-(1-chance[w])*harm[w]);
        if (target != NOBODY) {
            const float arrives = launch.event_time(launch.there[target]);
            const float confidence = best/(alternatives+other)*chance[target]*trust(arrives);
            const int receiver = target/Moment::EACH, next = receiver+offset;
            if (notes) notes->future_candidate = next, notes->candidate_weight = confidence;
            // The possible future counts in proportion to uncertain evidence, not an all-or-nothing gate.
            const Point to = next_shooter ? Point{LONG-launch.tx[target], WIDE-launch.ty[target]} : Point{launch.tx[target], launch.ty[target]};
            Scene at = moment(m, n, s.me, AHEAD[1], next, to, arrives);
            at.safe = false; at.vx[receiver] = launch.s.vx[receiver]*.5f; at.vy[receiver] = launch.s.vy[receiver]*.5f;
            successor.emplace(); successor->imagine(at, taste); future_weight = confidence;
            if (notes) notes->future_holder = next, notes->future_weight = confidence;
        }
    }
    Option o[48]; uint32_t slots[48]; int k = 0, current = -1;
    enum MoveSlot : uint32_t { previous, drift, place, ring, meet = ring+16, screen, press };
    float strict = g.strict*(.5f+r.teamwork)*(s.me ? 1.f : 2.5f), tired = (1.5f-r.work_rate)*(1+2*s.tired);
    // A side that has just won it often loses it again (BACK_AGAIN). Until that has worn off, his place for if it goes back counts too, by that chance.
    const float back = m.side_on_ball > 0 ? BACK_AGAIN*std::exp(-since*since/(SURE_BY*SURE_BY)) : 0;
    const Places places(m, s, team, n, m.side_on_ball > 0, {m.place_x, m.place_y}); std::optional<Places> if_lost; if (back > .02f) if_lost.emplace(m, s, team, n, false, belongs(m, s, team, n, false));
    auto costs = [&](float x, float y) { const float c = places.costs(!s.me, x, y); return if_lost ? c+back*(if_lost->costs(!s.me, x, y)-c) : c; };
    // Cache shared conditional coverage once per picture, not once per option.
    std::optional<Places> coverage[2], after_pass, event_receive;
    if (mine && successor && successor->s.since > AHEAD[1]) {
        const Point home{m.place_x,m.place_y};
        event_receive.emplace(m,s,team,n,true,home,&successor->s);
    }
    if (im.worth_it[1]) {
        const Point home = m.side_on_ball > 0 ? belongs(m, s, team, n, false) : Point{m.place_x, m.place_y};
        for (int h = 0; h < 2; h++) {
            const Scene& scene = im.at[1][h].s;
            // Until a potential turnover can occur the current support duty
            // still applies. Future possession value can already anticipate it.
            if (m.side_on_ball > 0 && scene.late > 0) continue;
            coverage[h].emplace(m, s, team, n, false, home, &scene);
        }
        if (next_shooter && successor)
            after_pass.emplace(m, s, team, n, false, home, &successor->s);
    }
    struct Outcome { float gain, held[2], possession, next_hold; };
    auto price_of = [&](float open) { return W.leaving*ORDINARY_ATTACK*strict*open; };
    auto movement = [&](Kind kind, float x, float y, float pace, const Way& way, float gain, float price) {
        const float d = far(s.x, s.y, way.x[1], way.y[1]);
        float v = std::min(s.legs.top*pace, std::sqrt(s.legs.accel*way.d)), dvx = way.ux*v-s.vx, dvy = way.uy*v-s.vy;       // what has to change about how he is moving
        Option q{kind, NOBODY, x, y, pace, 0, gain, price, W.running*tired*(d+W.turning*(dvx*dvx+dvy*dvy+(way.v[1] > 0 ? 0 : v*v)))};       // a metre costs a body much the same at any pace, starting and turning as much as many more (Osgnach et al. 2010, 10.1249/MSS.0b013e3181ae5cfd). A man who pulls up has to get going again: with no hurry he glides there
        q.worth = q.gain-q.price-q.effort; return q;
    };
    auto weigh = [&](Kind kind, float x, float y, float pace, const Way& way, const Outcome& outcome) {
        float open = 0;        // what counts is where he gets to in that time
        for (int h = 0; h < 2; h++) {
            const float p = outcome.possession;
            if (!coverage[h]) {
                if (h && event_receive && kind==Kind::go) {
                    float px,py,pv;way.at(s,h,successor->s.since,px,py,pv);
                    // The later event is only one possible outcome. Keep
                    // the ordinary no-transfer cost at its own sample time.
                    // The receiving branch uses the same arrival as tactical value.
                    const float c=costs(way.x[h],way.y[h]);
                    float after=event_receive->costs(false,px,py);
                    if(if_lost)after+=back*(if_lost->costs(false,way.x[h],way.y[h])-after);
                    open += .5f*(c+future_weight*(after-c));
                } else open += .5f*costs(way.x[h], way.y[h]);
                continue;
            }
            auto debt = [&](const Places& jobs, const Scene& scene) {
                float px, py, pv;
                way.at(s, h, scene.since, px, py, pv);
                const Point sample{way.x[h], way.y[h]};
                return jobs.costs(!s.me, px, py, scene.late > 0 ? &sample : nullptr);
            };
            float loss = (1-p-outcome.held[h])*debt(*coverage[h], im.at[1][h].s);
            if (h && after_pass && kind == Kind::go)
                loss += future_weight*((1-p-outcome.next_hold)*debt(*after_pass, successor->s)-loss);
            open += .5f*(loss + (p > 0 ? p*costs(way.x[h], way.y[h]) : 0));
        }
        return movement(kind, x, y, pace, way, outcome.gain, price_of(open));
    };
    auto go = [&](float x, float y, float pace) {
        x = clamp(x, 1, 104); y = clamp(y, 1, 67);
        const Way way(s, x, y, pace);
        Outcome result{};
        result.possession = p_without;
        result.gain = imagine(im, s, way, p_without, nullptr, result.held, successor ? &*successor : nullptr, future_weight, &result.next_hold);
        return weigh(Kind::go, x, y, pace, way, result);
    };
    auto add = [&](Option q, uint32_t slot) { offer(o, slots, k, q, slot); };
    if (m.started && !m.had_it && m.doing.kind == Kind::go) { current = k; add(go(m.doing.x, m.doing.y, m.doing.pace), previous); }
    add(go(s.x+s.vx*.4f, s.y+s.vy*.4f, GEARS[1]), drift);
    add(go(m.place_x, m.place_y, GEARS[2]), place);
    float turn = chance(m, Draw::search)*.785f;
    for (float away : {5.f, 15.f}) for (int a = 0; a < 8; a++) {
        float w = turn+a*.7854f+away; add(go(s.x+away*std::cos(w), s.y+away*std::sin(w), away < 10 ? GEARS[1] : GEARS[2]), ring+(away < 10 ? 0 : 8)+a);
    }
    if (!m.sees.restart && m.sees.in_hands == NOBODY) {
        if (loose) {        // go and get it
            if (n.t_me < 8) {
                const Way way(s, n.mine.x, n.mine.y, 1);
                Outcome result{};
                result.possession = p_with;
                // If the same teammate recovers with the same odds, compare
                // every run against the same possession and coverage scenes.
                if (n.first_mates <= n.first_me && p_with == p_without) {
                    result.gain = imagine(im, s, way, p_with, nullptr, result.held);
                } else {
                    Imagined go_in = im; go_in.worth_it[0] = p_with > .05f; go_in.worth_it[1] = p_with < .95f;
                    for (int h = 0; h < 2; h++) {
                        go_in.at[0][h].imagine(n.first_me < n.first_mates ? moment(m, n, s.me, AHEAD[h], s.me, n.mine, n.t_me) : moment(m, n, s.me, AHEAD[h], ours, n.his, n.t_mates), im.taste[0]);
                        if (!im.worth_it[1]) go_in.at[1][h].imagine(moment(m, n, s.me, AHEAD[h], theirs, n.him, n.t_them), im.taste[1]);
                    }
                    result.gain = imagine(go_in, s, way, p_with, nullptr, result.held);
                }
                if (m.doing.kind == Kind::win) current = k;
                Option get = weigh(Kind::win, n.mine.x, n.mine.y, 1, way, result); const float lose_out = 1-likely(leads(n.first_me, n.first_them, n.them_at_mine, n.me_at_him)+n.start, n.out)*likely(n.first_mates-n.first_me);
                get.worth += get.price*(1-lose_out); get.price *= lose_out; add(get, meet);       // being out of his place costs him nothing if he gets it himself, before them and before his mates: once he has it he isn't charged for it either
            }
            // Or be on the man it is going to as it gets there: right at him, or between him and the goal. Real men set off while the ball is still travelling; ours didn't weigh it until he had it, and came at half the pace (docs/TESTING_STANDARD.md, X1 to X9).
            // It comes to mind if he expects to be there no later than any of his mates. The others see him nearer, and have their own men and places to weigh.
            if (im.worth_it[1] && nearest) for (float front : {2.f, 0.f}) { const float d = std::max(1.f, far(n.him.x, n.him.y, 0, MIDDLE)); add(go(n.him.x-n.him.x/d*front, n.him.y+(MIDDLE-n.him.y)/d*front, 1), front > 0 ? screen : press); }
        } else if (m.holder >= SIDE) {
            // A close approach may be affordable at a run even when a sprint
            // would lose to staying. Compare the same adjacent gear the winner
            // could already try, without giving a destination a second draw.
            auto approach = [&](float x, float y, MoveSlot slot) {
                Option fast = go(x, y, GEARS[3]);
                Option run = go(x, y, GEARS[2]);
                add(run.worth > fast.worth ? run : fast, slot);
            };
            float bx = m.sees.ball_x, by = m.sees.ball_y, hx = n.x[m.holder], hy = n.y[m.holder];
            for (float front : {2.f, 0.f}) {        // between him and the goal, or right at him: where I can be there by the time he is, if he keeps going
                float x = hx, y = hy; for (float t = 0; t < 4; t += .25f) {
                    const Point p = gets_to(m.holder, t); const float d = std::max(1.f, far(p.x, p.y, 0, MIDDLE)); x = p.x-p.x/d*front; y = p.y+(MIDDLE-p.y)/d*front;
                    if (soon(s.x, s.y, s.vx, s.vy, x, y, s.legs.top, s.legs.accel) < t+.1f) break;
                }
                approach(x, y, front > 0 ? screen : press);
            }
            float mine = soon(s.x, s.y, s.vx, s.vy, bx, by, s.legs.top, s.legs.accel);
            if (mine < 1.2f) {
                float win = W.duel*steals(s.x, s.y, bx, by, hx, hy, mine), other = 0;       // and is a mate on him already?
                for (int i = 1; i < SIDE; i++) if (i != s.me && m.sees.playing[i]) other = std::max(other, steals(n.x[i], n.y[i], bx, by, hx, hy, soon(n.x[i], n.y[i], n.vx[i], n.vy[i], bx, by, ORDINARY.top, ORDINARY.accel)));
                win *= 1-W.duel*other;
                const Way approach(s, bx, by, 1);
                const float contact = mine+SWING; // first reach, then the existing time for the foot to go in
                const Self at_contact = reachable_pose(s, s, Way(s, bx, by, 1, contact, contact).state(s, 0, contact), contact);
                float reward = 0, beaten = 0, won_open = 0, failed_open = 0;
                for (int h = 0; h < 2; h++) {
                    Moment a = im.at[1][h];
                    const bool before = AHEAD[h] <= contact;
                    // Before the challenge both outcomes have the same approach.
                    // After a miss allow only a reachable continuation from that
                    // approach, not a jump to the inherited beaten target.
                    Self pose = s;
                    if (before) pose = reachable_pose(s, s, approach.state(s, h, AHEAD[h]), AHEAD[h]);
                    else {
                        const float left = AHEAD[h]-contact;
                        const Self tries = Way(at_contact, LONG-a.s.ball_x+LEFT_BEHIND, WIDE-a.s.ball_y, 1, left, left).state(at_contact, 0, left);
                        pose = reachable_pose(s, at_contact, reachable_pose(at_contact, at_contact, tries, left), AHEAD[h]);
                    }
                    a.move(SIDE+s.me, LONG-pose.x, WIDE-pose.y, -pose.vx, -pose.vy);
                    const float danger = a.worth();
                    const float open = coverage[h] ? coverage[h]->costs(!s.me, pose.x, pose.y) : costs(pose.x, pose.y);
                    beaten += .5f*danger;
                    // A still-approaching defender can protect the carrier's lane.
                    // A failed challenge gets no assumed holding credit.
                    const float debt = .5f*open*(before ? 1-a.holds[s.me][Moment::HERE] : 1);
                    failed_open += debt;
                    if (before) { reward -= .5f*danger; won_open += debt; }
                    else {
                        Moment b; b.imagine(moment(m, n, s.me, AHEAD[h], s.me, {bx, by}, contact), im.taste[0]);
                        reward += .5f*b.worth()*im.taste[1].loss;
                    }
                }
                if (m.doing.kind == Kind::win) current = k;
                const float won_price = price_of(won_open), failed_price = price_of(failed_open);
                Option get = movement(Kind::win, bx, by, 1, approach,
                    win*reward-(1-win)*beaten, win*won_price+(1-win)*failed_price);
                get.pace = win; add(get, meet);
                float stays = -1; for (int i = 0; i < k-1; i++) stays = std::max(stays, o[i].worth);
                // Break-even odds use the same two unweighted conditional net
                // outcomes, with effort paid once for attempting either.
                const float failure = beaten+failed_price, success = reward-won_price;
                m.needs = clamp((stays+failure+get.effort)/std::max(success+failure, 1e-4f), .1f, .9f);
            }
        }
    }
    const float spread = choice_spread(o, k);
    bool attacking = m.side_on_ball > 0; Option best = choose(m, o, slots, k, spread, Draw::movement, attacking ? r.off_the_ball : r.positioning, .12f, current, now, notes);
    if (best.kind == Kind::go) {                            // and how fast? A gear up, or a gear down
        int g = 0; for (int i = 1; i < 4; i++) if (std::fabs(GEARS[i]-best.pace) < std::fabs(GEARS[g]-best.pace)) g = i;
        const Option was = best; for (int i : {g-1, g+1}) if (i >= 0 && i < 4) { Option q = go(was.x, was.y, GEARS[i]); if (q.worth > best.worth) best = q; }
    }
    if (explains && attacking && best.kind == Kind::go) imagine(im, s, Way(s, best.x, best.y, best.pace), p_without, &m.why);
    if (notes) {
        const Way way(s,best.x,best.y,best.pace);int side=p_without>.5f?0:1;for(int h=0;h<2;h++){const bool reception=h && event_receive && !side; const Scene& scene=reception ? successor->s : im.at[side][h].s;float t=reception ? scene.since : AHEAD[h];note(*notes,h,t,scene,side);float px,py,pv;way.at(s,h,t,px,py,pv);notes->next_x[h][s.me]=px;notes->next_y[h][s.me]=py;}
        if (im.worth_it[0]) note_press(*notes, im.at[0][0]);
        if (im.worth_it[1]) note_risks(*notes, im.at[1][0]);
    }
    shout.mine = best.kind == Kind::win && loose;
    if (!(m.started && best.kind == m.doing.kind && far(best.x, best.y, m.doing.x, m.doing.y) < .5f)) m.chosen_at = now;
    m.doing = best;
}

constexpr int THINKS_THROUGH = 8;      // passes. Experienced players think of few, the good ones first (Johnson & Raab 2003, 10.1016/s0749-5978(03)00027-x)
// A ball on its way to him can be played as it comes. He pictures the moment it reaches him: what he could do with it there and then, less cleanly the faster it comes and the worse his touch, beside
// having it under control a moment later, with everybody that much nearer. Nothing says when a man should play it first time: that is for the men closing in, his touch and what is on to decide.
constexpr float SETTLES = .45f;        // s from the ball reaching him until he can have played it if he brings it down first: .25 for the touch, .2 for the leg to go back (world.cpp)
constexpr float SWINGS = .2f;          // s: once his leg is going back he is committed (BACKSWING in world.cpp)
constexpr float LEAVES = 12;           // m/s: about how fast a pass leaves him (11.8 for 1,170 real balls played first time)
constexpr float OPENS = 1.2f;          // rad: how far to either side of the way he faces he can play it without turning first
// What stays on a ball of the speed it came with, as a share, when he takes it or strikes it: the spread of his first touch (world.cpp, spills). Across the pass it turns it, by about .7 of the whole.
static float touch_off(float first_touch) { return .7f*(.05f+.35f*(1-first_touch)); }
struct Coming { float faces_x, faces_y, unclean; };       // the way he will be facing; and how much further it strays

// A ground ball into space, not a pass to an invented recipient. Use the existing
// space geometry, perceived ball flight and loose-ball reach until the ball
// reaches the intended stopping area. The execution still
// belongs to World::kick. A journey with no credible contact before a boundary
// is not an in-play clearance option: restart valuation is separate.
struct LooseContact { int ours = NOBODY, theirs = NOBODY; float to_us = 9, to_them = 9, wins = 0; Point us{}, them{}; };
struct SpaceBall { int ours = NOBODY, theirs = NOBODY; Point us{}, them{}; float to_us = 9, to_them = 9, wins = 0, block = 0, blocked_at = 0; int blocker = NOBODY; Point blocked{}; float control_us = 1, control_them = 1; LooseContact after_us, after_them; };
static float stopping_distance(float speed, float anticipation) {
    Picture p{}; p.ball_z = .11f; p.ball_vx = speed; p.ball_rolls_at = speed*5/7;
    return ball_ahead(p, std::numeric_limits<float>::max(), anticipation).x;
}
static bool space_ball(const Moment& a, const Self& s, int w, SpaceBall& out) {
    const float dx = a.tx[w]-a.s.ball_x, dy = a.ty[w]-a.s.ball_y, d = std::hypot(dx, dy), turn = a.round_to(a.tx[w], a.ty[w]);
    if (d <= 3) return false; // same minimum distance as a pass
    const Point dir{dx/d, dy/d};
    // Same launch-speed limits as the existing ground kick. Invert the player's
    // own stopping-distance forecast; the kick uses the shared rolling solver.
    float lo = 8, hi = 30;
    for (int i = 0; i < 10; i++) { const float v = (lo+hi)*.5f; (stopping_distance(v, s.rated.anticipation) < d ? lo : hi) = v; }
    const float speed = (lo+hi)*.5f;
    Picture p{}; p.ball_x = a.s.ball_x; p.ball_y = a.s.ball_y; p.ball_z = .11f; p.ball_vx = speed*dir.x; p.ball_vy = speed*dir.y; p.ball_rolls_at = speed*5/7;
    const Path way = path(p, s.rated.anticipation);
    const float until = way.t[way.n-1];
    for (int i = 0; i < ALL; i++) {
        if (i == s.me || a.s.x[i] < -50 || i < SIDE && !a.onside[i]) continue;
        const float x = clamp(a.s.x[i]+a.s.vx[i]*turn, 0, LONG), y = clamp(a.s.y[i]+a.s.vy[i]*turn, 0, WIDE);
        Point at; const float t = meets(p, way, x, y, a.s.vx[i], a.s.vy[i], ORDINARY, s.rated.anticipation, at, nullptr, NOTICE, i%SIDE == 0);
        if (t > until) continue;
        if (i < SIDE && t < out.to_us) out.ours = i, out.to_us = t, out.us = at;
        if (i >= SIDE && t < out.to_them) out.theirs = i, out.to_them = t, out.them = at;
    }
    if (out.ours == NOBODY && out.theirs == NOBODY) return false;
    // Races and uncertainty are the same as for a loose ball. Whoever is
    // behind in the race may be only a fraction of a second late where the
    // winner first meets it. Do not equate reach with certain possession.
    float first = std::min(out.to_us, out.to_them);
    auto reaches = [&](int from, int to, Point at) {
        float t = 9;
        for (int i = from; i < to; i++) if (i != s.me && a.s.x[i] > -50 && (i >= SIDE || a.onside[i])) {
            float v = soon(clamp(a.s.x[i]+a.s.vx[i]*turn, 0, LONG), clamp(a.s.y[i]+a.s.vy[i]*turn, 0, WIDE), a.s.vx[i], a.s.vy[i], at.x, at.y, ORDINARY.top, ORDINARY.accel); t = std::min(t, v);
        }
        return t;
    };
    if (out.ours != NOBODY) {
        const float error = a.clearance_spread(far(p.ball_x, p.ball_y, out.us.x, out.us.y));
        const float lead = leads(out.to_us, out.to_them, reaches(SIDE, ALL, out.us), reaches(0, SIDE, out.them));
        out.wins = likely(lead+NOTICE, out_by(first, error*error+a.s.unsure[out.ours]+(out.theirs == NOBODY ? 0 : a.s.unsure[out.theirs]))) * is_there(a.s.unsure[out.ours]);
        float doubt; offside_line(a.s, &doubt); out.wins *= may_play(a.line-a.s.x[out.ours], a.s.unsure[out.ours]+doubt);
    }
    // If an opponent could not get there before the horizon, the unlikely
    // loss is assessed at the mate's contact, not at an invented distant spot.
    if (out.theirs == NOBODY) {
        float near = 99; for (int i = SIDE; i < ALL; i++) if (a.s.x[i] > -50) { float t = soon(a.s.x[i], a.s.y[i], a.s.vx[i], a.s.vy[i], out.us.x, out.us.y, ORDINARY.top, ORDINARY.accel); if (t < near) near = t, out.theirs = i; }
        if (out.theirs == NOBODY) return false;
        out.them = out.us; out.to_them = out.to_us;
    }
    // First contact may be a deflection. Use the existing ordinary-player
    // assumption, ball forecast and control law, averaged over preparation.
    // No access to the contact player's hidden ratings or intended run.
    auto contact = [&](int who, Point at, float t, LooseContact& after) {
        const bool keeper = who%SIDE == 0;
        const Point next = ball_ahead(p, t+.1f, s.rated.anticipation);
        const float fast = far((next.x-at.x)/.1f, (next.y-at.y)/.1f, a.s.vx[who], a.s.vy[who]);
        const float sure = out_by(t, a.s.unsure[who]);
        const float ready = likely(t-NOTICE-READ_TOUCH, sure), ordinary = 65.f/99;
        const float ability = keeper ? .6f+.4f*ordinary : ordinary;
        const float control = ready*touch_control(fast, ability, keeper, true)+(1-ready)*touch_control(fast, ability, keeper, false);
        // Reuse the ball journey and arrival model for a deflection, not a
        // stationary prize at the first touch. The existing deflection
        // distribution gives mean velocity and marginal spread, no new draw.
        const float mean = fast*float(DEFLECT_LOW+DEFLECT_RANGE/2);
        const float forward = mean*float(keeper ? std::cos(KEEPER_DEFLECT_TURN) : std::exp(-.5*DEFLECT_TURN*DEFLECT_TURN));
        const float variance = .5f*(mean*mean + float(DEFLECT_RANGE*DEFLECT_RANGE/12)*fast*fast-forward*forward);
        Picture rebound{}; rebound.ball_x=at.x;rebound.ball_y=at.y;rebound.ball_z=.11f;
        rebound.ball_vx=dir.x*forward;rebound.ball_vy=dir.y*forward;rebound.ball_rolls_at=std::fabs(forward);
        const Path way_back=path(rebound,s.rated.anticipation);
        for (int i = 0; i < ALL; i++) if (a.s.x[i] > -50 && (i >= SIDE || a.onside[i])) {
            const float x=i==who ? at.x : clamp(a.s.x[i]+a.s.vx[i]*(turn+t),0,LONG), y=i==who ? at.y : clamp(a.s.y[i]+a.s.vy[i]*(turn+t),0,WIDE);
            const float available=i==who ? float(std::max(TOUCH_AGAIN,KICKER_WAIT-DEFLECT_KICK_AGE)) : i==s.me ? std::max(0.f,float(TOUCH_AGAIN)-t) : 0;
            Point where;const float arrive=meets(rebound,way_back,x,y,a.s.vx[i],a.s.vy[i],ORDINARY,s.rated.anticipation,where,nullptr,NOTICE,i%SIDE==0,available);
            if(arrive>way_back.t[way_back.n-1])continue;
            if(i<SIDE && arrive<after.to_us)after.ours=i,after.to_us=arrive,after.us=where;
            if(i>=SIDE && arrive<after.to_them)after.theirs=i,after.to_them=arrive,after.them=where;
        }
        const float time=std::min(after.to_us,after.to_them);
        after.wins = after.ours == NOBODY ? 0 : after.theirs == NOBODY ? 1 : likely(after.to_them-after.to_us, out_by(t+time, variance*time*time+a.s.unsure[after.ours]+a.s.unsure[after.theirs]));
        after.to_us += .15f+turn+t; after.to_them += .15f+turn+t;
        return control;
    };
    if (out.ours != NOBODY) out.control_us = contact(out.ours, out.us, out.to_us, out.after_us);
    out.control_them = contact(out.theirs, out.them, out.to_them, out.after_them);
    // Direct obstruction near the kicker may happen between discrete samples.
    const Point first_at = out.to_us < out.to_them ? out.us : out.them;
    const float length = far(p.ball_x, p.ball_y, first_at.x, first_at.y);
    for (int i = 0; i < SIDE; i++) { Point at; float when; const float hit = a.release_block(i, dir, speed, turn, length, at, when); if (hit > out.block) out.block = hit, out.blocker = i, out.blocked = at, out.blocked_at = when; }
    out.to_us += .15f+turn; out.to_them += .15f+turn;
    return true;
}

static void with_it(Mind& m, const Self& s, const TeamPlan& team, Now& n, float now, Notes* notes, const Coming* coming = nullptr) {
    if (!m.had_it) m.got_at = now;
    const GamePlan& g = team.plan; const Ratings& r = s.rated; float fresh = std::exp(-(now-m.turned_over_at)/4), later = W.later*2*g.tempo;
    const Taste taste{(1.6f-1.2f*g.directness)*(1+fresh*(.6f-1.2f*g.on_win)), 0}; float bx = m.sees.ball_x, by = m.sees.ball_y;
    Moment a, b; pass_scene(a, m, n, s.me, s.me, taste, r.passing, coming ? coming->unclean : 0); bool still = m.sees.restart || a.s.safe;
    float chance[Moment::WAYS], good[Moment::WAYS], harm[Moment::WAYS], hurry = a.hurried(); a.weigh(chance, good, harm);
    const float as_it_is = a.weighed_worth(chance, good, harm);
    for (int w = 0; w < Moment::CARRY; w++) chance[w] *= is_there(n.doubt[w/Moment::EACH]);
    Option o[64]; uint32_t slots[64]; float ends[64]; int k = 0;       // ends: s until each has come off
    // Pass slots are the existing receiver/variant indices, not their rank or filtered list index.
    enum BallSlot : uint32_t { shooting = Moment::CARRY, control, carrying, waiting = carrying+16, escape, clearance };
    auto add = [&](uint32_t slot, Kind kind, int who, float x, float y, float likely, float gain, float end = 0) {
        int i = offer(o, slots, k, {kind, int8_t(who), x, y, likely, gain, gain, 0, 0}, slot); if (i >= 0) ends[i] = end; return i;
    };
    auto then = [&](float takes, int who, float x, float y, float vx, float vy) {     // how it looks once that has come off, so far as he can tell
        Scene c = moment(m, n, s.me, takes, who, {x, y}, takes);       // whoever has it then has it by this very choice: a mate has only just got it, and he himself kept it because he meant to. Losing it on the way is counted apart
        c.safe = false; c.vx[who] = vx; c.vy[who] = vy; b.imagine(c, taste); const float sure = trust(takes); return (sure*b.worth()+(1-sure)*as_it_is)*std::exp(-later*takes);
    };
    // And how it looks if it doesn't: whichever of them gets it, where he would get it, seen as he will see it. Hurried, with men to beat and mates to find, just as we would be. Taking him for a man
    // with the ball and all his time made losing it look four times as dear as it was over 700 real ones (.0090 beside .0023); this look says .0028.
    auto lost = [&](float takes, int who, float x, float y) { b.imagine(moment(m, n, s.me, takes, SIDE+who, {x, y}, takes), Taste{1, 0}); return taste.loss*b.worth(); };
    int onto = 1; for (int i = 1; i < SIDE; i++) if (a.near[i] < a.near[onto]) onto = i;
    // The man who is robbed is still there, 1.5 m from the ball in 251 real tackles (here as near as he runs with it), and on the winner at once. Picturing him running on without it made that look three times as dear as it was (.026 beside .009 in his own third).
    auto robbed_here = [&] { Now r = n; r.x[s.me] = bx-AHEAD_OF_HIM; r.y[s.me] = by; r.vx[s.me] = r.vy[s.me] = 0; b.imagine(moment(m, r, s.me, .7f, SIDE+onto, {bx, by}, .7f), Taste{1, 0}); return taste.loss*b.worth(); };
    const float tackled = still ? harm[Moment::HERE] : robbed_here();
    auto cut_out = [&](int w) { int who = 0; for (int i = 1; i < SIDE; i++) if (a.stops[i][w] < a.stops[who][w]) who = i; Point at; float when; a.meets(who, w, at, when); return lost(a.event_time(when), who, at.x, at.y); };
    float on_him = 9; for (int i = SIDE; i < ALL; i++) on_him = std::min(on_him, soon(a.s.x[i], a.s.y[i], a.s.vx[i], a.s.vy[i], bx, by, ORDINARY.top, ORDINARY.accel));
    auto keeps = [&](float t) {                              // the chance nobody has it off him while he stands on it, or gets himself round, for so long
        return 1-robbed(on_him, t-NOTICE-on_him);
    };
    // As it comes he can only play it the way he is facing, and going.
    auto can_play = [&](float x, float y) { const float dx = x-bx, dy = y-by; return !coming || (dx*coming->faces_x+dy*coming->faces_y > std::cos(OPENS)*std::sqrt(dx*dx+dy*dy) && a.round_to(x, y) <= SWINGS); };       // he can stop going the other way as he swings
    int ways[Moment::CARRY];
    // At a glance about thirty passes are on. He thinks through the few that look best, and the one he had in mind: of 1,800 real moments the choice is the same in 98 of 100 as if he had thought them all through.
    float glance[Moment::CARRY], ranked[Moment::CARRY]; int on = 0;
    for (int w = 0; w < Moment::CARRY; w++) if (a.on[w] && !can_play(a.tx[w], a.ty[w])) a.on[w] = false;
    // The led pass can clamp to the same destination as the ordinary pass at the line.
    // Do not count it twice in the initial shortlist either (same receiver and loft).
    for (int w = 1; w < Moment::CARRY; w += 2) if (a.on[w-1] && a.tx[w] == a.tx[w-1] && a.ty[w] == a.ty[w-1]) a.on[w] = false;
    for (int w = 0; w < Moment::CARRY; w++) if (a.on[w] && chance[w] > .08f) ranked[on++] = glance[w] = chance[w]*good[w]-(1-chance[w])*harm[w];
    std::sort(ranked, ranked+on, std::greater<float>()); const float enough = on > THINKS_THROUGH ? ranked[THINKS_THROUGH-1] : -1e9f;
    for (int w = 0; w < Moment::CARRY; w++) if (a.on[w] && chance[w] > .08f && (glance[w] >= enough || m.had_it && w/Moment::EACH == m.doing.who)) {
        int j = w/Moment::EACH; const float turn = a.round_to(a.tx[w], a.ty[w]), free = turn > 0 ? keeps(turn) : 1; int i = add(w, a.loft[w] > 0 ? Kind::cross : Kind::pass, j, a.tx[w], a.ty[w], free*chance[w], free*(chance[w]*then(a.event_time(a.there[w]), j, a.tx[w], a.ty[w], a.s.vx[j]*.5f, a.s.vy[j]*.5f)-(1-chance[w])*cut_out(w))-(1-free)*tackled, a.event_time(a.there[w])); if (i >= 0) ways[i] = w;
    }
    const int first_clearance = k;
    // Existing open-space values supply a shortlist, but not a safe ball journey.
    // Think through two spots (a quarter of the existing pass shortlist) plus
    // a clearance already in mind. No zone or pressure condition on considering one.
    if (!still) {
        int spaces[Moment::WAYS-Moment::GROUND], many = 0;
        float value[Moment::WAYS]; const float shortest = stopping_distance(8, r.anticipation), longest = stopping_distance(30, r.anticipation);
        for (int w = Moment::GROUND; w < Moment::WAYS; w++) if (a.on[w] && can_play(a.tx[w], a.ty[w])) {
            const float distance = far(bx, by, a.tx[w], a.ty[w]);
            if (distance <= 3 || distance < shortest || distance > longest) continue;
            spaces[many++] = w; value[w] = chance[w]*good[w]-(1-chance[w])*harm[w];
        }
        std::sort(spaces, spaces+many, [&](int x, int y){ return value[x] > value[y]; });
        int offered = 0;
        for (int i = 0; i < many; i++) {
            int w = spaces[i];
            const bool current = m.had_it && m.doing.kind == Kind::pass && m.doing.who == NOBODY && far(a.tx[w], a.ty[w], m.doing.x, m.doing.y) < .5f;
            if (!current && (i >= THINKS_THROUGH || offered >= THINKS_THROUGH/4)) continue;
            SpaceBall ball; if (!space_ball(a, s, w, ball)) continue;
            ++offered;
            const float turn = a.round_to(a.tx[w], a.ty[w]), free = turn > 0 ? keeps(turn) : 1;
            const float won = ball.ours == NOBODY ? 0 : then(ball.to_us, ball.ours, ball.us.x, ball.us.y, a.s.vx[ball.ours]*.5f, a.s.vy[ball.ours]*.5f);
            const float lost_there = lost(ball.to_them, ball.theirs-SIDE, ball.them.x, ball.them.y);
            const float blocked = ball.blocker == NOBODY ? 0 : lost(ball.blocked_at, ball.blocker, ball.blocked.x, ball.blocked.y);
            auto loose = [&](const LooseContact& race) {
                const float ours = race.ours == NOBODY ? 0 : then(race.to_us, race.ours, race.us.x, race.us.y, a.s.vx[race.ours]*.5f, a.s.vy[race.ours]*.5f);
                const float theirs = race.theirs == NOBODY ? 0 : lost(race.to_them, race.theirs-SIDE, race.them.x, race.them.y);
                return race.wins*ours-(1-race.wins)*theirs;
            };
            const float ours = ball.control_us*won + (ball.control_us < 1 ? (1-ball.control_us)*loose(ball.after_us) : 0);
            const float theirs = -ball.control_them*lost_there + (ball.control_them < 1 ? (1-ball.control_them)*loose(ball.after_them) : 0);
            const float won_ball = ball.wins*(ball.control_us+(1-ball.control_us)*ball.after_us.wins)+(1-ball.wins)*(1-ball.control_them)*ball.after_them.wins;
            const float v = (1-ball.block)*(ball.wins*ours+(1-ball.wins)*theirs)-ball.block*blocked;
            add(clearance+w-Moment::GROUND, Kind::pass, NOBODY, a.tx[w], a.ty[w], free*(1-ball.block)*won_ball, free*v-(1-free)*tackled);
        }
    }
    const int after_clearance = k;
    float aim, score = shot(a.s, bx, by, r.finishing, hurry, &aim);
    if (score > .015f && !(still && bx < 70) && can_play(LONG, aim)) { const float turn = a.round_to(LONG, aim), free = turn > 0 ? keeps(turn) : 1; add(shooting, Kind::shoot, NOBODY, LONG, aim, free*score, free*(score-(1-score)*taste.loss*.006f)-(1-free)*tackled); }
    // Keeping it scores nothing by itself: sooner or later he has to do something with it. How things look counts in full when he has just got it, for something better usually turns up (real men free on the ball keep it 1.6 s in the middle, one in a hundred over 7 s);
    // the longer he has had it, the less he hopes for more than the best he can do now, and what keeping it changes. Standing still is judged so from the start: over 1,619 real waits what came of it was a third less than he hoped. Without this a man with every mate marked stood on it for a minute.
    float lets_go = -1; for (int i = 0; i < k; i++) lets_go = std::max(lets_go, o[i].gain);
    const float tires = 1-std::exp((m.got_at-now)/URGENT), hopes = k ? std::max(0.f, as_it_is-lets_go) : 0;
    if (coming) { const float free = keeps(SETTLES); add(control, Kind::carry, s.me, bx, by, free, free*then(SETTLES, s.me, clamp(bx+.8f*s.vx*SETTLES, 1, 104), clamp(by+.8f*s.vy*SETTLES, 1, 67), .8f*s.vx, .8f*s.vy)-(1-free)*tackled, SETTLES); }        // judged as keeping it is when he has just got it, below
    else if (!still) {
        for (int w = 0; w < 16; w++) {                      // run with it
            float away = w%2 ? 9 : 4, c = std::cos(w/2*.7854f), d = std::sin(w/2*.7854f), tx = bx+away*c, ty = by+away*d; if (tx < 1 || tx > 104 || ty < 1 || ty > 67) continue;
            float takes = soon(s.x, s.y, s.vx, s.vy, tx, ty, s.legs.top*(.72f+.2f*r.dribbling), s.legs.accel)+.15f, spare = -9;
            for (int i = SIDE; i < ALL; i++) for (float f : {.5f, 1.f})
                spare = std::max(spare, takes*f-NOTICE-soon(a.s.x[i], a.s.y[i], a.s.vx[i], a.s.vy[i], bx+(tx-bx)*f, by+(ty-by)*f, ORDINARY.top, ORDINARY.accel));
            float free = 1-robbed(on_him, spare);
            // A ball run with needs room to be stopped in: he can see how near the line is.
            float room = std::min(c > .01f ? (LONG-tx)/c : c < -.01f ? -tx/c : 99.f, d > .01f ? (WIDE-ty)/d : d < -.01f ? -ty/d : 99.f), fast = std::min(s.legs.top*(.72f+.2f*r.dribbling), std::sqrt(std::max(0.f, s.vx*c+s.vy*d)*std::max(0.f, s.vx*c+s.vy*d)+2*s.legs.accel*away));
            free *= likely((room-AHEAD_OF_HIM-fast*fast/(2*s.legs.brake))/fast);
            float v = then(takes, s.me, tx, ty, 5*c, 5*d)-tires*hopes; add(carrying+w, Kind::carry, s.me, tx, ty, free, free*v-(1-free)*tackled, takes);
        }
    }
    if (!still && k && !coming) {                                      // or wait
        const float free = keeps(.7f), pace = std::sqrt(s.vx*s.vx+s.vy*s.vy)+1e-6f, left = std::max(0.f, pace-TURNS_WITH_IT*.7f), on = (pace*pace-left*left)/(2*TURNS_WITH_IT)/pace;      // a man on the run can't stop dead: he, and the ball, go on for as long as that takes
        const float wx = clamp(bx+s.vx*on, 1, 104), wy = clamp(by+s.vy*on, 1, 67); const float v = then(.7f, s.me, wx, wy, s.vx*left/pace, s.vy*left/pace)-hopes; add(waiting, Kind::carry, s.me, wx, wy, free, free*v-(1-free)*tackled, .7f);
    }
    if (!k) add(escape, Kind::cross, NOBODY, clamp(bx+40, 0, 100), by < MIDDLE ? 6 : 62, 0, 0);       // nothing on: get rid of it
    // Optional clearances compete using the ordinary reference. Their real value can
    // affect the existing holding calculation above, but their count cannot distort it.
    std::rotate(o+first_clearance, o+after_clearance, o+k);
    std::rotate(slots+first_clearance, slots+after_clearance, slots+k);
    std::rotate(ends+first_clearance, ends+after_clearance, ends+k);
    const int reference = k-(after_clearance-first_clearance);
    int current = -1; float near = 4;                       // what he already had in mind
    if (m.had_it) for (int i = 0; i < k; i++) if (o[i].kind == m.doing.kind && o[i].who == m.doing.who) { float d = far(o[i].x, o[i].y, m.doing.x, m.doing.y); if (d < near || d == near && current >= 0 && slots[i] < slots[current]) near = d, current = i; }
    // What his choice hangs on: the men he could well play it to, and whoever could cut those passes out. The nearer a pass is to being the best thing on, the more it matters that he has it right.
    float top = -1, low = 1; for (int i = 0; i < reference; i++) top = std::max(top, o[i].worth), low = std::min(low, o[i].worth);
    for (int i = 0; i < reference && o[i].who >= 0 && o[i].who != s.me; i++) {
        float close = (o[i].worth-low)/(top-low+1e-6f), hangs = HANGS*std::pow(close, 6); m.matters[o[i].who] += hangs; for (int j = 0; j < SIDE; j++) { float past = a.stops[j][ways[i]]; m.matters[SIDE+j] += hangs*4*past*(1-past); }       // whether that man gets to it: most where it could go either way, for a man sure to cut it out needs no second look
    }
    for (int j = 0; j < SIDE; j++) m.matters[SIDE+j] += HANGS*(1-a.near[j]);       // and whoever could take it off him, the sooner the more
    const float spread = choice_spread(o, reference ? reference : k);
    Option best = choose(m, o, slots, k, spread, coming ? Draw::reception : Draw::possession, r.decision, .22f, current, now, notes); if (current < 0 || best.kind != m.doing.kind || best.who != m.doing.who) m.chosen_at = now;
    m.doing = best;
    if (notes) {
        note(*notes, 0, a.s.since, a.s, false); note_press(*notes, a);
        if (float end = ends[notes->chosen]) note(*notes, 1, end, moment(m, n, s.me, end, best.who, {best.x, best.y}), false);
    }
}
// The scene already includes the initial place variance. Rebase only the remaining
// speed variance and its covariance with place, without adding process blur twice.
static void rebase_motion_uncertainty(Now& n, float t) {
    const float on = carries(t), fade = std::exp(-t/KEEPS);
    for (int i = 0; i < ALL; i++) { n.both[i] = (n.both[i]+on*n.doubt_v[i])*fade; n.doubt_v[i] *= fade*fade; }
}
static void as_it_comes(Mind& m, const Self& s, const TeamPlan& team, const Now& n, float now) {
    const float t = n.t_me; const Point at = n.mine, soon_after = ball_ahead(m.sees, t+.1f, s.rated.anticipation); const float over = std::max(t, .3f), spare = t-soon(s.x, s.y, s.vx, s.vy, at.x, at.y, s.legs.top, s.legs.accel), still = 1-clamp(spare/.3f, 0, 1), vx = (at.x-s.x)/over*still, vy = (at.y-s.y)/over*still;       // there in good time, he waits for it
    const Scene c = moment(m, n, s.me, t, s.me, at, t); Now there = n; std::copy(c.x, c.x+ALL, there.x); std::copy(c.y, c.y+ALL, there.y); std::copy(c.vx, c.vx+ALL, there.vx); std::copy(c.vy, c.vy+ALL, there.vy); std::copy(c.unsure, c.unsure+ALL, there.doubt);
    rebase_motion_uncertainty(there, t);
    Self me = s; me.x = at.x; me.y = at.y; me.vx = there.vx[s.me] = vx; me.vy = there.vy[s.me] = vy; me.can_touch = true; there.doubt[s.me] = there.both[s.me] = there.doubt_v[s.me] = 0;
    Mind l = m; l.sees.ball_x = at.x; l.sees.ball_y = at.y; l.holder = s.me; l.got_at = now+t; if (l.side_on_ball != 1) l.side_on_ball = 1, l.turned_over_at = now+t;
    const float bx = (soon_after.x-at.x)/.1f-vx, by = (soon_after.y-at.y)/.1f-vy, fast = std::sqrt(bx*bx+by*by)+1e-3f; const Coming how{-bx/fast, -by/fast, touch_off(s.rated.first_touch)*fast/LEAVES};      // he watches it in
    l.had_it = true; l.doing = m.first; l.chosen_at = m.first_at+t; l.doubt = m.first_doubt; l.doubted_at = m.first_doubted_at+t;
    if (m.first.kind == Kind::go) l.doing = {Kind::carry, int8_t(s.me), at.x, at.y, 1, 0, 0, 0, 0};        // a ball is there to be brought down unless something makes that look wrong: the same doubt it takes to change his mind about anything (choose)
    with_it(l, me, team, there, now+t, nullptr, &how); std::copy(l.matters, l.matters+ALL, m.matters);
    m.first_doubt = l.doubt; m.first_doubted_at = now; if (l.doing.kind == Kind::carry) l.doing.kind = Kind::go;
    if (l.doing.kind != m.first.kind || l.doing.who != m.first.who) m.first_at = now;
    m.first = l.doing;
}

bool think(Mind& m, const Self& s, const TeamPlan& team, float now, Shout& shout, Notes* notes, bool explains) {
    ++m.choices; shout = {}; Picture& p = m.sees; const float ago = now-p.ball_at;       // how long since the ball picture was last updated
    carry_ball(p, now, s.rated.anticipation); Now n; place_everyone(m, s, team, now, n);
    int holder = NOBODY; const float unsure = ball_doubt(p, now); float near = 1;
    if (p.in_hands != NOBODY) holder = p.in_hands; else if (p.restart) holder = p.taker;
    else if (p.ball_z < 1.4f) for (int i = 0; i < ALL; i++) if (p.playing[i] && i != s.me) { float d = far(n.x[i], n.y[i], p.ball_x, p.ball_y); d /= 1.4f+std::min(1.5f, std::sqrt(unsure+n.doubt[i])); if (d < near && std::hypot(p.ball_vx-n.vx[i], p.ball_vy-n.vy[i]) < 3.5f) near = d, holder = i; }        // he can't be sure to the metre from far off
    // Between two touches it is still his: whoever had it keeps it in the others' eyes for as long as he would be first to it again,
    // going by how he, everyone else and the ball are moving. That names the next man to have it 97.7% of the time in seven real matches (practice/RESULTS.md).
    if (holder == NOBODY && !p.restart && m.holder != NOBODY && m.holder != s.me && p.playing[m.holder] && p.ball_z < 1.4f) {
        float his = 99, other = 99;
        for (int i = 0; i < ALL; i++) if (p.playing[i]) { float& t = i == m.holder ? his : other; t = std::min(t, soon(n.x[i], n.y[i], n.vx[i]-p.ball_vx, n.vy[i]-p.ball_vy, p.ball_x, p.ball_y, ORDINARY.top, ORDINARY.accel)); }
        if (his < other) holder = m.holder;
    }
    if (s.can_touch) holder = s.me;
    int side = holder == NOBODY ? m.side_on_ball : holder < SIDE ? 1 : -1;
    drifts_off(m, 3.4641f*(chance(m, Draw::lapse)-.5f)); watch(m, s, n.x, n.y, n.doubt, now);
    bool news = !m.started || holder != m.holder && (holder == s.me || m.holder == s.me || side != m.side_on_ball) || p.ball_new;
    // A mate has just played it: who was past the line then, as far as he can tell? They may not touch it, until somebody else has it or there is a restart. A ball that only comes off a man changes nothing (Law 11).
    if (holder != NOBODY || p.restart || p.ball_new && m.holder != NOBODY) for (float& b : m.beyond) b = 0;
    if (holder == NOBODY && p.ball_new && m.holder != NOBODY && m.holder < SIDE && !p.restart) {
        float then[ALL], doubt; for (int i = 0; i < ALL; i++) then[i] = n.x[i]-n.vx[i]*ago;       // where they were when it was struck, not where they are now that he has taken it in
        const float line = last_line(then, p.ball_x-p.ball_vx*ago, 0, n.doubt, &doubt)+.3f; for (int i = 0; i < SIDE; i++) if (i != m.holder && p.playing[i]) m.beyond[i] = 1-may_play(line-then[i], doubt+(i == s.me ? 0 : n.doubt[i]));
    }
    if (holder != NOBODY) m.last = holder;
    if (side != m.side_on_ball) { m.side_on_ball = side; m.turned_over_at = now; }
    if (p.ball_new || holder != NOBODY) p.calls = NOBODY;       // that shout was for another ball
    const bool new_ball = p.ball_new; m.holder = holder; p.ball_new = false; bool look_again = p.surprised; p.surprised = false;
    if (!news && !look_again && now < m.think_at) return false;
    if (news) m.doubt = W.sure;                               // something happened: he looks at it afresh
    race(m, s, n, now, new_ball);
    if (holder == NOBODY && m.side_on_ball == 0) m.side_on_ball = std::min(n.first_me, n.first_mates) < n.first_them ? 1 : -1;
    p.ball_met = holder == NOBODY ? now+std::min({n.t_me, n.t_mates, n.t_them})-.3f : now;
    { const Point p = belongs(m, s, team, n, m.side_on_ball > 0); m.place_x = p.x; m.place_y = p.y; }
    if (notes) {
        *notes = Notes{}; notes->holder = holder; notes->ball_x = p.ball_x; notes->ball_y = p.ball_y; notes->look_x = m.look_x; notes->look_y = m.look_y;
        for (int i = 0; i < ALL; i++) notes->playing[i] = p.playing[i], notes->x[i] = n.x[i], notes->y[i] = n.y[i], notes->age[i] = i == s.me ? 0 : now-p.clear[i], notes->unsure[i] = std::sqrt(n.doubt[i]), notes->sight[i] = p.sight[i];
        notes->unsure[ALL] = std::sqrt(unsure); notes->sight[ALL] = p.sight[ALL]; notes->ball_age = now-p.ball_seen; notes->looks_at = m.looks_at; notes->takes_in = takes_in(s, p.pressed, m.adrift); notes->wandered = wandered(s, m.adrift);
    }
    what_matters(m, s, n);
    if (holder == s.me) with_it(m, s, team, n, now, notes); else without_it(m, s, team, n, now, shout, notes, explains);
    if (holder == NOBODY && !p.restart && m.doing.kind == Kind::win && n.t_me < SOON && n.first_me < n.first_mates) { if (n.t_me > SWINGS) as_it_comes(m, s, team, n, now); } else m.first = {}, m.first_at = now, m.first_doubt = 0, m.first_doubted_at = now;
    if (notes) std::copy(m.matters, m.matters+ALL+1, notes->matters), notes->comes = m.comes;
    m.started = true; m.had_it = holder == s.me;
    m.think_at = now+(holder == s.me ? .25f : .35f+(far(s.x, s.y, p.ball_x, p.ball_y) > 35 ? .25f : 0))+.2f*chance(m, Draw::cadence);
    return true;
}
}
