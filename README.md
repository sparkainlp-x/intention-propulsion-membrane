<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# intention-propulsion-membrane

Classical toy: intention as setpoint/projection vector,
propulsion as potential-field gradient + PID controller,
analog output as continuous control signal with noise,
drift, and saturation — on a 64-oscillator phase membrane
plus a 2D navigation agent.

Built from the 2026-12-15 deep-research verdict: no psi or
quantum-attraction mechanism; the real, exploitable
mechanisms are goal+feedback, PID stability, potential
fields, implementation intentions, WOOP, motor imagery,
Kuramoto coupling, stochastic resonance, and common-mode
floors. Companion to law-of-attraction-membrane (need/focus/
gratitude, alpha=2 cliff) and independence-attraction-
membrane (rho cliff).

Metaphor only. No claim about nature, consciousness, the
universe, manifestation, or healing.

## v0.1.0 results (64 paired seeds, robustness agrees; 4/6 PASS)

- C1 FAIL planner: pure gradient success 0.000 (trapped at
  ridge local minimum, dist 4.23) — but one-waypoint
  planner also 0.000: waypoint (0,3.2) sits inside the
  ridge tail, agent overshoots the 0.3 switch radius and
  balances in a second local minimum near (0.84,3.32).
- C2 PASS if-then: energy 2.08 vs continuous 4.88 (43%),
  lock 1.000 both, err 0.122 vs 0.023. Trigger gating
  buys equal arrival at less than half the wanting.
- C3 PASS WOOP: err 0.039 vs gratitude 0.331, lock 1.000
  vs 0.172. Fantasy alone drifts; expectancy-gated
  obstacle plan holds. Gate closed = gratitude exactly.
- C4 PASS imagery+coupling: err 0.227, lock 0.578 vs
  pre-load only err 1.468 lock 0.000, coupling only err
  1.590 lock 0.094. Neither ingredient alone arrives.
- C5 PASS stochastic resonance: success 0.000 at sigma=0,
  peak 0.875 at sigma=0.45, 0.523 at sigma=1.2. Inverted-U.
- C6 FAIL analog degradation: analog err at s=0.1 is
  0.019 vs digital 0.031 (0.62x, that part holds) but
  degradation ratio inverted (analog 1.013, digital 0.147)
  because ternary step scales with s — smaller saturation
  meant finer quantization.

Sweeps: delay kills need at alpha>=1.0 (lock 0.000, energy
366-810) but alpha<=0.5 survives delay 2; alpha=2.2 lock
0.000 even without delay. Noise sigma=0.3 kills lock.
Pre-load coupling saturates: kappa 0.1->0.3 lock flat 0.578
(mean-phase drift is the floor, not dispersion).

## v0.2.0 (1/3 PASS, FAILs kept)

- D1 PASS two-waypoint planner: success 1.000 vs pure
  0.000, dist 0.067, path 18.5 vs 11.8. Global plan costs
  57% more path and actually arrives.
- D2 FAIL fixed-LSB digital: analog err still 0.62x
  digital at s=0.1, but degradation ~1.0 both — saturation
  never binds in steady state at these gains, only in
  transient. Graceful-degradation claim not demonstrated.
- D3 FAIL hybrid stack: energy 1.83 vs 3.47 (53%, holds),
  lock 1.000 both, but err 0.061 = 2.66x continuous,
  past the frozen 2x bar.

## v0.3.0 symmetry auto-correction (2/5 PASS, FAILs kept)

Principle recalibration: v0.2 failures read as unbroken
symmetry; a trusted anchor / context tag / disagreement
reweighting breaks it — if it targets the symmetry that
actually binds. No old threshold moved.

- E1 PASS hybrid anchor-floor: context-tagged anchor
  memory (EMA of wrap(theta), decay 0.975, anchor gain
  0.12 inside deadband) fixes D3. Floor 0.08: err 0.0442
  = 1.94x continuous (original 2x bar), energy 60.0%,
  lock 1.000. Floor 0.10: 1.81x, 62.5%, lock 1.000.
  Same floors pass in robustness. Floors >=0.13 fail the
  65% energy bar. No-anchor reference reproduces D3
  exactly (2.66x, 53%).
- E2 FAIL dithered ternary: saturation-binding regime
  confirmed (plain ternary at saturation 66.5% of final
  steps), but stochastic rounding err 0.0610 vs plain
  0.0586 (1.042x, bar <=0.95x). Bang-bang already spends
  full authority; dither only adds variance.
- E3 FAIL analog graceful degradation, binding regime:
  D_analog 1.933 > D_digital 1.762, analog err at s=0.05
  0.0611 > digital 0.0586. Soft tanh saturation wastes
  authority hard-clipped digital spends in full. Analog's
  advantage is small-signal precision, not degradation.
- E4 PASS sign/permutation symmetry exact: max mirror
  deviation 3.3e-16, permutation 6.7e-16 (bar 1e-10).
- E5 FAIL common-mode anchor at frozen gain 0.8:
  common-mode floor holds (err 0.0811 vs independent
  0.0408, 1.99x) but anchored err 0.3108, lock 0.891 —
  the disagreement term is rotation-invariant, so high
  gain forms a self-referential cluster that traps near
  pi. Exploratory gain 0.2: err 0.0465, would meet the
  bars; claiming it needs a v0.4 preregistration.

## Honest reading

Intention propels when it is a setpoint with a plan around
obstacles, a trigger instead of constant wanting, an
expectancy gate on fantasy, and imagery coupled to a
membrane. Noise helps only at a threshold. Symmetry
breaking works when the breaker targets the binding
symmetry (anchor memory vs DC/noise, E1) and fails when
it targets the wrong one (dither vs dead zone once
saturation binds, E2; rotation-invariant disagreement vs
absolute-phase drift, E5). Next by value: v0.4
preregister anchor gain ~0.2 with a rotation-breaking
anchor term, error-feedback quantization, E1 lower floors.

Claims frozen before measuring: prereg_v0.1.0.md,
prereg_v0.2.0.md, prereg_v0.3.0.md. Numbers:
results_v0.1.0.json, results_v0.2.0.json,
results_v0.3.0.json (+ results_v0.3.0.md). Tests: 21/21.

## v0.4.0 / v0.5.0 recalibration

v0.4.0 (1/3): G1 wrap-linear anchor k=0.8 FAIL
(anchored/common 4.56), G2 error-feedback ternary FAIL
(ratio 1.031), G3 PASS corrected analog boundary
(D_analog 2.092 > D_digital 1.913, precision edge
0.0319 < 0.0336 at s=0.20); inverse-tanh recalibrated
analog exploratory still D 2.063, no resurrection.
v0.5.0 (2/2, fresh seeds 501+/601+): H1 anchors exempt
from their own anchor term at gain 0.8 err 0.0340,
anchored/common 0.349, anchored/indep 0.829 (E5 bars);
H2 ternary + context anchor memory err ratio 0.920
(E2 bar). Detail: results_v0.4.0.md, results_v0.5.0.md;
prereg_v0.4.0.md, prereg_v0.5.0.md.
