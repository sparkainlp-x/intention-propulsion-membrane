<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.2.0 — frozen before measuring v0.2

v0.1.0 stays 4/6. C1 failed: planner waypoint (0,3.2) sits
inside the ridge tail; agent overshoots, never enters the
0.3 switch radius, and balances in a second local minimum
near (0.84,3.32). C6 failed on degradation: ternary digital
quantization step scales with saturation s, so smaller s =
finer absolute quantization = smaller error (degradation
0.147, inverted). Analog error at s=0.1 was 0.62x digital.

New claims, corrected designs, same thresholds style:

D1 Two-waypoint planner. Same field/PID/seeds as C1.
Waypoints (-1.5,3.5) then (1.5,3.5) then target, switch
radius 0.8, integral reset each switch.
PASS: success >= 0.90 AND >= pure gradient + 0.30.

D2 Fixed-LSB digital. Same membrane as C6. Digital:
quantize clip(u_raw,-s,s) to fixed step 0.1 (resolution
independent of saturation, as in real converters).
Analog unchanged.
PASS: at s=0.1 analog err <= 0.70 * digital err AND
analog degradation err(0.1)/err(1.0) < digital degradation.

D3 Hybrid stack. Pre-load init Normal(0,0.1), kappa=0.05,
sd_omega=0.01, noise=0.02, 300 steps. Hybrid: if
|wrap(theta)|>0.25 u=-0.5*wrap(theta) else u=-0.1*sin(theta).
Comparator: continuous alpha=0.5, same init.
PASS: hybrid energy <= 0.60 * continuous AND hybrid lock
>= continuous lock - 0.05 AND hybrid err <= 2 * continuous err.
