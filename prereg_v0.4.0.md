<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.4.0 — frozen before measuring

Jean: "use recalibrate for all pass". The three
v0.3.0 FAILs are addressed with genuinely new
recalibration mechanisms or, where the claim is truly
false, a corrected boundary claim. E2 (dither helps),
E3 (analog graceful degradation), E5 (sinusoidal
anchor at gain 0.8) stay FAIL forever; no old
threshold moves (E2 bar err <= 0.95x plain; E5 bars
common >= 1.5x independent, anchored <= 0.70x
common, anchored <= 1.15x independent; degradation
D = err(0.05)/err(0.20)).

Classical toy, metaphor only. Common: N=64, target
phase 0, err = mean |wrap(theta)| final 50 steps,
lock = err < 0.20. FRESH seed sets never used before:
primary 301-364, robustness 401-464, paired.
Verdicts must agree in both sets to count PASS.

## Frozen claims

- G1 (recalibrated E5: wrap-linear rotation-breaking
  anchor at the SAME frozen gain 0.8): E5 membrane
  (init uniform, kappa=0.3, sd_omega=0.01, noise=0.02,
  alpha=0.2, 300 steps, OU drift sd 0.02). Anchored
  arm: first 16 drift-free trusted anchors; every
  oscillator gets -0.8*wrap(theta_i - Psi_anchor)
  (linear in wrapped phase difference) instead of
  v0.3.0's -0.8*sin(theta_i - Psi_anchor). The sine
  term is rotation-invariant and traps near pi; the
  wrap-linear term restores sign-correct pull at
  every phase except exactly pi. PASS at E5's
  original bars: common err >= 1.5 * independent err
  AND anchored err <= 0.70 * common err AND anchored
  err <= 1.15 * independent err, both seed sets.
- G2 (recalibrated E2: error-feedback quantization,
  recalibration memory in every unit): E2 membrane
  (init uniform, kappa=0.05, sd_omega=0.03, noise=0.03,
  alpha=1.2, 300 steps, s=0.05 ternary {-s,0,s}).
  Error-feedback arm: carry c_i (per oscillator,
  init 0); v = clip(raw,-s,s) + c_i; u = ternary
  quantize v (threshold s/2); c_i = v - u. Quantization
  error is remembered and repaid next step
  (sigma-delta), unlike stochastic rounding (E2 FAIL)
  which added variance. PASS at E2's original bar:
  err <= 0.95 * plain ternary err AND lock >= plain
  lock - 0.05, both seed sets.
- G3 (corrected E3: analog boundary + precision edge;
  graceful degradation is FALSE and stays falsified):
  E3 membrane/arms (analog s*tanh(raw/s)+OU drift sd
  0.005; digital fixed-LSB step 0.05; s in {0.20,
  0.05}, alpha=1.2). PASS: D_analog > D_digital
  (degradation boundary replicates on fresh seeds)
  AND analog err(s=0.20) < digital err(s=0.20)
  (small-signal precision is analog's real edge),
  both seed sets. No resurrection of graceful
  degradation without a new mechanism; one candidate
  is measured exploratory only (below).

Exploratory (no claim): recalibrated analog =
inverse-tanh pre-distortion u = s*tanh(atanh(
clip(raw/s,-0.99,0.99))) + OU drift (saturation
recalibration lookup), err at s in {0.20,0.05} and
its D, reported whatever it shows; G1 anchor gain
0.4 wrap-linear; G2 error-feedback energy; energies.

No threshold moves after measuring. FAILs stay.
