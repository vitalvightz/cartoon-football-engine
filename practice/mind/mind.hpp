// A footballer's mind: what he knows, what he wants, what he decides. docs/PLAYER_INTELLIGENCE_MAP.md is the design.
//
// It never sees the real world. look.hpp does, and only fills in his Picture, so nothing here can include look.hpp.
// Everything is in his own frame: he attacks towards x = 105, players 0-10 are his side (0 the keeper), 11-21 the others.
#pragma once
#include <cmath>
#include <cstdint>

namespace mind {
constexpr int SIDE = 11, ALL = 22, NOBODY = -1;
constexpr float LONG = 105, WIDE = 68, MIDDLE = 34, POST = 3.66f;

struct Point { float x, y; };
inline float far(float ax, float ay, float bx, float by) { return std::hypot(bx-ax, by-ay); }
inline float clamp(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }

struct Legs { float top, accel, brake; };               // m/s, m/s^2, m/s^2
constexpr Legs ORDINARY{8.9f, 5.8f, 8.4f};              // what he takes anyone else for: a middling professional, 65

// 0 to 1. One effect each in here (docs/PLAYER_INTELLIGENCE_2_TEAM.md).
struct Ratings { float vision, anticipation, decision, positioning, off_the_ball, teamwork, work_rate, passing, dribbling, finishing, concentration, composure, marking, first_touch; };

struct GamePlan { float directness, tempo, width, risk, on_win, height, press, on_loss, steer, strict; };   // layer 1's dials
struct Shape { float dx[SIDE], dy[SIDE]; };             // each man's place from the middle of the team, as he remembers it
struct TeamPlan { GamePlan plan; Shape with, without; };    // all that a side shares: no real player's position is in it

// Where he thinks someone was at the time `at`, and how unsure he is: the likely error each way, squared, of the place (m^2), of the speed, and what the two share. sight.cpp keeps it.
struct Seen { float x, y, vx, vy, at, doubt, both, doubt_v; };
enum Sight : int8_t { OUT_OF_VIEW, HIDDEN, NOT_TAKEN_IN, TAKEN_IN };     // what came of the last look: he may be in view and still not notice
struct Picture {                                        // everything he knows about the game, right or wrong
    Seen who[ALL]; bool playing[ALL]; Sight sight[ALL+1]; float clear[ALL], missed[ALL+1];     // clear: when he last got a good look at each; missed: when he last looked for him and couldn't see him. The ball is last
    float ball_doubt, ball_seen, ball_met;              // as for the men, when he last saw it, and when he expects somebody to get to it
    float pressed;                                      // how closely an opponent is on him, 0 to 1
    bool surprised;                                     // somebody who matters isn't where he thought
    float ball_x, ball_y, ball_z, ball_vx, ball_vy, ball_vz, ball_at;
    float ball_rolls_at;                                // a ball just struck along the ground skids, and slows fast, until about this speed: 5/7 of what it left at
    bool ball_new;                                      // something hit the ball as he watched
    int in_hands;                                       // the keeper who holds it, or NOBODY: anyone can see that
    int restart;                                        // 0 play on, 1 our restart, 2 theirs: the referee points
    int taker;                                          // of a restart
    int calls;                                          // the mate who last shouted that the ball is his, or NOBODY
};
struct Self { int me; float x, y, vx, vy, facing, tired; Legs legs; Ratings rated; float knows; bool can_touch; float gaze; };   // he feels his own body

enum class Kind : int8_t { go, win, pass, cross, carry, shoot };    // cross: any ball in the air
// How much each thing counts. Goals unless it says otherwise. All were set by watching and by the numbers in practice/RESULTS.md: estimates.
struct Weights {
    float here = .5f, now = .25f, ground = .1f;         // having the ball where it is, what he could do with it now, and the space his side could use next: shares, so that the sum is what such moments led to in real matches
    // What being out of his place costs, as a share of what an ordinary attack is worth, and a metre of running. Both beside how much he thinks a run gains, which is about twice what where 12,269 real defenders went
    // says (step 4). So the place costs double what a missing man did in real matches, and running is set so that one of ours, put among 21 real men and the real ball, runs about as fast as the man he stands in for, in defence and attack.
    float leaving = 4, running = .00045f;
    float own = .5f;                                     // how much his own place counts beside all of them together: a share
    float men = .7f;                                     // without the ball, how much a man of theirs 30 m from our goal counts to be looked after, beside one of our places. More nearer to it, less further off (Places)
    float sure = .6f;                                   // how much doubt it takes to change his mind, beside how much there is between his choices
    float hurried = .6f;                                // how much of the good a man right on him takes away: real chances are worth .61 less
    float later = .02f;                                 // how much less what he pictures is worth for each second it takes: a share, for a middling tempo. Hardly any: over 3,572 real moments, balls lost and all, what a moment was worth to a side was the same 1, 2 and 4 s later (.0070, .0069, .0070, .0066)
    float duel = .55f;                                  // the chance that a tackle he is in time for comes off
    float turning = .5f;                                 // getting up to speed or turning, m of running for each (m/s)^2 of change
    float follows = 1;                                  // how far he expects his marker to come along with him, beside how far real ones do (FOLLOWS): 0 for not at all
    float ball = 4;                                     // how much a metre of doubt about the ball matters beside one about a man in the thick of it
    float takes_in = 4;                                 // how many things a middling man can follow at once, about: it is shared out, not a limit (people track 3 or 4 fast ones, 8 slow ones)
};
extern Weights W;
struct Option {
    Kind kind; int8_t who; float x, y, pace;            // who: for a pass. pace: share of top speed for a run, the chance it comes off for the rest
    float worth, gain, price, effort;                   // worth = gain - price - effort: kept to explain him
};
struct Shout { bool mine; };                            // "mine!"
struct Mind {
    Picture sees; Option doing, nearly; float think_at, chosen_at, doubt, doubted_at, turned_over_at, got_at, look_x, look_y, look_until; int looks_at; float matters[ALL+1];     // looks_at: who, or ALL for the ball. matters: how much where each one is counts for what he may do next
    float adrift;                                       // how far his mind has wandered: it comes and goes by itself. Over 0 costs him attention, the more the less he can concentrate
    float comes;                                        // how near playing it to him is to being the best thing a mate could do with it, as he sees it: 0 to 1
    int side_on_ball;                                   // 1 ours, -1 theirs, 0 nobody's: his belief. last: who had it before now
    float beyond[SIDE];                                 // the chance that each of his side was past the offside line when a mate last played it, as he saw it
    Option first; float first_at, first_doubt, first_doubted_at;                       // what he means to do with a ball on its way to him the moment it reaches him, and since when. Kind::go: bring it under control and then see
    // Previous collection belief, separately from physical reach and ball_met.
    struct Collection { float due, remaining, seen, ball_seen, delay; };
    Collection collecting[ALL]{}; int collector_call = NOBODY;
    int holder, last; uint32_t choices, seed; bool started, had_it;
    struct Why { Option stay; int drew; float followed, alone, mates; } why;    // to explain him: standing still instead; the opponent he
                                                        // counts on, its worth if that man follows or doesn't, and how much of it is for team-mates
    float needs;                                        // the chance of a clean tackle that makes going in better than staying with him
    float place_x, place_y;                             // where his team's shape says he belongs, last time he thought
};

// One thought written down, for somebody who wants to look into it: copies of what he worked with, never worked out for this alone. In his own frame.
struct Notes {
    int n, chosen, holder, next_holder[2]; bool kept, playing[ALL];     // kept: something else felt better, but not by enough yet to change his mind
    Option options[64]; float felt[64];                 // felt: what each seemed worth to him just then. A poor judge is further out
    float x[ALL], y[ALL], age[ALL], ball_x, ball_y;     // where he thinks everyone is now, and s since he saw them
    float when[2], next_x[2][ALL], next_y[2][ALL];      // the moments he imagines, s from now; 0 if there is none
    float press[SIDE], risk[SIDE], risk_x[SIDE], risk_y[SIDE];      // each opponent: how much he alone cuts our man's chance of keeping the ball; what the best ball to him is worth to them, goals
    float doubt, sure, look_x, look_y; int looks_at;
    float unsure[ALL+1], matters[ALL+1], ball_age, takes_in, wandered, comes; Sight sight[ALL+1];     // unsure: m, how far out he may well be about each, and the ball. wandered: share of his attention lost to a lapse. comes: as in Mind
    int future_holder = NOBODY; float future_weight = 0;
    int future_candidate = NOBODY; float candidate_weight = 0;    // optional alternative holder; not a private plan or calibrated probability
};
void begin(Mind&, uint32_t seed);
// Has anything happened to make him think again? If so he does, and doing changes.
bool think(Mind&, const Self&, const TeamPlan&, float now, Shout&, Notes* notes = nullptr, bool explains = true);      // explains: fill in Mind::why too. It changes nothing he does
// Where he runs to meet the ball or win it, watching it all the way: legs follow eyes between decisions.
Point chase(const Mind&, const Self&, float now);
// Is this the moment to put a foot in? He judges it from how far the ball has got from the other man, and whose body is in the way.
bool lunge(const Mind&, const Self&, float now);
}
