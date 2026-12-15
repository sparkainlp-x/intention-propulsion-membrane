<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — frozen before measuring

Classical toy only. Intention = setpoint / projection vector.
Propulsion = potential-field gradient + PID controller.
Analog output = continuous control signal with noise, drift,
saturation. No psi, quantum-attraction, consciousness, or
manifestation claim. Deep-research verdict (2026-12-15): real
mechanisms are goal+feedback, PID stability, potential fields,
implementation intentions, WOOP, motor imagery, Kuramoto
coupling, stochastic resonance, common-mode floors.

## Common membrane

N=64 phase oscillators, target phase 0, discrete steps.
theta += omega_i + kappa*R*sin(Psi-theta_i) + u_i + noise,
omega_i ~ Normal(0, sd_omega) fixed per seed, noise per step.
Error = mean |wrap(theta)|. Lock (per seed) = mean error over
final 50 steps < 0.20 rad. 64 paired seeds (1..64), robustness
seeds 201..264 must agree on verdicts. Per-experiment
parameters below are part of the freeze.

## Claims

C1 Planner escapes local minima. 2D agent, start (-3, y0),
y0~Normal(0,0.3), target (3,0), repulsive ridge
A=4, sx=0.5, sy=1.5 at origin. PID (Kp=0.2, Ki=0.01 with
integral clip 10, Kd=0.5, dt=0.1, 600 steps, step noise 0.01).
Pure arm: goal=target. Planner arm: goal=waypoint (0,3.2)
until within 0.3, then target (integral reset on switch).
Success = final distance < 0.25.
PASS: planner success >= 0.90 AND >= pure + 0.30.

C2 If-then gating saves energy at equal lock. Membrane,
init uniform, kappa=0.05, sd_omega=0.01, noise=0.02,
300 steps, alpha=0.5. Continuous: u=-alpha*wrap(theta)
every step. If-then: same u only when |wrap(theta)|>0.25,
else 0. Energy = mean per-agent sum |u|.
PASS: if-then energy <= 0.70 * continuous AND
if-then lock >= continuous lock - 0.05.

C3 WOOP gate prevents fantasy drift. Init theta=0 (as-if),
kappa=0.05, sd_omega=0.01, noise=0.03, 300 steps.
Gratitude: u=0. WOOP: expectancy 0.8 >= gate 0.5, so
obstacle plan active: u=-0.3*sin(theta). (Low-expectancy
arm, gate closed, exploratory only.)
PASS: WOOP final error <= 0.50 * gratitude error AND
WOOP lock >= gratitude lock + 0.30.

C4 Imagery pre-load + coupling beats either alone.
sd_omega=0.008, noise=0.03, 300 steps, u=0.
Arms: pre-load init Normal(0,0.1) with kappa=0.1;
pre-load kappa=0; random uniform init kappa=0.1.
PASS: combined error <= 0.70 * min(single-arm errors) AND
combined lock >= each single-arm lock + 0.20.

C5 Stochastic resonance inverted-U. Double well
dx=(x-x^3+0.12)dt + sigma*sqrt(dt)*Normal, dt=0.05,
2000 steps, x0=-1, 256 seeds, sigma in
[0,0.1,0.2,0.3,0.45,0.6,0.8,1.2]. Success = final x>0.
PASS: interior peak success >= sigma=0 success + 0.20 AND
>= sigma=1.2 success + 0.10.

C6 Analog degrades gracefully vs digital. Membrane init
uniform, kappa=0.05, sd_omega=0.01, noise=0.02, 300 steps,
alpha=0.8, saturation s in [1.0,0.4,0.2,0.1].
Analog: u=s*tanh(u_raw/s) + OU drift (sd 0.005) .
Digital: u=ternary quantize(clip(u_raw,-s,s)) to {-s,0,s}.
PASS: at s=0.1 analog error <= 0.70 * digital error AND
analog degradation err(0.1)/err(1.0) < digital degradation.

## Exploratory sweeps (no claims)

Gain alpha x delay (continuous need lock/energy), noise,
coupling, WOOP low-expectancy arm, planner path length.
