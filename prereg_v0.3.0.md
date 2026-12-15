<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.3.0 — frozen before measuring v0.3

Classical toy only. Metaphor only; no psi, quantum,
consciousness, manifestation, or healing claim.
v0.1.0 stays 4/6, v0.2.0 stays 1/3. No old threshold moves:
the D3 err bar stays 2x continuous, the C6/D2 degradation
definition stays D = err(s_low)/err(s_high) with graceful =
D_analog < D_digital.

Principle recalibration (v0.2.0 failures read as unbroken
symmetry): a trusted anchor, a context tag / memory, or
disagreement reweighting breaks the symmetry that made the
plain controller fail. Each claim below names its breaker.

Common: N=64 oscillators, target phase 0, error = mean
|wrap(theta)| over final 50 steps, lock = final error < 0.20.
64 paired seeds 1..64; robustness seeds 201..264 must agree
on every verdict (for E1, the same floor value must pass in
both sets). Energy = mean per-agent sum |u| over all steps.

## Claims

E1 Hybrid anchor-floor (breaker: context-tagged anchor
memory). Same membrane as D3: pre-load init Normal(0,0.1),
kappa=0.05, sd_omega=0.01, noise=0.02, 300 steps.
Comparator: continuous alpha=0.5 (D3 numbers: err 0.023,
energy 3.47; original hybrid err 0.061 = 2.66x, energy 53%).
Anchor hybrid: m_i = EMA of wrap(theta_i), decay 0.975,
updated every step (persistent-deviation memory: separates
constant detune from step noise). Outside deadband
|wrap(theta)|>0.25: u=-0.5*wrap(theta). Inside:
u=-floor*sin(theta)-0.12*m_i. Floor sweep, all reported:
floor in [0.08, 0.10, 0.13, 0.16, 0.20]. Reference arm:
floor=0.10, anchor gain 0 (the original D3 hybrid).
PASS: at least one swept floor, the same in primary and
robustness, with err <= 2 * continuous err (original D3
bar) AND energy <= 0.65 * continuous energy AND
lock >= continuous lock - 0.05.

E2 Dithered ternary digital (breaker: stochastic rounding
breaks the quantization dead-zone symmetry). Saturation-
binding regime: init uniform, kappa=0.05, sd_omega=0.03,
noise=0.03, alpha=1.2, 300 steps, s_low=0.05, s_high=0.20.
Plain digital at s_low: ternary {-s,0,s}, threshold raw=s/2
(identical to fixed-LSB step=s at s_low). Dithered digital
at s_low: stochastic rounding of clip(raw,-s,s) to the
ternary levels, unbiased (level s with probability raw/s
for raw in [0,s], mirrored for raw<0).
PASS: dithered err <= 0.95 * plain err AND dithered lock
>= plain lock - 0.05, both seed sets.
Binding diagnostic (reported, not a claim): fraction of
final-50-step outputs with |u| >= 0.9*s_low, per arm; the
regime counts as saturation-binding only if this is
materially above the v0.2 steady-state level (~0).

E3 Analog graceful degradation, binding regime (same
membrane as E2). Analog: u=s*tanh(raw/s)+OU drift sd 0.005
(as C6). Digital: fixed-LSB step 0.05 (as D2 design,
resolution independent of s), s in {0.20, 0.05}.
PASS: analog err(s_low) < digital err(s_low) AND
D_analog = err(0.05)/err(0.20) < D_digital, both seed sets.
This is the original C6/D2 claim retested where saturation
actually binds; a FAIL here is a kept, honest FAIL.

E4 Sign/permutation symmetry exact (sanity: the toy itself
must respect the symmetries the breakers break).
Deterministic explicit trajectories (given theta0, omega,
noise sequence; no rng in controller): controllers
continuous alpha=0.5, hybrid anchor-floor (floor=0.10,
anchor gain 0.12), digital fixed-LSB step 0.05 s=0.05.
Mirror: theta0, omega, noise all negated. Permutation:
fixed random permutation of oscillator indices applied to
theta0, omega, and every noise row. 16 seeds per set
(primary 1..16, robustness 201..216), kappa=0.05, 300 steps.
PASS: max |theta_mirror + theta| < 1e-10 AND max
|theta_perm - perm(theta)| < 1e-10 over all steps,
controllers, and seeds in both sets.

E5 Common-mode drift floor + trusted anchor subset
(breaker: drift-free anchor subset + disagreement
reweighting toward the anchor mean phase). Init uniform,
kappa=0.3, sd_omega=0.01, noise=0.02, alpha=0.2, 300 steps.
Analog output u=-alpha*wrap(theta)+drift, drift OU decay
0.99, stationary sd 0.02. Arms: (a) independent drift per
oscillator; (b) common-mode drift, one OU process shared by
all 64; (c) anchored common-mode: first 16 oscillators are
the trusted anchor subset (drift-free), all oscillators get
extra term -0.8*sin(theta_i - Psi_anchor), Psi_anchor =
mean phase of the anchor subset; (d) exploratory:
anchor-exempt only (subset drift-free, no anchor term) and
anchor-gain sweep [0.2, 0.4] — reported, no claim.
PASS: common err >= 1.5 * independent err AND anchored
err <= 0.70 * common err AND anchored err <= 1.15 *
independent err, both seed sets.

## Exploratory (no claims)

E1 floor/energy/err frontier shape; E2/E3 saturation
fractions and locks; E5 anchor-gain sweep and exempt-only
arm; energies of E2/E3/E5 arms.
