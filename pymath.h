/* Python's arithmetic in C, to the last bit: how it picks a min or max, sums,
 * takes a remainder and a length. NaN stands for None. */
#include <math.h>

#define MIN(a,b) ({ double a_=(a), b_=(b); b_<a_ ? b_ : a_; })   /* as Python picks them */
#define MAX(a,b) ({ double a_=(a), b_=(b); b_>a_ ? b_ : a_; })
#define NONE(x) __builtin_isnan(x)
#define finite_(x) __builtin_isfinite(x)
#define sqrt_ __builtin_sqrt
#define abs_ __builtin_fabs
#define INF __builtin_inf()
static const double PI=3.141592653589793, TAU=6.283185307179586, E=2.718281828459045;

static double clamp(double x, double a, double b) { return MAX(a, MIN(b, x)); }

static double smooth(double x) { x = MIN(1., MAX(0., x)); return x*x*(3-2*x); }

/* x % 1 */
static double part(double x) { double m = fmod(x, 1.); return m < 0 ? m+1. : m ? m : 0.; }

/* sum(): over two, no different from adding up; over three it keeps what rounding lost (since Python 3.12). */
static double sum2(double a, double b) { return 0.+a+b; }
static double sum3(double a, double b, double c)
{
    double v[2] = {b, c}, sum = 0.+a, lost = 0.;
    for (int i = 0; i < 2; i++) {
        double x = v[i], t = sum+x;
        lost += abs_(sum) >= abs_(x) ? (sum-t)+x : (x-t)+sum;
        sum = t;
    }
    return KEEPS_LOST && lost && finite_(lost) ? sum+lost : sum;
}

/* math.hypot and math.dist, which round better than C's hypot. */
static double norm(const double *given, int n)
{
    double v[3], most = 0., sum = 1., f1 = 0., f2 = 0.;
    int e;
    for (int i = 0; i < n; i++) {
        v[i] = abs_(given[i]); most = MAX(most, v[i]);
        if (!finite_(v[i])) return n == 2 ? hypot(given[0], given[1]) : NAN;
    }
    if (most == 0.) return 0.;
    frexp(most, &e);
    if (e < -1023) {
        for (int i = 0; i < n; i++) v[i] /= 0x1p-1022;
        return 0x1p-1022*norm(v, n);
    }
    double scale = ldexp(1., -e);
    for (int i = 0; i < n; i++) {
        double x = v[i]*scale, hi = x*x, s = sum+hi;
        f1 += fma(x, x, -hi); f2 += (sum-s)+hi; sum = s;
    }
    double h = sqrt_(sum-1.+(f1+f2)), hi = -h*h, s = sum+hi;
    f1 += fma(-h, h, -hi); f2 += (sum-s)+hi; sum = s;
    h += (sum-1.+(f1+f2))/(2.*h);
    return h/scale;
}
static double dist(double a, double b) { double v[2] = {a, b}; return norm(v, 2); }
