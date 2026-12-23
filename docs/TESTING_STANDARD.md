# Testing and attribute calibration standard

Applies to every new and existing test, implementation, debugging session and
validation. This is the one shared reference; `CLAUDE.md` points here.

## Attribute reference scales

Technical, physical and mental attributes are rated on separate scales. These
anchors are initial; refine them where credible research allows.

| Rating | Technical | Physical | Mental |
|---|---|---|---|
| 99 | Human performance ceiling | Human performance ceiling | Exceptional football cognition |
| 90 | World-class | Elite athletic ability | Elite football intelligence |
| 80 | Top-flight professional | Excellent athletic ability | Excellent decision-making |
| 70 | Good professional | Highly athletic | Strong football intelligence |
| 65 | Average professional | Well-trained athlete | Good decision-making |
| 50 | Strong semi-professional | Moderately trained athlete | Competent decision-making |
| 40 | Average semi-professional | Recreational athlete | Developing football intelligence |
| 30 | Competitive amateur | Average healthy adult | Basic football understanding |
| 20 | Recreational player | Below-average physical ability | Limited football understanding |
| 10 | Beginner | Very low physical ability | Minimal football understanding |
| 1 | Minimum technique | Minimum modelled capability | Minimum modelled capability |

## Three kinds of test

- **Universal**: a mathematical invariant or physical law (momentum, grip,
  joint limits, body dimensions). No player ratings; never loosen it for one.
- **Software**: behaviour of the code (determinism, sharing one clock, legality,
  one rating moving one result). Ratings only as inputs to compare.
- **Research benchmark**: a number or pattern measured in people. Everything
  below applies.

## Benchmark method

1. Record the population: age, sex, training, competitive standard, measured
   capabilities.
2. Name the attributes that bear on the result and give each one rating from its
   own scale. A measured capability beats the football standard. Do not assume
   technical, physical and mental ratings are equal.
3. Match conditions: starting speed, body mass, height, direction, effort,
   surface, task, measurement definition. Write down what cannot be matched.
4. Write the expected result and tolerance, and the reason, **before running**.
5. One configuration per benchmark. Add another only for a different behaviour,
   boundary or physical limit.
6. Run, then record the actual result. A miss is investigated in the mechanics:
   never change a rating or widen a tolerance to pass, never hardcode an outcome.
7. No defensible rating or source: mark it **provisional**.

Capabilities come from the game's own mapping (`match/players.py`), through
`tests/body_helpers.footballer`, never from a copy of it in a test.

## Which way to miss

For a capability, aim at the central value; if exact is impractical, beat it
slightly rather than fall short. Falling short is acceptable only within
measurement uncertainty or for a stated difference in conditions. Beating it must
stay credible for the rating. "Better" depends on the quantity: a shorter sprint
time is better, a higher joint load or an impossible speed is not.

## Benchmarks

Expected values and ratings below were fixed on 2026-12-23 before the runs.

| id | Source and population | Ratings (mass, height) | Expected | Accept | Why this tolerance |
|---|---|---|---|---|---|
| B1 | Loturco 2019, PLoS One 0216806: 49 male professionals, 24 y; indoor track, standing 0.3 m behind the first gate | pace, acceleration, agility, balance, stamina 65; strength 75 (their measured push) (75.4 kg, 1.78 m) | 5 m 1.03 s (from 0-5 m acceleration 4.39 and 4.98 m/s² of its two halves) | 0.98–1.06 | slow side: 5 m repeatability (CV 2.8%); fast side: one SD |
| B2 | Reinhardt 2019, PLoS One 0217782: German club professionals, 20 y, artificial turf, 0.5 m behind the first gate | as B1 (74 kg, 1.80 m) | 10 m 1.75 s, 20 m 3.03 s | 1.67–1.78, 2.93–3.06 | slow side: single-beam error .03 s; fast side: one SD |
| B3 | Lin 2025, Eur J Sport Sci 10.1002/ejsc.70014: 32 male team-sport players, 22 y, standard not stated, stop after a 15 m sprint from 7.05 m/s | all 50 (71.3 kg, 1.80 m) | mean deceleration 4.87 ± 0.70 m/s², peak speed to stop | 4.63–5.57 | low side: radar CV 5%; high side: one SD |
| B4 | Halim 2022, young men pushing at elbow height (**provisional**: source not re-verified) | strength 30 (76 kg) | hands give over 233 N | > 233 | a floor |
| B5 | Khobkhun 2023, healthy adults turning 180° on the spot | agility, balance, strength 30 | 2–3 steps, foot on the turning side first | as the test states | a pattern |

Conditions not matched: gate crossings are read at the body's centre, not the
beam; surfaces are the model's dry turf; Lin's deceleration is measured from the
last moment within 1% of approach speed to under 0.7 m/s.
