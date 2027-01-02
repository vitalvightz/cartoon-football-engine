#include "worth.hpp"
#include "sight.hpp"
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
// Where a keeper stands: on the line from the ball to the middle of his goal, further out the further off the ball is, and 5 m more when his side has it.
// Measured in seven real matches: within .6 m of that line for a ball in the last 25 m, 3 m out when it is near, 5 m at 30 m, 21 m at 90 m (practice/real.py).
Point keeps_goal(float bx, float by, bool ours) {
    float d = std::max(1.f, far(bx, by, 0, MIDDLE)), out = std::min(d*.6f, 3+.07f*std::min(d, 30.f)+.28f*std::max(0.f, d-30)+(ours ? 5.5f : 0)); return {std::max(.5f, bx/d*out), MIDDLE+(by-MIDDLE)/d*out};
}

// Fitted to 107 real shots: agrees with a professional chance model (r = .73) at every distance (practice/README.md).
constexpr float SHOT_RANGE = 38;
// Existing shot protection is a smooth probability of a keeper reaching a ray.
// Evaluate it over uncertain position rather than treating the forecast mean as certain.
// Integral of a normal over a finite interval; opposite tails avoid cancellation.
static double normal_part(double from, double to) {
    constexpr double inv_sqrt2 = .7071067811865475244;
    if (from >= 0) return .5*(std::erfc(from*inv_sqrt2)-std::erfc(to*inv_sqrt2));
    return .5*(std::erfc(-to*inv_sqrt2)-std::erfc(-from*inv_sqrt2));
}
static double keeper_width(double along) { return 1+std::clamp((along/24-.24)*6, 0., 1.6); }
// The old logistic kernel is P(radius >= |offset|), with a logistic radius
// centred on the existing reach and scale .5 m. Integrate the probability
// of being inside each radius. Two-point Gauss-Legendre on either side of
// and across the mean offset's one-SD band resolves the sharp transition
// continuously even as the positional variance approaches zero.
static double uncertain_width(double off, double cover, double sd) {
    auto cdf = [](double x) { return 1/(1+std::exp(-x/.5)); };
    const double u[] = {cdf(-cover), cdf(std::max(0.,off-sd)-cover), cdf(off+sd-cover), 1};
    double sum = 0;
    for (int i=0; i<3; ++i) {
        const double half = (u[i+1]-u[i])*.5, mid = (u[i+1]+u[i])*.5;
        if (half <= 0) continue;
        for (double q : {mid-half/std::sqrt(3.), mid+half/std::sqrt(3.)}) {
            const double radius = cover+.5*std::log(q/(1-q));
            sum += half*normal_part((-radius-off)/sd,(radius-off)/sd);
        }
    }
    return sum;
}
// Keep the fitted stationary dive envelope. Only the difference between
// moving and stationary legs changes its centre and width; do not give a
// running keeper a second full allowance of running distance.
struct KeeperReach { double centre, width; };
static KeeperReach keeper_reach(double along, double len, double forward, double lateral) {
    const double has = std::min((len+1)/24, std::max(0.,along)/(24-std::clamp(forward,-double(ORDINARY.top),double(ORDINARY.top))));
    const double width = keeper_width(24*has);
    if (lateral == 0) return {0,width};
    const float reaction = std::min(float(has),.24f), after = std::max(0.f,float(has)-reaction);
    const float observed = float(lateral)*std::exp(-reaction/KEEPS), coast = float(lateral)*carries(reaction);
    float right=0,left=0,rest=0, vr=observed, vl=-observed, vz=0;
    for(int i=0;i<3;++i) {
        run_on(after/3,ORDINARY,ORDINARY.top,vr,right);
        run_on(after/3,ORDINARY,ORDINARY.top,vl,left);
        run_on(after/3,ORDINARY,ORDINARY.top,vz,rest);
    }
    return {coast+(right-left)*.5f,std::max(0.,width+(right+left)*.5-rest)};
}
// Use the same longitudinal uncertainty intervals and lateral integration.
// For a moving keeper the changing reach within each interval is represented
// by the conditional mean crossing time, just as for the old growing width.
static double uncertain_keeper(double along, double off, double len, double sd, double forward = 0, double lateral = 0) {
    const double end = len+1, speed=24-std::clamp(forward,-double(ORDINARY.top),double(ORDINARY.top));
    const double edge[] = {.3, std::min(end,speed*.24), std::min(end,speed*(.24+1.6/6)), end};
    double sum = 0;
    for (int i=0; i<3; ++i) {
        if (edge[i+1] <= edge[i]) continue;
        const double lo=(edge[i]-along)/sd, hi=(edge[i+1]-along)/sd;
        const double mass=normal_part(lo,hi); if (mass <= 0) continue;
        double at=(edge[i]+edge[i+1])*.5;
        if (i==1 || forward != 0 || lateral != 0) at=std::clamp(along+sd*(std::exp(-.5*lo*lo)-std::exp(-.5*hi*hi))*.3989422804014326779/mass,edge[i],edge[i+1]);
        const KeeperReach r=keeper_reach(at,len,forward,lateral);
        sum+=mass*uncertain_width(std::fabs(off+r.centre),r.width,sd);
    }
    return std::clamp(sum,0.,1.);
}
// The scene may already include the initial preparation preview. Turning
// and the backswing overlap, so only the remaining time is forecast.
static void shot_release(const Scene& s, float x, float y, float tx, float ty, float prepared,
    float& kx,float& ky,float& vx,float& vy,float& variance) {
    if (prepared < 0 || s.safe || s.holder < 0 || s.holder >= SIDE || kx < -50) return;
    const float dx=tx-x,dy=ty-y,d=std::sqrt(dx*dx+dy*dy)+.1f;
    const float turn=gets_round(s.vx[s.holder],s.vy[s.holder],dx/d,dy/d);
    const float t=std::max(0.f,std::max(SWINGS,turn)-prepared);
    if (t == 0) return;
    const float on=carries(t);
    const Point expected=keeps_goal(LONG-x,y,false);
    kx=clamp(kx+vx*on,0,LONG);ky=clamp(ky+vy*on,0,WIDE);
    keeper_recover(kx,ky,LONG-expected.x,expected.y,vx,vy,t,on);
    vx*=std::exp(-t/KEEPS);vy*=std::exp(-t/KEEPS);
    variance+=strays_by(t);
}
static float shot_at(const Scene& s, float x, float y, float finishing, float hurry, float* at, int end, KeeperShotCache* memo = nullptr, float prepared = -1) {
    float d = far(x, y, LONG, MIDDLE); if (at) *at = MIDDLE; if (d > SHOT_RANGE) return 0;
    float angle = .12f+.24f*(1-finishing)+.10f*hurry, best = 0;       // how far a shot in a match strays: a moving ball, a run, a man on him
    const bool keeper_present = s.x[SIDE] > -50;
    bool reuse = false;
    if (memo && keeper_present) {
        const float key[] = {x,y,s.x[SIDE],s.y[SIDE],s.unsure[SIDE],s.vx[SIDE],s.vy[SIDE],prepared,s.holder >= 0 ? s.vx[s.holder] : 0,s.holder >= 0 ? s.vy[s.holder] : 0,float(s.safe)};
        reuse = memo->valid && std::equal(key,key+11,memo->key);
        if (!reuse) { std::copy(key,key+11,memo->key); std::fill(memo->open,memo->open+4,1.f); memo->valid = true; }
    }
    int which=0;
    for (float aim : {-2.9f, -1.4f, 1.4f, 2.9f}) {
        const int lane=which++;
        float ty = MIDDLE+aim, dx = LONG-x, dy = ty-y, len = std::sqrt(dx*dx+dy*dy)+1e-3f;
        float spread = angle*d*std::min(4.f, len/std::max(dx, 1.f));        // from the side the goal is narrow
        float wide = (POST-std::fabs(aim))/spread, inside = (POST+std::fabs(aim))/spread;
        float target = clamp(1/(1+std::exp(-1.7f*wide))+1/(1+std::exp(-1.7f*inside))-1, 0, 1)/(1+.25f*angle*angle*d*d);       // or over the bar
        float open = 1;
        for (int i = SIDE; i < end; i++) {
            float along = ((s.x[i]-x)*dx+(s.y[i]-y)*dy)/len, off = std::fabs((s.x[i]-x)*dy-(s.y[i]-y)*dx)/len;
            if (i == SIDE && keeper_present) {
                if (reuse) { open *= memo->open[lane]; continue; }
                float kx=s.x[i],ky=s.y[i],vx=s.vx[i],vy=s.vy[i],variance=s.unsure[i];
                if (s.safe) vx=vy=0; // restart picture already assumes the keeper is set
                shot_release(s,x,y,LONG,ty,prepared,kx,ky,vx,vy,variance);
                const double forward=(vx*dx+vy*dy)/len,lateral=(vx*dy-vy*dx)/len;
                const double a=((kx-x)*dx+(ky-y)*dy)/len, o=((kx-x)*dy-(ky-y)*dx)/len;
                float keeps_out=1;
                if (variance > 0) {
                    const double sd=std::sqrt(double(variance))*(len-1e-3f)/len;
                    if (sd > 0) keeps_out=1-.8f*float(uncertain_keeper(a,o,len,sd,forward,lateral));
                } else if (a >= .3 && a <= len+1) {
                    if (forward == 0 && lateral == 0) {
                        const float has=float(a)/24;
                        const float width=1.f+clamp((has-.24f)*6,0,1.6f);
                        keeps_out=1-.8f/(1+std::exp((std::fabs(float(o))-width)/.5f));
                    } else {
                        const KeeperReach r=keeper_reach(a,len,forward,lateral);
                        keeps_out=1-.8f*float(1/(1+std::exp((std::fabs(o+r.centre)-r.width)/.5)));
                    }
                }
                if (memo) memo->open[lane]=keeps_out;
                open*=keeps_out; continue;
            }
            if (along < .3f || along > len+1) continue;
            float has = along/24;                                       // s before it is level with him
            float covers = i == SIDE ? 1.f+clamp((has-.24f)*6, 0, 1.6f) : .5f+clamp((has-NOTICE)*2, 0, .8f);
            open *= 1-(i == SIDE ? .8f : .7f)/(1+std::exp((off-covers)/(i == SIDE ? .5f : .3f)));
        }
        if (target*open > best) { best = target*open; if (at) *at = ty; }
    }
    return best;
}
float shot(const Scene& s, float x, float y, float finishing, float hurry, float* at) {
    return shot_at(s, x, y, finishing, hurry, at, ALL);
}
float Moment::shooting(float finishing, float hurry, float* at) const {
    return shot_at(s,s.ball_x,s.ball_y,finishing,hurry,at,ALL,&keeper_shot,PREPARE-prepare);
}

// Relative shot danger compared with the keeper already implicit in the fitted
// near-goal possession value. Only the keeper differs; outfield cover is
// accounted for in costs(), not counted again here.
static float keeper_exposure(float x, float y, float kx, float ky) {
    Scene view{};
    const Point ref = keeps_goal(x, y, false);
    view.x[SIDE] = LONG-ref.x; view.y[SIDE] = WIDE-ref.y;
    const float usual = shot_at(view, LONG-x, WIDE-y, .75f, 0, nullptr, SIDE+1);
    if (usual <= 0) return 1;
    view.x[SIDE] = LONG-kx; view.y[SIDE] = WIDE-ky;
    return shot_at(view, LONG-x, WIDE-y, .75f, 0, nullptr, SIDE+1)/usual;
}
float last_line(const float* x, float ball, int with, const float* unsure, float* doubt) {
    float last = -1, second = -1; int a = NOBODY, b = NOBODY;
    for (int i = SIDE-with; i < SIDE-with+SIDE; i++) if (x[i] > -50) { const float d = with ? LONG-x[i] : x[i]; if (d > last) second = last, b = a, last = d, a = i; else if (d > second) second = d, b = i; }
    const float line = std::max(std::max(second, with ? LONG-ball : ball), LONG/2); if (doubt) *doubt = unsure && b != NOBODY && second >= line ? unsure[b] : 0; return line;
}
float offside_line(const Scene& s, float* doubt) { return last_line(s.x, s.ball_x, 0, s.unsure, doubt)+.3f; }
Scene other_side(const Scene& s) {
    Scene o; o.holder = NOBODY; o.safe = false; o.late = s.late; o.stays = s.stays; o.since = s.since; o.ball_x = LONG-s.ball_x; o.ball_y = WIDE-s.ball_y;
    for (int i = 0; i < ALL; i++) { int j = (i+SIDE)%ALL; o.x[i] = s.x[j] > -50 ? LONG-s.x[j] : s.x[j]; o.y[i] = WIDE-s.y[j]; o.vx[i] = -s.vx[j]; o.vy[i] = -s.vy[j]; o.unsure[i] = s.unsure[j]; }
    return o;
}

// How long one man has to spare, s, to get in the way between (px, py) and the goal at `goal` before the one with the ball is there.
static inline float spare(float x, float y, float px, float py, float goal, float dir) {
    float dx = goal-9*dir-px, dy = (MIDDLE-py)*.8f, d = std::sqrt(dx*dx+dy*dy), ahead = -9;
    dx = dx*dir > 0 ? dx : 0;
    for (float f : {.3f, .65f, 1.f}) { float ex = px+dx*f-x, ey = py+dy*f-y, a = (1.5f+f*d)*.14f-std::sqrt(ex*ex+ey*ey)*.13f; ahead = a > ahead ? a : ahead; }
    return ahead;
}
// Delay. The chance he can be in front of a man who has the ball at (px, py), so many seconds from now: then the ball hardly comes on, and everyone else gains
// that time to get back. In four real matches the ball came 7.1 m nearer in 3 s with nobody able to get in front and .3 m with somebody there: DELAY s lost.
// Turnover. The man who wins it has to settle it and look up, and the side that lost it uses that time to get back. Without it a ball lost near his own goal looked three
// to five times as dear as it was in real matches. Fitted to four of them (anything over 1.5 s did about as well); on the other three 1.5 s was best.
constexpr float SETTLES = 1.5f;
// Getting back. Nobody stands and watches: a man who is beaten turns and runs, and what he makes up on where he was drifting to grows with the square of the time. Measured
// over 3,247 passes, the same in the four matches and the three kept aside: .05 s in .8 s, .15 in 1.4, .3 in 2, .8 in 3. It is what a long ball really buys.
constexpr float GETS_BACK = .09f, LONGEST = 3.5f;
// Winning it straight back. A ball lost with mates close by is often ours again within 5 s: .27 of 1,627 real ones with nobody close, .43 usually, .59 with several. Each man who can be at the ball by
// CLOSE s after it is lost makes it that much less likely to stay lost. Fitted to four matches it tells better on the three kept aside than what is usual, and the other way round. What it is worth then is AGAIN of having it where it was lost: it comes back some 15 m further down
// and is soon lost once more (918 real ones, docs/TESTING_STANDARD.md, L1 to L8).
constexpr float STAYS_LOST = .9f, USUALLY_STAYS_LOST = .565f, WINS_BACK = .15f, CLOSE = 2.5f, AGAIN = .4f;      // with nobody close; on average; how much each man takes off it; s; share
static inline float side_of(float place) { return 1/std::sqrt(1+.4f*place); }       // nor, near the edge, which side of the ball that man will be: spare() takes .13 s for a metre, and is .2 s out by itself
static inline float gets_back(float t) { t = t < LONGEST ? t : LONGEST; return GETS_BACK*t*t; }
// Being in front of a man who comes at you is not standing where he is about to be: he is past in a moment, unless you are going back with him. So what counts is whether you can be in front of where he will be
// in MEETS s. That tells how far the ball really came on in 1.4 s twice as well as where he is now (2,303 moments of seven matches, fitted to four, as good on the other three). A real man who goes in
// fast is passed more often: from 3 to 5 m off, .97 are still goal side 1.4 s later if they were backing off, .68 if they came at over 16 km/h.
constexpr float MEETS = .6f, IN_TIME = 1;      // s; s he may still need
constexpr float DELAY = 2.9f, FRONT = 2, STEP_IN = .6f;     // s; m from the ball; s he may still need when the ball gets there
static inline float call(float place) { return 1/std::sqrt(1+place/(UNSURE*UNSURE*RUNS*RUNS)); }      // how fine a race with a man he can still call, not knowing where that man is
static inline float in_front(float x, float y, float vx, float vy, float px, float py, float goal, float left, float sure) {
    float dx = goal-px, dy = MIDDLE-py, f = FRONT/(std::sqrt(dx*dx+dy*dy)+.1f); return likely((left+STEP_IN-soon(x, y, vx, vy, px+dx*f, py+dy*f, ORDINARY.top, ORDINARY.accel))*sure);
}
float in_his_way(float x, float y, float vx, float vy, float unsure, float px, float py, float goal) { return in_front(x, y, vx, vy, px, py, goal, 0, call(unsure)); }
// What a man free on the ball is worth to his side, in goals before they lose it: by how far the goal is and how many can still get in the way.
// Near the goal it is fitted to 4,831 moments of four real matches, and checked on 4,881 of three others (practice/RESULTS.md): each man fewer in the way is worth about a quarter more.
// Far from it goals are too rare to tell him anything, so there it is how often the attack gets to the box, at .038 goals each: .0133, a third less for each 43 m further off, not the same all over his own half.
// The last term is an estimate, for a man clean through: too rare there to measure.
// Far from goal what counts is who is beaten now: a man who only just gets back in the way holds an attack up little. Of the ways to count them (6,184 real moments over 35 m out, four matches), men with 1.5 s to spare told best
// whether the box was reached within 30 s, in the three matches kept aside too; each one less makes it a tenth likelier. Counting everybody who could still be there in time, a ball 15 to 30 m up looked worth no more than one sideways: in real matches it is worth twice as much.
// With somebody in front of him the others gain time (Delay) out here as well: counted that way they tell it better still, in both halves of the matches (docs/TESTING_STANDARD.md, AA1 to AA9). Without it he ran straight at whoever stood there.
constexpr float IN_GOOD_TIME = 1.5f, EACH_MAN = .1f, USUAL = 9;      // s; share; men
static inline float having_it(float in_way, float to_goal, float near_goal, float in_good_time = USUAL, float exposure = 1) { return .0133f*std::exp(-to_goal/105+EACH_MAN*(USUAL-in_good_time))+exposure*(.36f*near_goal/(1+std::exp(-.79f+.0845f*to_goal+.21f*in_way-2.2f*std::exp(-2*in_way)))); }

// How fast a ball along the ground covers so many metres: 9 m/s for a short one, 13 for a long one, as measured in real matches (real.py).
static inline float pace(float d) { return std::min(13.2f, 6.7f+.31f*d); }
// A ground pass cannot reach the existing shot range if even its maximum
// travel in this horizon falls short. No need to build a launch then.
bool pass_can_reach_shot(float x, float y, float seconds) {
    return far(x, y, 0, MIDDLE) <= SHOT_RANGE+pace(LONG)*seconds;
}

// How far a pass that long strays, m, as match/bounded.py has it.
static inline float strays(float d, bool air, float passing, float hurry) { return d*(air ? .025f+.10f*(1-passing)+.06f*hurry : .008f+.035f*(1-passing)+.012f*hurry); }

float Moment::round_to(float x, float y) const { if (s.holder < 0 || s.safe) return 0; float dx = x-s.ball_x, dy = y-s.ball_y, d = std::sqrt(dx*dx+dy*dy)+.1f; return gets_round(s.vx[s.holder], s.vy[s.holder], dx/d, dy/d); }
// A full scene has two destinations per receiver, each used by both flights.
// Pack them once for all players. Round up to whole vectors so fast-math
// uses the same arithmetic even for the last open-ground destinations.
struct Moment::Targets {
    static constexpr int count = (ROLLS + WAYS-CARRY + 7)/8*8;
    static constexpr int offset = WAYS-count;
    float x[count], y[count];

    explicit Targets(const Moment& m) {
        for (int g = 0; g < ROLLS; ++g) {
            const int w = g/2*EACH+g%2;
            x[g] = m.tx[w]; y[g] = m.ty[w];
        }
        for (int g = ROLLS; g < CARRY-offset; ++g) x[g] = y[g] = 0;
        for (int w = CARRY; w < WAYS; ++w) {
            x[w-offset] = m.tx[w]; y[w-offset] = m.ty[w];
        }
    }

    template<class F> void fill(float* out, F value) const {
        float result[count];
        for (int g = 0; g < count; ++g) result[g] = value(x[g], y[g]);
        for (int w = CARRY; w < WAYS; ++w) out[w] = result[w-offset];
        for (int j = 0; j < SIDE; ++j) {
            const float a = result[2*j], b = result[2*j+1];
            out[EACH*j] = out[EACH*j+2] = a;
            out[EACH*j+1] = out[EACH*j+3] = b;
        }
    }
};

void Moment::goals(int from, int to) { for (int w = from; w < to; w++) { const float x = tx[w], y = ty[w], off = (y-MIDDLE)*(y-MIDDLE)*.64f; for (int g = 0; g < 2; g++) { const float d = std::sqrt((g ? x-9 : LONG-9-x)*(g ? x-9 : LONG-9-x)+off); goal_far[g][w] = d; goal_near[g][w] = std::exp(-d/80); } } }
void Moment::ways_to(int j, Undo* undo) {
    costed = false;
    if (undo) { undo->costs = true; for (float* a : {tx, ty, takes, comes, there, his, long_, loft, out}) undo->keep(a+j*EACH, EACH); for (int q = 0; q < STEPS; q++) for (float* a : {px[q], py[q], when[q]}) undo->keep(a+j*2, 2); undo->keep(gets[j]+GROUND, WAYS-GROUND); }
    float bx = s.ball_x, by = s.ball_y; bool can = onside[j] = s.x[j] <= line; can = can && j != s.holder && s.x[j] > -50;
    const float initial = far(bx, by, s.x[j], s.y[j]), first = round_to(s.x[j], s.y[j]);
    const float t = .3f+first+initial/pace(initial);
    for (int k = 0; k < EACH; k++) {
        const int w = j*EACH+k;
        const bool air = k > 1;
        // Lofted passes follow the same two destinations as their ground counterparts.
        if (air) {
            tx[w] = tx[w-2]; ty[w] = ty[w-2];
            long_[w] = long_[w-2]; comes[w] = comes[w-2];
        } else {
            tx[w] = clamp(s.x[j]+s.vx[j]*t*.7f+(k&1)*8, 1, 104);
            ty[w] = clamp(s.y[j]+s.vy[j]*t*.7f, 1, 67);
            long_[w] = far(bx, by, tx[w], ty[w]);
            comes[w] = soon(s.x[j], s.y[j], s.vx[j], s.vy[j], tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
        }
        const float d = long_[w], his_t = comes[w];
        on[w] = can && d > 3 && !(air && d < 16); float speed = air ? 17.f : pace(d);
        const float release = prepare+first, flight = d/speed;
        takes[w] = release+flight+(air ? .5f : 0);
        there[w] = std::max(takes[w], his_t); loft[w] = air; const float off = std::hypot(strays(d, air, passing, 0), unclean*d), o = air ? out_by(takes[w], off*off) : std::sqrt(UNSURE*UNSURE+off*off/(RUNS*RUNS)); out[w] = o*o; his[w] = air ? likely(takes[w]-his_t, o) : 1;     // along the ground a mate who is late, or a pass that strays, loses nothing by itself: the ball runs on and he picks it up, unless somebody else is there
        if (!air) for (int q = 0; q < STEPS; q++) { float f = float(q+1)/(STEPS+1); px[q][j*2+k] = bx+(tx[w]-bx)*f; py[q][j*2+k] = by+(ty[w]-by)*f; when[q][j*2+k] = release+f*d/speed; }
    }
    if (undo) { const int from = j/2*2*EACH; for (int g = 0; g < 2; g++) undo->keep(goal_far[g]+from, 2*EACH), undo->keep(goal_near[g]+from, 2*EACH); goals(from, from+2*EACH); }      // without one, whoever asked does all of them at once
    float x = s.x[j], y = s.y[j], vx = s.vx[j], vy = s.vy[j], no = can && j ? 0 : 20, *g = gets[j];
    for (int w = GROUND; w < WAYS; w++) g[w] = no+soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
}
void Moment::open_ground(int i, int from, int to) { for (int w = from; w < to; w++) stops[i][w] = 1-.95f*likely(there[w]-NOTICE-room[i][w]); }      // a ball into open ground: whoever is there first
void Moment::first_there(Undo* undo) {
    if (undo) undo->keep(there+GROUND, WAYS-GROUND), undo->keep(his+GROUND, WAYS-GROUND);
    float best[WAYS]; for (int w = GROUND; w < WAYS; w++) best[w] = 20;
    for (int j = 0; j < SIDE; j++) for (int w = GROUND; w < WAYS; w++) best[w] = gets[j][w] < best[w] ? gets[j][w] : best[w];
    float was[WAYS]; if (undo) std::copy(there+GROUND, there+WAYS, was+GROUND);
    for (int w = GROUND; w < WAYS; w++) { there[w] = best[w] > takes[w] ? best[w] : takes[w]; his[w] = likely(takes[w]+1-best[w]); }
    if (undo) for (int from = GROUND, to; from < WAYS; from = to) {        // one man's move seldom changes who is first in more than a few places
        to = std::min(from+8, WAYS); bool same = true; for (int w = from; w < to; w++) same &= there[w] == was[w]; if (same) continue;
        for (int i = 0; i < SIDE; i++) undo->keep(stops[i]+from, to-from), open_ground(i, from, to);
    }
}
// Being able to reach a pass is not cutting it out: it has to be read, and met at speed. Of the opponents with time to get to the ball's path, 11% did with up to .2 s to spare, 19% with
// .5 s, a third with over 1 s: 1,200 passes along the ground in seven real matches. Fitted to four; on the other three it is off by less than half as much as taking them for nearly sure to (RESULTS.md).
constexpr float CUTS_OUT = .30f, CLEAR = .12f;
// But a man the ball is played straight at has nothing to read and nowhere to run: it hits him. So what counts there is only whether he will be standing in its way when it comes by, as far as can be told: well for a man
// at arm's length, less and less for one further off. Of real passes with somebody within .8 m of their way and 2 m of the ball .42 came off (31), and he expected .76 (docs/TESTING_STANDARD.md, V1 to V7).
constexpr float BODY = .3f, SEEN = .02f, STANDS_IN = 10, OVER = 4;       // m from his middle to the ball's when they touch; m^2: how far out anybody is about a man right in front of him (estimate); m: further off than this he can't tell where that man will be well enough for it to come to more than CUTS_OUT; m: a high ball leaves at 26 degrees, and is over a man's head from here on
static inline float in_its_way(float aside, float place) { const float k = 1.7f/std::sqrt(place); return 1/(1+std::exp((aside-BODY)*k))-1/(1+std::exp((aside+BODY)*k)); }
static inline float body_hit(float aside, float unsure, float t) { return in_its_way(aside, unsure+strays_by(t > 0 ? t : 0)+SEEN); }
float Moment::clearance_spread(float distance) const { return std::hypot(strays(distance, false, passing, hurried()), unclean*distance); }
// A nearby body may stop the ball before the first sampled loose-ball reach.
float Moment::release_block(int i, Point direction, float speed, float turn, float distance, Point& at, float& when) const {
    const int j = SIDE+i; const float x = s.x[j]-s.ball_x, y = s.y[j]-s.ball_y;
    if (x*x+y*y >= STANDS_IN*STANDS_IN) return 0;
    const float along = x*direction.x+y*direction.y;
    if (along <= 0 || along >= distance) return 0;
    when = turn+.15f+along/speed;
    const float aside = std::fabs((x+s.vx[j]*when)*direction.y-(y+s.vy[j]*when)*direction.x);
    at = {s.ball_x+along*direction.x, s.ball_y+along*direction.y};
    return body_hit(aside, s.unsure[j], when);
}
void Moment::opponent(int i, int from, int to, const Targets* targets) {
    const float x = s.x[SIDE+i], y = s.y[SIDE+i], vx = s.vx[SIDE+i], vy = s.vy[SIDE+i]; float *st = stops[i], *ro = room[i], *be = behind[i], *ho = holds[i];
    const float sure = call(s.unsure[SIDE+i]), place = s.unsure[SIDE+i]/(RUNS*RUNS);       // the less he knows where that man is, the less he can say about a race with him
    if (targets) targets->fill(ro, [&](float px, float py) {
        return soon(x, y, vx, vy, px, py, ORDINARY.top, ORDINARY.accel);
    });
    else for (int w = from; w < to; w++) ro[w] = soon(x, y, vx, vy, tx[w], ty[w], ORDINARY.top, ORDINARY.accel);
    const int mates = to < CARRY ? to : CARRY, a = from/EACH*2, b = mates/EACH*2; float best[ROLLS], over[ROLLS], cut[CARRY];
    for (int g = a; g < b; g++) over[g] = 1, best[g] = there[g/2*EACH+g%2]-NOTICE-ro[g/2*EACH+g%2];
    for (int q = 0; q < STEPS; q++) for (int g = a; g < b; g++) { float e = when[q][g]-NOTICE-soon(x, y, vx, vy, px[q][g], py[q][g], ORDINARY.top, ORDINARY.accel); best[g] = e > best[g] ? e : best[g]; }
    for (int g = a; g < b; g++) best[g] = 1-CUTS_OUT/(1+std::exp(-clamp(best[g]*sure*(1/CLEAR), -30, 30)));
    if ((x-s.ball_x)*(x-s.ball_x)+(y-s.ball_y)*(y-s.ball_y) < STANDS_IN*STANDS_IN) for (int g = a; g < b; g++) {
        const float ux = px[0][g]-s.ball_x, uy = py[0][g]-s.ball_y, d2 = ux*ux+uy*uy+1e-6f, step = when[1][g]-when[0][g], f = ((x-s.ball_x)*ux+(y-s.ball_y)*uy)/d2, t = when[0][g]+(f-1)*step;       // f: how far along he stands, in steps
        const float aside = std::fabs((x+vx*t-s.ball_x)*uy-(y+vy*t-s.ball_y)*ux)/std::sqrt(d2), hit = f > 0 && f < STEPS+1 ? body_hit(aside, s.unsure[SIDE+i], t) : 0; best[g] = 1-hit < best[g] ? 1-hit : best[g]; over[g] = f*f*d2 < OVER*OVER ? 1-hit : 1;
    }
    for (int w = from; w < mates; w++) cut[w] = (w%EACH < 2 ? best : over)[w/EACH*2+w%EACH%2];      // the high ones go the same ways
    // At the end of it there's a race. Along the ground, into space, whoever gets there first. A ball in the air can't be cut out on its way: a mate and an opponent who are both there when it comes
    // down share it, by how sure each is to be in time. Over 210 real ones that is nearer than who is there first (wrong by .61 against .72 in the matches kept aside): with seconds to get there, being first by a little settles nothing.
    for (int w = from; w < mates; w++) {
        const float has = loft[w] > 0 ? takes[w] : comes[w]-NOTICE, wins = 1/(1+std::exp(-clamp((has-ro[w])/std::sqrt(out[w]+place), -30, 30)));
        st[w] = cut[w]*(loft[w] > 0 ? his[w]/(his[w]+wins+1e-6f) : 1-.95f*wins);
    }
    for (int w = CARRY; w < GROUND && w < to; w++) st[w] = 1-.95f/(1+std::exp(-clamp((there[w]-NOTICE-ro[w])*sure*(1/UNSURE), -30, 30)));
    if (to == WAYS) open_ground(i, GROUND, WAYS);
    if (i) {
        if (targets) targets->fill(be, [&](float px, float py) { return spare(x, y, px, py, LONG, 1); });
        else for (int w = from; w < to; w++) be[w] = spare(x, y, tx[w], ty[w], LONG, 1);
        for (int w = from; w < to; w++) ho[w] = in_front(x, y, vx, vy, tx[w], ty[w], LONG, there[w], sure);
        if (to > HERE && s.holder >= 0) ho[HERE] = in_front(x, y, vx, vy, s.ball_x+s.vx[s.holder]*MEETS, s.ball_y+s.vy[s.holder]*MEETS, LONG, IN_TIME-STEP_IN, sure);
    }
    else for (int w = from; w < to; w++) be[w] = -99, ho[w] = 0;
}
void Moment::meets(int i, int w, Point& at, float& when) const {
    at = {tx[w], ty[w]}; when = std::max(takes[w], room[i][w]); if (loft[w] > 0) return; float best = there[w]-room[i][w]; const int g = w/EACH*2+w%EACH%2;
    for (int q = 0; q < STEPS; q++) { float e = this->when[q][g]-soon(s.x[SIDE+i], s.y[SIDE+i], s.vx[SIDE+i], s.vy[SIDE+i], px[q][g], py[q][g], ORDINARY.top, ORDINARY.accel); if (e > best) best = e, at = {px[q][g], py[q][g]}, when = this->when[q][g]; }
}
void Moment::covers(int i, int from, int to, const Targets* targets) {
    const float sure = call(s.unsure[i]);
    if (i && targets) {
        float arrival[WAYS];
        targets->fill(back[i], [&](float x, float y) { return spare(s.x[i], s.y[i], x, y, 0, -1); });
        targets->fill(held_back[i], [&](float x, float y) {
            return in_front(s.x[i], s.y[i], s.vx[i], s.vy[i], x, y, 0, 0, sure);
        });
        targets->fill(arrival, [&](float x, float y) {
            return soon(s.x[i], s.y[i], s.vx[i], s.vy[i], x, y, ORDINARY.top, ORDINARY.accel);
        });
        for (int w = from; w < to; w++)
            left_to_them[i][w] = 1-WINS_BACK*likely((takes[w]+CLOSE-arrival[w])*sure);
    }
    else if (i) for (int w = from; w < to; w++) back[i][w] = spare(s.x[i], s.y[i], tx[w], ty[w], 0, -1), held_back[i][w] = in_front(s.x[i], s.y[i], s.vx[i], s.vy[i], tx[w], ty[w], 0, 0, sure),
        left_to_them[i][w] = 1-WINS_BACK*likely((takes[w]+CLOSE-soon(s.x[i], s.y[i], s.vx[i], s.vy[i], tx[w], ty[w], ORDINARY.top, ORDINARY.accel))*sure);
    else for (int w = from; w < to; w++) back[i][w] = -99, held_back[i][w] = 0, left_to_them[i][w] = 1;
}

void Moment::imagine(const Scene& scene, const Taste& t, float skill, float rough, float preparation) {
    s = scene; taste = t; passing = skill; unclean = rough; prepare = preparation; for (int i = 0; i < ALL; i++) since[i] = i < SIDE ? s.since : 0; float bx = s.ball_x, by = s.ball_y;
    for (int w = GROUND; w < WAYS; w++) {
        int k = w-GROUND; tx[w] = 5.8f+11.67f*(k/5); ty[w] = 6.8f+13.6f*(k%5); on[w] = k < 45 && s.holder >= 0; if (k >= 45) tx[w] = bx, ty[w] = by;
        long_[w] = loft[w] = 0; float d = far(bx, by, tx[w], ty[w]); takes[w] = .3f+round_to(tx[w], ty[w])+d/pace(d);
    }
    line = offside_line(s); for (int j = 0; j < SIDE; j++) ways_to(j, nullptr);
    first_there(nullptr);
    constexpr Point GO[5] = {{8, 0}, {6, 5}, {6, -5}, {0, 7}, {0, -7}};
    for (int w = CARRY; w < GROUND; w++) {
        int k = w-CARRY; on[w] = s.holder >= 0; tx[w] = k < 5 ? clamp(bx+GO[k].x, 1, 104) : bx; ty[w] = k < 5 ? clamp(by+GO[k].y, 1, 67) : by;
        // and how soon he is there with it depends on how he is already going: speed is as much a help this way as it is in the way of a pass behind him
        takes[w] = there[w] = k < 5 && s.holder >= 0 && !s.safe ? .15f+soon(bx, by, s.vx[s.holder], s.vy[s.holder], tx[w], ty[w], WITH_IT*ORDINARY.top, ORDINARY.accel) : 1.4f; his[w] = 1; long_[w] = loft[w] = 0;
    }
    goals(0, WAYS);
    const Targets targets(*this);
    for (int i = 0; i < SIDE; i++) {
        opponent(i, 0, WAYS, &targets);
        covers(i, 0, WAYS, &targets);
        presses(i);
    }
}
void Moment::put_back(Undo& u) {
    while (u.n) { const Undo::Kept& k = u.kept[--u.n]; if (k.at) { u.used -= k.n; Undo::copy(k.at, u.was+u.used, k.n); } else { u.used -= SIDE*EACH; for (int i = 0; i < SIDE; i++) Undo::copy(&k.all[i][k.n], u.was+u.used+i*EACH, EACH); } }
    if (u.costs) costed = u.costs = false;
    if (u.begun) s = u.s, line = u.line, std::copy(u.on, u.on+CARRY, on), std::copy(u.onside, u.onside+SIDE, onside);
    u.begun = false;
}
void Moment::move(int i, float x, float y, float vx, float vy, Undo* undo) {
    if (undo && !undo->begun) undo->begun = true, undo->s = s, undo->line = line, std::copy(on, on+CARRY, undo->on), std::copy(onside, onside+SIDE, undo->onside);
    if (undo) undo->keep(since+i, 1);
    s.x[i] = x; s.y[i] = y; s.vx[i] = vx; s.vy[i] = vy; s.unsure[i] = 0; since[i] = 0;      // where he gets to is known: nothing to add
    if (i >= SIDE) {
        float was = line; line = offside_line(s);           // a defender who steps up, or doesn't, changes who is offside
        if (line != was) { bool changes = false; for (int j = 0; j < SIDE; j++) if (onside[j] != (s.x[j] <= line)) ways_to(j, undo), changes = true; if (changes) first_there(undo); }
        i -= SIDE; if (undo) { for (float* a : {stops[i], room[i], behind[i], holds[i]}) undo->keep(a, WAYS); undo->keep(rush+i, 1); undo->keep(near+i, 1); }
        opponent(i, 0, WAYS); presses(i); }
    else if (i == s.holder) { s.ball_x = x; s.ball_y = y; imagine(Scene(s), taste, passing, unclean, prepare); }
    else { ways_to(i, undo); first_there(undo); if (undo) undo->keep(back[i], WAYS), undo->keep(held_back[i], WAYS), undo->keep(left_to_them[i], WAYS);
        if (undo) for (auto all : {stops, room, behind, holds, back, held_back, left_to_them}) undo->keep_each(all, i*EACH);
        for (int k = 0; k < SIDE; k++) { opponent(k, i*EACH, i*EACH+EACH); covers(k, i*EACH, i*EACH+EACH); } covers(i, 0, WAYS); }
    if (!undo) goals(0, CARRY);
}
// Pressure. The sooner somebody could be on him, the likelier the ball is lost. Measured on 19,881 moments (many a fraction of a second apart) of four real matches: .47 of
// balls are lost within 2.4 s with a man under .4 s away, .24 at .7 to 1 s, .11 at 1.3 to 1.6 s, .02 at 2.1 to 3 s. Three more matches: .45, .16, .10, .01. So a man closing in helps long before he arrives.
constexpr float LOST_USUALLY = .16f;
// Where he can't tell, he goes by what is usual, not by the worst that could be: the man with the ball is hurried about a quarter of the time in real matches, .03 for each opponent. (People lean on
// what is usual just as far as they are unsure of what they see: Koerding & Wolpert 2004.) Only spreading each man out had him hurried .39 of the time 2.4 s ahead, against .24.
constexpr float USUALLY_ON_HIM = .03f;
void Moment::presses(int i) {
    // Keep the scalar estimate for pressure. Vectorised room[HERE] rounds
    // differently under fast-math, enough to change subsequent choices.
    const float t = soon(s.x[SIDE+i], s.y[SIDE+i], s.vx[SIDE+i], s.vy[SIDE+i], s.ball_x, s.ball_y, ORDINARY.top, ORDINARY.accel);
    const float sure = call(s.unsure[SIDE+i]); rush[i] = 1-sure*likely(.75f-t)-(1-sure)*USUALLY_ON_HIM; near[i] = 1-1/(1+std::exp(t/.7f));
}
// And a man with somebody free to give it to is in much less trouble. Fitted to the same four matches; on the other three it is closer than nearness alone (squared error .0805, not .0832).
float Moment::loses(const float* chance) const {
    if (s.safe || s.holder < 0) return 0; float free = 1, out = 0; for (float r : near) free *= r;
    for (int w = 0; w < CARRY; w++) { float c = on[w] && loft[w] == 0 ? chance[w] : 0; out = c > out ? c : out; }      // along the ground: a long ball two men will jump for is no way out of trouble
    return clamp((1-free)*(.45f+1.21f*(1-out))-.027f, 0, .9f)*s.stays;
}
float Moment::hurried() const { if (s.safe || s.holder < 0) return 0; float free = 1; for (float r : rush) free *= r; return 1-free; }
void Moment::weigh(float* chance, float* good, float* harm) const {
    float hurry = hurried(), space[WAYS], early[WAYS], ahead[WAYS], free[WAYS], first[CARRY];
    for (int w = 0; w < WAYS; w++) {
        float off = w < CARRY ? 0 : strays(long_[w], false, passing, hurry);       // a pass that strays only makes the race for it harder to call (out): a ball is lost when somebody is there to take it, not by being a little off
        chance[w] = w < CARRY ? 1 : his[w]/(1+off*off/4); space[w] = 9; early[w] = ahead[w] = 0; free[w] = 1;
    }
    if (s.holder >= 0 && !s.safe) { float doubt; offside_line(s, &doubt); for (int j = 0; j < SIDE; j++) if (onside[j]) { const float sure = may_play(line-s.x[j], s.unsure[j]+doubt); for (int w = j*EACH; w < j*EACH+EACH; w++) chance[w] *= sure; } }      // a flag loses the ball there
    for (int w = 0; w < CARRY; w++) first[w] = 1;
    for (int i = 0; i < SIDE; i++) for (int w = 0; w < CARRY; w++) { float c = stops[i][w]; first[w] = c < first[w] ? c : first[w]; chance[w] *= loft[w] > 0 ? 1 : c; }
    for (int w = 0; w < CARRY; w++) chance[w] *= loft[w] > 0 ? first[w] : 1;      // where it comes down is the same guess for all of them, so more men there aren't more chances to lose it: the first one counts
    for (int i = 0; i < SIDE; i++) for (int w = CARRY; w < WAYS; w++) chance[w] *= stops[i][w];
    for (int i = 0; i < SIDE; i++) for (int w = 0; w < WAYS; w++) { space[w] = room[i][w] < space[w] ? room[i][w] : space[w]; free[w] *= 1-holds[i][w]; }
    for (int i = 0; i < SIDE; i++) { const float t = since[SIDE+i], goes = 1.4f*side_of(s.unsure[SIDE+i]); for (int w = 0; w < WAYS; w++) {
        const float in_time = behind[i][w]+gets_back(t+(w == HERE ? 0 : there[w]))+DELAY*(1-free[w]); early[w] += clamp((in_time-IN_GOOD_TIME)*goes+.5f, 0, 1); ahead[w] += clamp(in_time*goes+.5f, 0, 1); } }
    for (int w = 0; w < WAYS; w++) {
        good[w] = having_it(ahead[w], goal_far[0][w], goal_near[0][w], early[w]);
        if (w < CARRY || w >= GROUND) good[w] *= 1-W.hurried*(1-likely(space[w]-takes[w]-.4f));
    }
    if (!costed) costs();
    for (int w = 0; w < WAYS; w++) harm[w] = cost[w]*(1/USUALLY_STAYS_LOST);
    harm[HERE] = std::fma(cost[HERE], 1/USUALLY_STAYS_LOST, -(AGAIN*(1-kept_from_us)*good[HERE]));      // of all the balls he could imagine, only the one he has is really his to lose: counted for every one of them, balls sure to be lost made any spot with mates about look twice as good as it was
}
void Moment::costs() const {
    float cover[WAYS], loose[WAYS], theirs[WAYS]; for (int w = 0; w < WAYS; w++) cover[w] = 0, loose[w] = 1, theirs[w] = STAYS_LOST;
    for (int i = 0; i < SIDE; i++) for (int w = 0; w < WAYS; w++) { loose[w] *= 1-held_back[i][w]; theirs[w] *= left_to_them[i][w]; }
    for (int i = 0; i < SIDE; i++) { const float u = gets_back(since[i])+SETTLES, comes_back = 1.4f*side_of(s.unsure[i]); for (int w = 0; w < WAYS; w++) cover[w] += clamp((back[i][w]+u+DELAY*(1-loose[w]))*comes_back+.5f, 0, 1); }
    if (!taste.keeper_loss) {
        for (int w = 0; w < WAYS; w++) cost[w] = taste.loss*having_it(cover[w], goal_far[1][w], goal_near[1][w])*theirs[w];
    } else for (int w = 0; w < WAYS; w++) {
        const float exposure = far(tx[w], ty[w], 0, MIDDLE) <= SHOT_RANGE ? keeper_exposure(tx[w], ty[w], s.x[0], s.y[0]) : 1.f;
        const float value = clamp(having_it(cover[w], goal_far[1][w], goal_near[1][w], USUAL, exposure), 0, 1);
        cost[w] = taste.loss*value*theirs[w];
    }
    kept_from_us = theirs[HERE]; costed = true;
}
float Moment::worth() const {
    float chance[WAYS], good[WAYS], harm[WAYS];
    weigh(chance, good, harm);
    return weighed_worth(chance, good, harm);
}
float Moment::weighed_worth(const float* chance, const float* good, const float* harm) const {
    struct Found { float v, x, y; } found[SIDE+7]; int n = 0;
    const float hurry = hurried()*s.stays;
    for (int w = 0; w < GROUND; w += w < CARRY ? EACH : 1) {
        Found best{0, 0, 0}; for (int k = w; k < w+(w < CARRY ? EACH : 1); k++) { float v = on[k] ? chance[k]*good[k]-(1-chance[k])*harm[k] : 0; if (v > best.v) best = {v, tx[k], ty[k]}; }
        if (best.v > 0) found[n++] = best;
    }
    if (s.holder >= 0) { float v = shooting(.75f, hurry, nullptr); if (v > .01f) found[n++] = {v, LONG, MIDDLE}; }
    // More ways out are better, the best most of all; a second one in the same place is hardly another way.
    std::sort(found, found+n, [](const Found& a, const Found& b) { return a.v > b.v; });
    float sum = 0, fx[SIDE+7], fy[SIDE+7]; for (int a = 0; a < n; a++) fx[a] = found[a].x, fy[a] = found[a].y;
    for (int a = 0; a < n; a++) {
        float q = 1e9f; for (int b = 0; b < a; b++) { float dx = fx[a]-fx[b], dy = fy[a]-fy[b], e = dx*dx+dy*dy; q = e < q ? e : q; }       // only the nearest better one counts
        float v = found[a].v*(1-std::exp(-q/100)); sum += v*v*v;
    }
    float ground = 0; if (s.holder >= 0) for (int w = GROUND; w < WAYS; w++) { float v = chance[w]*good[w]-(1-chance[w])*harm[w]; ground += (v > 0 ? v : 0)*std::exp(-takes[w]*.5f); }
    float lost = loses(chance);
    return std::exp(-taste.waits*s.late)*(1-W.hurried*hurry)*(1-lost)/(1-LOST_USUALLY)*(W.here*s.stays*good[HERE]+(W.now+.5f*W.here*(1-s.stays))*std::cbrt(sum)+W.ground*ground)-lost*harm[HERE];
}
}
