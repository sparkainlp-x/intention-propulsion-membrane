<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 + v0.2.0

64 paired seeds primary, 64 robustness seeds; every verdict
agrees. Full numbers in results_v0.1.0.json / v0.2.0.json.

| claim | verdict | headline numbers |
|---|---|---|
| C1 planner escapes | FAIL | pure 0.000, planner 0.000 (waypoint in ridge tail) |
| C2 if-then energy | PASS | 2.08 vs 4.88, lock 1.000 both |
| C3 WOOP gate | PASS | err 0.039 vs 0.331, lock 1.000 vs 0.172 |
| C4 imagery+coupling | PASS | err 0.227 lock 0.578 vs singles err>=1.468 |
| C5 stochastic resonance | PASS | 0.000 -> 0.875 (sigma 0.45) -> 0.523 |
| C6 analog graceful | FAIL | err ratio 0.62 holds, degradation inverted |
| D1 two-waypoint planner | PASS | success 1.000 vs 0.000, path 18.5 vs 11.8 |
| D2 fixed-LSB digital | FAIL | degradation ~1.0 both, saturation not binding |
| D3 hybrid stack | FAIL | energy 53% holds, err 2.66x past 2x bar |

Sweeps (exploratory): alpha x delay lock collapses at
alpha>=1.0 with delay>=1 and alpha=2.2 without delay;
alpha<=0.5 survives delay 2 at rising energy. Noise
sigma=0.3 lock 0.000. Coupling beyond kappa=0.1 does not
raise pre-load lock (0.578 flat) — mean drift floor.

Classical toy, metaphor only.
