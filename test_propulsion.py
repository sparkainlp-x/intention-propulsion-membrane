# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
import propulsion as P

def test_wrap():
    assert abs(P.wrap(3 * np.pi) - np.pi) < 1e-9 or abs(P.wrap(3*np.pi)+np.pi)<1e-9

def test_ifthen_saves_energy():
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    c = P.aggregate(range(1, 9), P.ctrl_continuous, alpha=0.5, **kw)
    i = P.aggregate(range(1, 9), P.ctrl_ifthen, alpha=0.5, **kw)
    assert i["energy"] < c["energy"]

def test_planner2_reaches():
    rows = [P.run_propulsion2(s) for s in range(1, 9)]
    assert np.mean([r["success"] for r in rows]) >= 0.75

def test_pure_gradient_trapped():
    rows = [P.run_propulsion(s, planner=False) for s in range(1, 9)]
    assert np.mean([r["success"] for r in rows]) <= 0.25

def test_sr_no_noise_no_escape():
    assert P.run_sr(0.0)["success"] == 0.0

def test_sr_peak_beats_zero():
    assert P.run_sr(0.45)["success"] > P.run_sr(0.0)["success"] + 0.2

def test_woop_gate_closed_is_gratitude():
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.03, steps=100, init="zero")
    a = P.aggregate(range(1, 5), P.ctrl_none, **kw)
    b = P.aggregate(range(1, 5), P.ctrl_woop, expectancy=0.3, **kw)
    assert abs(a["err"] - b["err"]) < 1e-12

def test_analog_beats_digital_err():
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    a = P.aggregate(range(1, 9), P.ctrl_analog, s=0.1, **kw)
    d = P.aggregate(range(1, 9), P.ctrl_digital_fixed, s=0.1, **kw)
    assert a["err"] < d["err"]

# ---------- v0.3.0 ----------
def test_hybrid_anchor_no_anchor_is_original_hybrid():
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300,
              init="preload")
    a = P.aggregate(range(1, 9), P.ctrl_hybrid, **kw)
    b = P.aggregate(range(1, 9), P.ctrl_hybrid_anchor, floor=0.10,
                    anchor_k=0.0, **kw)
    assert abs(a["err"] - b["err"]) < 1e-12
    assert abs(a["energy"] - b["energy"]) < 1e-12

def test_anchor_memory_improves_hybrid_err():
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300,
              init="preload")
    a = P.aggregate(range(1, 17), P.ctrl_hybrid_anchor, floor=0.10,
                    anchor_k=0.0, **kw)
    b = P.aggregate(range(1, 17), P.ctrl_hybrid_anchor, floor=0.10,
                    anchor_k=0.12, **kw)
    assert b["err"] < a["err"]

def test_ternary_sr_unbiased_levels():
    rng = np.random.default_rng(7)
    theta = np.full(20000, -0.02 / 1.2)  # raw = +0.02, s=0.05
    u, _ = P.ctrl_ternary_sr(theta, rng, np.zeros(20000),
                             alpha=1.2, s=0.05)
    assert set(np.unique(u)) <= {0.0, 0.05}
    assert abs(np.mean(u) - 0.02) < 0.002

def test_plain_ternary_equals_fixed_lsb_at_step_equals_s():
    kw = dict(kappa=0.05, sd_omega=0.03, noise=0.03, steps=100)
    a = P.aggregate(range(1, 5), P.ctrl_digital, alpha=1.2, s=0.05, **kw)
    b = P.aggregate(range(1, 5), P.ctrl_digital_fixed, alpha=1.2,
                    s=0.05, step=0.05, **kw)
    assert abs(a["err"] - b["err"]) < 1e-12

def test_mirror_symmetry_exact():
    rng = np.random.default_rng(3)
    theta0 = rng.uniform(-np.pi, np.pi, 64)
    omega = rng.normal(0, 0.01, 64)
    noise_seq = rng.normal(0, 0.02, (300, 64))
    traj = P.run_membrane_explicit(theta0, omega, noise_seq,
                                   P.ctrl_hybrid_anchor,
                                   floor=0.10, anchor_k=0.12)
    mirror = P.run_membrane_explicit(-theta0, -omega, -noise_seq,
                                     P.ctrl_hybrid_anchor,
                                     floor=0.10, anchor_k=0.12)
    assert np.max(np.abs(mirror + traj)) < 1e-10

def test_permutation_symmetry_exact():
    rng = np.random.default_rng(4)
    theta0 = rng.uniform(-np.pi, np.pi, 64)
    omega = rng.normal(0, 0.01, 64)
    noise_seq = rng.normal(0, 0.02, (300, 64))
    perm = rng.permutation(64)
    traj = P.run_membrane_explicit(theta0, omega, noise_seq,
                                   P.ctrl_continuous, alpha=0.5)
    permed = P.run_membrane_explicit(theta0[perm], omega[perm],
                                     noise_seq[:, perm],
                                     P.ctrl_continuous, alpha=0.5)
    assert np.max(np.abs(permed - traj[:, perm])) < 1e-10

def test_common_mode_drift_worse_than_independent():
    kw = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    i = P.aggregate(range(1, 17), P.ctrl_drift, mode="independent", **kw)
    c = P.aggregate(range(1, 17), P.ctrl_drift, mode="common", **kw)
    assert c["err"] > 1.3 * i["err"]

def test_anchor_subset_moderate_gain_restores_common_mode():
    # Measured v0.3.0: anchor_k=0.2 restores (err ratio ~0.56);
    # the frozen E5 claim at anchor_k=0.8 FAILS (cluster trap,
    # disagreement term is rotation-invariant). Both kept.
    kw = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    c = P.aggregate(range(1, 17), P.ctrl_drift, mode="common", **kw)
    a = P.aggregate(range(1, 17), P.ctrl_drift, mode="anchored",
                    anchor_k=0.2, **kw)
    assert a["err"] < 0.8 * c["err"]

def test_anchor_gain_too_high_traps_cluster():
    kw = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    c = P.aggregate(range(1, 17), P.ctrl_drift, mode="common", **kw)
    a = P.aggregate(range(1, 17), P.ctrl_drift, mode="anchored",
                    anchor_k=0.8, **kw)
    assert a["err"] > c["err"]

# ---------- v0.4.0 / v0.5.0 recalibration ----------
def test_wrap_anchor_high_gain_still_traps():
    # G1 FAIL kept: wrap-linear term at k=0.8, anchors pulled
    kw = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    c = P.aggregate(range(301, 317), P.ctrl_drift, mode="common", **kw)
    a = P.aggregate(range(301, 317), P.ctrl_drift_wrap_anchor,
                    mode="anchored", anchor_k=0.8, **kw)
    assert a["err"] > c["err"]

def test_exempt_anchor_restores_at_gain_08():
    # H1: anchors not pulled by their own term
    kw = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    c = P.aggregate(range(501, 517), P.ctrl_drift, mode="common", **kw)
    a = P.aggregate(range(501, 517), P.ctrl_drift_anchor_exempt,
                    mode="anchored", anchor_k=0.8, **kw)
    assert a["err"] < 0.7 * c["err"]

def test_ternary_memory_beats_plain():
    kw = dict(kappa=0.05, sd_omega=0.03, noise=0.03, steps=300)
    p = P.aggregate(range(501, 517), P.ctrl_digital_fixed,
                    alpha=1.2, s=0.05, step=0.05, **kw)
    m = P.aggregate(range(501, 517), P.ctrl_ternary_memory,
                    alpha=1.2, s=0.05, mk=1.0, **kw)
    assert m["err"] < 0.95 * p["err"]

def test_error_feedback_levels_ternary():
    rng = np.random.default_rng(1)
    theta = rng.uniform(-1, 1, 1000)
    u, carry = P.ctrl_ternary_ef(theta, rng, np.zeros(1000))
    assert set(np.unique(u)) <= {-0.05, 0.0, 0.05}
