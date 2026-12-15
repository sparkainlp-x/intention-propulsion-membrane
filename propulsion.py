# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Intention-propulsion membrane: classical toy.

Intention = setpoint/projection vector. Propulsion =
potential-field gradient + PID. Analog output = continuous
control signal with drift/saturation. Metaphor only; no psi,
quantum, consciousness, or manifestation claim.
"""
import numpy as np

def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi

# ---------- membrane ----------
def run_membrane(seed, controller, steps=300, n=64, kappa=0.05,
                 sd_omega=0.01, noise=0.03, init="uniform",
                 delay=0, sat_level=None, **kw):
    rng = np.random.default_rng(seed)
    if init == "uniform":
        theta = rng.uniform(-np.pi, np.pi, n)
    elif init == "zero":
        theta = np.zeros(n)
    elif init == "preload":
        theta = rng.normal(0, 0.1, n)
    else:
        raise ValueError(init)
    omega = rng.normal(0, sd_omega, n)
    drift = np.zeros(n)
    hist = [theta.copy()]
    energy = 0.0
    errs = []
    sat_hits = 0.0
    sat_count = 0
    for t in range(steps):
        seen = hist[max(0, len(hist) - 1 - delay)]
        u, drift = controller(seen, rng, drift, **kw)
        energy += float(np.mean(np.abs(u)))
        if sat_level is not None and t >= steps - 50:
            sat_hits += float(np.mean(np.abs(u) >= 0.9 * sat_level))
            sat_count += 1
        mean_field = np.mean(np.exp(1j * theta))
        coupling = kappa * np.abs(mean_field) * np.sin(
            np.angle(mean_field) - theta)
        theta = theta + omega + coupling + u + rng.normal(0, noise, n)
        hist.append(theta.copy())
        errs.append(float(np.mean(np.abs(wrap(theta)))))
    final_err = float(np.mean(errs[-50:]))
    out = {"lock": float(final_err < 0.20), "err": final_err,
           "energy": energy}
    if sat_level is not None:
        out["sat_frac"] = sat_hits / max(sat_count, 1)
    return out

def ctrl_continuous(theta, rng, drift, alpha=0.5):
    return -alpha * wrap(theta), drift

def ctrl_ifthen(theta, rng, drift, alpha=0.5, trigger=0.25):
    e = wrap(theta)
    return np.where(np.abs(e) > trigger, -alpha * e, 0.0), drift

def ctrl_none(theta, rng, drift):
    return np.zeros_like(theta), drift

def ctrl_woop(theta, rng, drift, expectancy=0.8, gate=0.5, gain=0.3):
    if expectancy >= gate:
        return -gain * np.sin(theta), drift
    return np.zeros_like(theta), drift

def ctrl_analog(theta, rng, drift, alpha=0.8, s=0.1):
    drift = 0.99 * drift + rng.normal(0, 0.005 * np.sqrt(1 - 0.99**2),
                                       size=theta.shape) / 0.005 * 0.005
    # OU drift with stationary sd ~0.005
    u = s * np.tanh((-alpha * wrap(theta)) / s) + drift
    return u, drift

def ctrl_digital(theta, rng, drift, alpha=0.8, s=0.1):
    raw = np.clip(-alpha * wrap(theta), -s, s)
    u = np.where(raw > s / 2, s, np.where(raw < -s / 2, -s, 0.0))
    return u, drift

def aggregate(seeds, controller, **kw):
    rows = [run_membrane(s, controller, **kw) for s in seeds]
    keys = ("lock", "err", "energy") + \
        (("sat_frac",) if "sat_frac" in rows[0] else ())
    return {k: float(np.mean([r[k] for r in rows])) for k in keys}

# ---------- propulsion: potential field + PID ----------
def run_propulsion(seed, planner=False, steps=600, dt=0.1):
    rng = np.random.default_rng(seed)
    x = np.array([-3.0, rng.normal(0, 0.3)])
    v = np.zeros(2)
    target = np.array([3.0, 0.0])
    waypoint = np.array([0.0, 3.2])
    goal = waypoint.copy() if planner else target.copy()
    integral = np.zeros(2)
    path = 0.0
    for t in range(steps):
        if planner and np.linalg.norm(x - waypoint) < 0.3:
            goal = target.copy()
            integral = np.zeros(2)
        # repulsive ridge gradient: U=A exp(-x^2/2sx^2 - y^2/2sy^2)
        A, sx, sy = 4.0, 0.5, 1.5
        e = np.exp(-x[0]**2 / (2 * sx**2) - x[1]**2 / (2 * sy**2))
        grad_u = A * e * np.array([-x[0] / sx**2, -x[1] / sy**2])
        err = goal - x
        integral = np.clip(integral + err * dt, -10, 10)
        force = -grad_u + 0.2 * err + 0.01 * integral - 0.5 * v
        v = v + force * dt
        step = v * dt + rng.normal(0, 0.01, 2)
        x = x + step
        path += float(np.linalg.norm(step))
    dist = float(np.linalg.norm(x - target))
    return {"success": float(dist < 0.25), "dist": dist, "path": path}

def aggregate_propulsion(seeds, planner):
    rows = [run_propulsion(s, planner=planner) for s in seeds]
    return {k: float(np.mean([r[k] for r in rows]))
            for k in ("success", "dist", "path")}

# ---------- stochastic resonance ----------
def run_sr(sigma, seeds=256, steps=2000, dt=0.05, seed0=1):
    rng = np.random.default_rng(seed0)
    x = np.full(seeds, -1.0)
    for t in range(steps):
        x = x + (x - x**3 + 0.12) * dt + sigma * np.sqrt(dt) * \
            rng.normal(0, 1, seeds)
    return {"sigma": sigma, "success": float(np.mean(x > 0)),
            "mean_x": float(np.mean(x))}

# ---------- v0.2.0 ----------
def ctrl_digital_fixed(theta, rng, drift, alpha=0.8, s=0.1, step=0.1):
    raw = np.clip(-alpha * wrap(theta), -s, s)
    return np.round(raw / step) * step, drift

def ctrl_hybrid(theta, rng, drift):
    e = wrap(theta)
    return np.where(np.abs(e) > 0.25, -0.5 * e, -0.1 * np.sin(theta)), drift

def run_propulsion2(seed, steps=600, dt=0.1):
    rng = np.random.default_rng(seed)
    x = np.array([-3.0, rng.normal(0, 0.3)])
    v = np.zeros(2)
    target = np.array([3.0, 0.0])
    goals = [np.array([-1.5, 3.5]), np.array([1.5, 3.5]), target]
    gi = 0
    integral = np.zeros(2)
    path = 0.0
    for t in range(steps):
        if gi < 2 and np.linalg.norm(x - goals[gi]) < 0.8:
            gi += 1
            integral = np.zeros(2)
        goal = goals[gi]
        A, sx, sy = 4.0, 0.5, 1.5
        e = np.exp(-x[0]**2 / (2 * sx**2) - x[1]**2 / (2 * sy**2))
        grad_u = A * e * np.array([-x[0] / sx**2, -x[1] / sy**2])
        err = goal - x
        integral = np.clip(integral + err * dt, -10, 10)
        force = -grad_u + 0.2 * err + 0.01 * integral - 0.5 * v
        v = v + force * dt
        step = v * dt + rng.normal(0, 0.01, 2)
        x = x + step
        path += float(np.linalg.norm(step))
    dist = float(np.linalg.norm(x - target))
    return {"success": float(dist < 0.25), "dist": dist, "path": path}

# ---------- v0.3.0: symmetry auto-correction ----------

def ctrl_hybrid_anchor(theta, rng, drift, floor=0.10, anchor_k=0.12,
                       decay=0.975, trigger=0.25):
    """Hybrid with context-tagged anchor memory.

    drift state slot carries m_i, the EMA of wrap(theta_i):
    persistent deviation (constant detune) is remembered and
    corrected by the anchor term -anchor_k*m_i inside the
    deadband, while step noise averages out of m_i. Breaks
    the instantaneous-gain symmetry of the D3 hybrid, whose
    single inside gain had to trade err against energy.
    floor=0.10, anchor_k=0 reproduces the original hybrid.
    """
    e = wrap(theta)
    m = decay * drift + (1.0 - decay) * e
    u = np.where(np.abs(e) > trigger, -0.5 * e,
                 -floor * np.sin(theta) - anchor_k * m)
    return u, m

def ctrl_ternary_sr(theta, rng, drift, alpha=1.2, s=0.05):
    """Ternary digital with stochastic rounding (dither).

    Unbiased: clip(raw,-s,s) rounds to level s with
    probability raw/s (raw in [0,s]), else 0; mirrored for
    raw<0. Breaks the dead-zone symmetry of plain ternary
    quantization, where every |raw|<s/2 maps to exactly 0.
    """
    raw = np.clip(-alpha * wrap(theta), -s, s)
    p = np.abs(raw) / s
    u = s * np.sign(raw) * (rng.random(theta.shape) < p)
    return u, drift

def ctrl_drift(theta, rng, drift, alpha=0.2, drift_sd=0.02,
               mode="common", anchor_k=0.0, n_anchor=16):
    """Analog output with OU drift; common-mode or independent.

    drift state slot carries the OU process (per-oscillator
    array; in common mode every entry holds the same shared
    value). Anchored mode: first n_anchor oscillators are a
    trusted drift-free subset and every oscillator gets a
    disagreement term toward the anchor mean phase.
    """
    innov = drift_sd * np.sqrt(1 - 0.99**2)
    if mode == "independent":
        drift = 0.99 * drift + rng.normal(0, innov, theta.shape)
        applied = drift
    elif mode in ("common", "anchored", "exempt"):
        shared = 0.99 * drift[0] + rng.normal(0, innov)
        drift = np.full(theta.shape, shared)
        applied = drift.copy()
        if mode in ("anchored", "exempt"):
            applied[:n_anchor] = 0.0
    else:
        raise ValueError(mode)
    u = -alpha * wrap(theta) + applied
    if mode == "anchored" and anchor_k:
        psi_a = np.angle(np.mean(np.exp(1j * theta[:n_anchor])))
        u = u - anchor_k * np.sin(theta - psi_a)
    return u, drift

def run_membrane_explicit(theta0, omega, noise_seq, controller,
                          kappa=0.05, **kw):
    """Deterministic trajectory for exact symmetry checks.

    noise_seq has shape (steps, n). Controller must not draw
    from rng (a dummy generator is passed). Returns the full
    trajectory including theta0, shape (steps+1, n).
    """
    theta = np.array(theta0, dtype=float)
    drift = np.zeros_like(theta)
    rng = np.random.default_rng(0)
    traj = [theta.copy()]
    for t in range(noise_seq.shape[0]):
        u, drift = controller(theta, rng, drift, **kw)
        mean_field = np.mean(np.exp(1j * theta))
        coupling = kappa * np.abs(mean_field) * np.sin(
            np.angle(mean_field) - theta)
        theta = theta + omega + coupling + u + noise_seq[t]
        traj.append(theta.copy())
    return np.array(traj)

# ---------- v0.4.0: recalibration of E2/E3/E5 FAILs ----------

def ctrl_drift_wrap_anchor(theta, rng, drift, alpha=0.2,
                           drift_sd=0.02, mode="anchored",
                           anchor_k=0.8, n_anchor=16):
    """E5 recalibrated: wrap-linear anchor term.

    Same common-mode OU drift + drift-free trusted subset
    as ctrl_drift(mode="anchored"), but the anchor pull is
    -anchor_k*wrap(theta_i - Psi_anchor) instead of
    -anchor_k*sin(theta_i - Psi_anchor). The sine term is
    rotation-invariant and traps the cluster near pi at
    gain 0.8 (E5 FAIL); the wrap-linear term keeps
    sign-correct restoring pull at every phase except
    exactly pi. Frozen in prereg_v0.4.0.md (G1)."""
    innov = drift_sd * np.sqrt(1 - 0.99**2)
    if mode == "independent":
        drift = 0.99 * drift + rng.normal(0, innov, theta.shape)
        applied = drift
    elif mode in ("common", "anchored", "exempt"):
        shared = 0.99 * drift[0] + rng.normal(0, innov)
        drift = np.full(theta.shape, shared)
        applied = drift.copy()
        if mode in ("anchored", "exempt"):
            applied[:n_anchor] = 0.0
    else:
        raise ValueError(mode)
    u = -alpha * wrap(theta) + applied
    if mode == "anchored" and anchor_k:
        psi_a = np.angle(np.mean(np.exp(1j * theta[:n_anchor])))
        u = u - anchor_k * wrap(theta - psi_a)
    return u, drift

def ctrl_ternary_ef(theta, rng, drift, alpha=1.2, s=0.05):
    """E2 recalibrated: error-feedback (sigma-delta) ternary.

    drift state slot carries per-oscillator quantization
    carry c_i. v = clip(raw,-s,s) + c_i; u = ternary
    quantize v at threshold s/2; c_i = v - u. The error
    is remembered and repaid next step, unlike stochastic
    rounding (E2 FAIL) which added variance. Frozen in
    prereg_v0.4.0.md (G2)."""
    raw = np.clip(-alpha * wrap(theta), -s, s)
    v = raw + drift
    u = np.where(v > s / 2, s, np.where(v < -s / 2, -s, 0.0))
    return u, v - u

def ctrl_analog_recal(theta, rng, drift, alpha=1.2, s=0.05):
    """Exploratory only (prereg_v0.4.0.md): saturation-
    recalibrated analog, inverse-tanh pre-distortion
    u = s*tanh(atanh(clip(raw/s,-0.99,0.99))) + OU drift.
    No claim; graceful degradation stays falsified unless
    a future preregistration says otherwise."""
    drift = 0.99 * drift + rng.normal(
        0, 0.005 * np.sqrt(1 - 0.99**2), size=theta.shape)
    raw = -alpha * wrap(theta)
    u = s * np.tanh(np.arctanh(np.clip(raw / s, -0.99, 0.99))) + drift
    return u, drift

# ---------- v0.5.0: recalibrated anchor / ternary ----------

def ctrl_drift_anchor_exempt(theta, rng, drift, alpha=0.2,
                             drift_sd=0.02, mode="anchored",
                             anchor_k=0.8, n_anchor=16,
                             form="sin"):
    """H1 (prereg_v0.5.0.md): trusted anchors are NOT
    pulled by their own anchor term. Non-anchors get
    -anchor_k*sin(theta_i-Psi_anchor) (form="wrap":
    -anchor_k*wrap(theta_i-Psi_anchor), exploratory);
    anchors keep own correction only. Root cause of
    E5/G1: anchors pulled by the term drifted as a
    self-referential cluster."""
    innov = drift_sd * np.sqrt(1 - 0.99**2)
    if mode == "independent":
        drift = 0.99 * drift + rng.normal(0, innov, theta.shape)
        applied = drift
    elif mode in ("common", "anchored", "exempt"):
        shared = 0.99 * drift[0] + rng.normal(0, innov)
        drift = np.full(theta.shape, shared)
        applied = drift.copy()
        if mode in ("anchored", "exempt"):
            applied[:n_anchor] = 0.0
    else:
        raise ValueError(mode)
    u = -alpha * wrap(theta) + applied
    if mode == "anchored" and anchor_k:
        psi_a = np.angle(np.mean(np.exp(1j * theta[:n_anchor])))
        d = wrap(theta - psi_a)
        term = -anchor_k * (np.sin(d) if form == "sin" else d)
        term[:n_anchor] = 0.0
        u = u + term
    return u, drift

def ctrl_ternary_memory(theta, rng, drift, alpha=1.2, s=0.05,
                        decay=0.975, mk=1.0):
    """H2 (prereg_v0.5.0.md): ternary + context anchor
    memory. drift slot carries m_i, EMA of wrap(theta_i);
    raw = clip(-alpha*e - mk*m_i, -s, s), ternary
    quantize at s/2. Persistent detune is remembered
    and corrected; step noise averages out of m_i."""
    e = wrap(theta)
    m = decay * drift + (1.0 - decay) * e
    raw = np.clip(-alpha * e - mk * m, -s, s)
    u = np.where(raw > s / 2, s, np.where(raw < -s / 2, -s, 0.0))
    return u, m
