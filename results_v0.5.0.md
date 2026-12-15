<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.5.0 — 2/2 PASS

Recalibrated mechanisms from v0.4.0 exploratory
diagnosis, frozen in prereg_v0.5.0.md, FRESH seeds
501-564 / 601-664, verdicts agree. E2/E3/E5/G1/G2
stay FAIL; original bars unmoved. Numbers:
results_v0.5.0.json. Tests: 21/21.

- H1 PASS anchor not pulled by its own term, gain
  0.8 (E5's frozen gain): independent err 0.0411,
  common 0.0974 (2.37x, bar >= 1.5x), anchored err
  0.0340, lock 1.000; anchored/common 0.349 (bar
  <= 0.70), anchored/independent 0.829 (bar <= 1.15).
  Robust: common/indep 1.960, anchored/common 0.407,
  anchored/indep 0.798. Root cause of E5/G1 was not
  rotation alone: the trusted subset was being pulled
  by its own disagreement term and drifted as a
  cluster. Trusted means not pulled, not voted.
- H2 PASS ternary + context anchor memory (EMA decay
  0.975, mk=1.0): err 0.0580 vs plain 0.0630, ratio
  0.920 (bar <= 0.95), lock 1.000 both; robust ratio
  0.917. Persistent detune remembered and corrected
  beats dither (E2 ratio 1.042) and error-feedback
  (G2 ratio 1.031) at the same original bar.
- Exploratory: wrap-linear exempt-anchor err 0.0340
  (same as sin once anchors are exempt — form no
  longer matters); ternary memory mk=0.5 err 0.0594.

Analog graceful degradation remains falsified and
unresurrected (G3 corrected boundary claim PASS in
v0.4.0). Classical toy, metaphor only.
