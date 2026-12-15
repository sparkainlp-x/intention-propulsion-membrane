<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.3.0 — symmetry auto-correction (2/5 PASS)

Classical toy, metaphor only. Claims frozen in
prereg_v0.3.0.md before measuring; no old threshold moved
(D3 err bar stays 2x, C6/D2 degradation definition stays
D = err(s_low)/err(s_high), graceful = D_analog < D_digital).
64 paired seeds 1..64, robustness 201..264; every verdict
agrees across both sets. Numbers: results_v0.3.0.json.
Tests: 17/17 pass.

## E1 PASS hybrid anchor-floor

Context-tagged anchor memory (EMA of wrap(theta), decay
0.975, anchor gain 0.12 inside the deadband) breaks the
single-gain err/energy tradeoff that failed D3.
Continuous: err 0.0228, energy 3.47, lock 1.000.
No-anchor reference reproduces D3 exactly: err 0.0607
(2.66x), energy 1.83 (53%).

| floor | err | err ratio | energy | energy ratio | lock | verdict |
|---|---|---|---|---|---|---|
| 0.08 | 0.0442 | 1.94x | 2.08 | 60.0% | 1.000 | PASS |
| 0.10 | 0.0413 | 1.81x | 2.17 | 62.5% | 1.000 | PASS |
| 0.13 | 0.0378 | 1.65x | 2.29 | 66.0% | 1.000 | energy past 65% |
| 0.16 | 0.0349 | 1.53x | 2.40 | 69.2% | 1.000 | energy past 65% |
| 0.20 | 0.0319 | 1.40x | 2.55 | 73.4% | 1.000 | energy past 65% |

Same passing floors (0.08, 0.10) in robustness
(err ratios 1.94x/1.81x, energy 60.4%/62.9%).
Mechanism: the anchor memory corrects persistent detune
(DC) without paying step-noise rectification on every step,
so err falls below the original 2x bar while energy stays
under 65% — the plain gain-floor frontier could not do both.

## E2 FAIL dithered ternary digital

Saturation-binding regime confirmed: plain ternary output
sits at |u| >= 0.9*s for 66.5% of final-50 steps (v0.2
steady state ~0). Stochastic rounding does not help here:
dithered err 0.0610 vs plain 0.0586, ratio 1.042 (bar
<= 0.95), lock 1.000 both; robustness ratio 1.039.
Reading: in the binding regime plain ternary is already a
bang-bang controller using full saturation authority;
unbiased dither only adds quantization variance. The
dead-zone symmetry dither breaks is not the binding
constraint once saturation binds.

## E3 FAIL analog graceful degradation (binding regime)

Analog err: 0.0316 at s=0.20, 0.0611 at s=0.05,
D_analog = 1.933 (sat_frac 0.208 at s_low).
Digital fixed-LSB: 0.0332 at s=0.20, 0.0586 at s=0.05,
D_digital = 1.762 (sat_frac 0.665).
Analog degradation is worse than digital and analog
absolute err at s_low is also worse (0.0611 > 0.0586);
robustness D 1.988 vs 1.794. Graceful degradation is now
falsified in both regimes: non-binding (v0.2, D ~1.0 both,
analog precision advantage only) and binding (soft tanh
saturation wastes authority that hard-clipped digital
spends in full). Analog's real advantage is small-signal
precision, not degradation shape.

## E4 PASS sign/permutation symmetry exact

Max mirror deviation 3.3e-16, max permutation deviation
6.7e-16 over 16 seeds x 3 controllers x 301 steps
(robustness 4.4e-16 / 1.3e-15), bar 1e-10. The toy
respects exactly the symmetries the breakers break;
measured asymmetries above are controller design, not
numerical artifacts.

## E5 FAIL common-mode anchor at frozen gain 0.8

Common-mode floor confirmed: independent drift err 0.0408,
common-mode err 0.0811 (1.99x, bar >= 1.5x — that part
holds; robustness 1.94x). Anchor-exempt-only: 0.0629.
Anchored sweep: gain 0.2 err 0.0465, gain 0.4 err 0.1054
(lock 0.969), gain 0.8 err 0.3108 (lock 0.891;
robustness 0.1896, lock 0.938). The frozen claim at gain
0.8 FAILS catastrophically: anchored/common = 3.83.
Mechanism: the disagreement term -k*sin(theta_i-Psi_anchor)
is invariant under global rotation — it breaks permutation
symmetry but not rotation symmetry, so at high gain it
forms a self-referential cluster whose absolute phase only
the weak alpha term restores, and some seeds trap near pi
where the wrap restoring term flips sign. Exploratory
only: gain 0.2 would have met the frozen bars
(0.0465 <= 0.70*0.0811 and <= 1.15*0.0408); claiming it
needs a v0.4 preregistration, not a retune.

## Honest reading

Symmetry breaking works when the breaker targets the
symmetry that binds: context memory vs DC/noise symmetry
(E1 PASS), exact symmetries verified (E4 PASS). It fails
when it targets the wrong one: dither vs a dead zone that
no longer binds (E2), soft saturation vs authority (E3),
rotation-invariant disagreement vs absolute-phase drift
(E5). Next by value: v0.4 preregister anchor gain ~0.2 with
a rotation-breaking anchor term (pull toward target phase
0, weighted by anchor trust), error-feedback quantization
as the digital breaker, and the E1 frontier at lower floors.
