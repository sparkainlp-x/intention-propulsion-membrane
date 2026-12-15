<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.4.0 — 1/3 PASS (G1/G2 FAIL kept)

Claims frozen in prereg_v0.4.0.md, fresh seeds
301-364 / 401-464, verdicts agree. Numbers:
results_v0.4.0.json.

- G1 FAIL wrap-linear anchor k=0.8: independent err
  0.0416, common 0.0770 (1.85x), anchored err 0.3511,
  lock 0.875, anchored/common 4.56 (bar <= 0.70).
  Robust anchored/common 3.04. Wrap-linear is worse
  than sine: unbounded linear pull at gain 0.8
  overshoots. Rotation was not the only binding
  symmetry; gain stability binds too.
- G2 FAIL error-feedback ternary: err 0.0662 vs plain
  0.0643, ratio 1.031 (bar <= 0.95); robust 1.035.
  Sigma-delta memory does not beat bang-bang plain
  ternary in the saturation-binding regime either.
- G3 PASS corrected analog claim: D_analog 2.092 >
  D_digital 1.913 (robust 2.049 > 1.866) AND analog
  err(s=0.20) 0.0319 < digital 0.0336 (robust 0.0318
  < 0.0333). Graceful degradation stays falsified
  (now three regimes/seed sets); small-signal
  precision is analog's real edge.
- Exploratory recalibrated analog (inverse-tanh
  pre-distortion): err 0.0315 at s=0.20, 0.0649 at
  s=0.05, D 2.063 — still worse degradation than
  digital 1.913, err at s_low still above digital
  0.0643. No resurrection.
- Exploratory diagnosis (no claim, primary seeds):
  anchors exempt from their own anchor term, sin
  k=0.8: err 0.0303; adaptive anchor gain: 0.0291;
  ternary + context anchor memory mk=1.0: err 0.0591
  vs plain 0.0643; deadband/lower-alpha/adaptive-
  alpha ternary variants all worse. These motivated
  prereg_v0.5.0.md, tested on fresh seeds 501+.
