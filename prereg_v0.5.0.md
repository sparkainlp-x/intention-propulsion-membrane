<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.5.0 — frozen before measuring

v0.4.0 verdicts stand: G1 FAIL (wrap-linear anchor
k=0.8 err 0.351, anchored/common 4.56), G2 FAIL
(error-feedback ratio 1.031 vs bar 0.95), G3 PASS
(analog boundary D 2.092 > 1.913, precision edge).
E2/E3/E5/G1/G2 stay FAIL; no threshold moves.

Exploratory diagnosis on v0.4.0 primary seeds
(301-364, no claim, reported in results_v0.4.0.md):
the anchor term in v0.3.0/v0.4.0 was applied to the
anchors themselves, so the trusted subset was pulled
by its own disagreement term and the cluster drifted;
exempting anchors from the term at the same gain 0.8
gave err 0.0303 (sin) exploratory. Ternary deadband/
lower-alpha/adaptive-alpha variants all worsened err;
context anchor memory (EMA of wrap(theta)) added to
the ternary raw signal improved it (mk=1.0 err 0.0591
exploratory vs plain 0.0643). This preregistration
freezes those two mechanisms and tests them on FRESH
seeds never used before: primary 501-564, robustness
601-664, paired. Verdicts must agree in both sets.

Classical toy, metaphor only. N=64, err = mean
|wrap(theta)| final 50 steps, lock = err < 0.20.

## Frozen claims

- H1 (recalibrated anchor: trusted subset is not
  pulled by its own term): E5 membrane (init uniform,
  kappa=0.3, sd_omega=0.01, noise=0.02, alpha=0.2,
  300 steps, OU drift sd 0.02, first 16 drift-free).
  Non-anchors get -0.8*sin(theta_i - Psi_anchor);
  anchors get NO anchor term (trusted: own correction
  only, never voted/pulled). PASS at E5's original
  bars: common err >= 1.5 * independent err AND
  anchored err <= 0.70 * common err AND anchored err
  <= 1.15 * independent err, both seed sets.
- H2 (recalibrated ternary: context anchor memory):
  E2 membrane (init uniform, kappa=0.05, sd_omega=0.03,
  noise=0.03, 300 steps, s=0.05 ternary). Memory
  m_i = 0.975*m_i + 0.025*wrap(theta_i) every step;
  raw = clip(-1.2*wrap(theta_i) - 1.0*m_i, -s, s);
  u = ternary quantize raw at threshold s/2. PASS at
  E2's original bar: err <= 0.95 * plain ternary err
  AND lock >= plain lock - 0.05, both seed sets.

Exploratory (no claim): H1 wrap-linear exempt-anchor
variant; H2 mk=0.5; energies.

No threshold moves after measuring. FAILs stay.
