# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""v0.3.0 symmetry auto-correction. Claims frozen in
prereg_v0.3.0.md before measuring; no old threshold moved."""
import json
import numpy as np
import propulsion as P

FLOORS = (0.08, 0.10, 0.13, 0.16, 0.20)

def evaluate(seeds):
    r = {}
    # E1 hybrid anchor-floor sweep (D3 membrane + comparator)
    kw1 = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300,
               init="preload")
    cont = P.aggregate(seeds, P.ctrl_continuous, alpha=0.5, **kw1)
    ref = P.aggregate(seeds, P.ctrl_hybrid_anchor, floor=0.10,
                      anchor_k=0.0, **kw1)
    sweep = {}
    passing = []
    for f in FLOORS:
        a = P.aggregate(seeds, P.ctrl_hybrid_anchor, floor=f,
                        anchor_k=0.12, **kw1)
        a["err_ratio"] = a["err"] / cont["err"]
        a["energy_ratio"] = a["energy"] / cont["energy"]
        a["pass"] = bool(a["err"] <= 2 * cont["err"] and
                         a["energy"] <= 0.65 * cont["energy"] and
                         a["lock"] >= cont["lock"] - 0.05)
        sweep[str(f)] = a
        if a["pass"]:
            passing.append(f)
    r["E1"] = {"continuous": cont, "reference_no_anchor": ref,
               "sweep": sweep, "passing_floors": passing,
               "pass": bool(passing)}

    # E2/E3 saturation-binding regime
    kw2 = dict(kappa=0.05, sd_omega=0.03, noise=0.03, steps=300)
    analog = {f"{s:.2f}": P.aggregate(seeds, P.ctrl_analog, alpha=1.2,
                                  s=s, sat_level=s, **kw2)
              for s in (0.20, 0.05)}
    digital = {f"{s:.2f}": P.aggregate(seeds, P.ctrl_digital_fixed,
                                   alpha=1.2, s=s, step=0.05,
                                   sat_level=s, **kw2)
               for s in (0.20, 0.05)}
    plain = digital["0.05"]  # fixed-LSB step=s at s_low = ternary
    dither = P.aggregate(seeds, P.ctrl_ternary_sr, alpha=1.2,
                         s=0.05, sat_level=0.05, **kw2)
    r["E2"] = {"plain_ternary": plain, "dithered_sr": dither,
               "err_ratio_dithered_over_plain":
                   dither["err"] / plain["err"],
               "pass": bool(dither["err"] <= 0.95 * plain["err"] and
                            dither["lock"] >= plain["lock"] - 0.05)}
    deg_a = analog["0.05"]["err"] / analog["0.20"]["err"]
    deg_d = digital["0.05"]["err"] / digital["0.20"]["err"]
    r["E3"] = {"analog": analog, "digital_fixed": digital,
               "degradation_analog": deg_a,
               "degradation_digital": deg_d,
               "pass": bool(analog["0.05"]["err"] <
                            digital["0.05"]["err"] and deg_a < deg_d)}

    # E4 exact sign/permutation symmetry
    ctrls = [("continuous", P.ctrl_continuous, dict(alpha=0.5)),
             ("hybrid_anchor", P.ctrl_hybrid_anchor,
              dict(floor=0.10, anchor_k=0.12)),
             ("digital_fixed", P.ctrl_digital_fixed,
              dict(alpha=1.2, s=0.05, step=0.05))]
    max_mirror = 0.0
    max_perm = 0.0
    for seed in seeds[:16]:
        rng = np.random.default_rng(seed)
        theta0 = rng.uniform(-np.pi, np.pi, 64)
        omega = rng.normal(0, 0.01, 64)
        noise_seq = rng.normal(0, 0.02, (300, 64))
        perm = rng.permutation(64)
        for _, ctrl, ckw in ctrls:
            traj = P.run_membrane_explicit(theta0, omega, noise_seq,
                                           ctrl, **ckw)
            mirror = P.run_membrane_explicit(-theta0, -omega,
                                             -noise_seq, ctrl, **ckw)
            max_mirror = max(max_mirror,
                             float(np.max(np.abs(mirror + traj))))
            permed = P.run_membrane_explicit(theta0[perm],
                                             omega[perm],
                                             noise_seq[:, perm],
                                             ctrl, **ckw)
            max_perm = max(max_perm, float(np.max(
                np.abs(permed - traj[:, perm]))))
    r["E4"] = {"max_mirror_dev": max_mirror, "max_perm_dev": max_perm,
               "pass": bool(max_mirror < 1e-10 and max_perm < 1e-10)}

    # E5 common-mode drift + trusted anchor subset
    kw5 = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    indep = P.aggregate(seeds, P.ctrl_drift, mode="independent", **kw5)
    common = P.aggregate(seeds, P.ctrl_drift, mode="common", **kw5)
    exempt = P.aggregate(seeds, P.ctrl_drift, mode="exempt", **kw5)
    anchored = {str(k): P.aggregate(seeds, P.ctrl_drift,
                                    mode="anchored", anchor_k=k, **kw5)
                for k in (0.2, 0.4, 0.8)}
    anch = anchored["0.8"]
    r["E5"] = {"independent": indep, "common": common,
               "exempt_only": exempt, "anchored_sweep": anchored,
               "common_over_independent": common["err"] / indep["err"],
               "anchored_over_common": anch["err"] / common["err"],
               "anchored_over_independent": anch["err"] / indep["err"],
               "pass": bool(common["err"] >= 1.5 * indep["err"] and
                            anch["err"] <= 0.70 * common["err"] and
                            anch["err"] <= 1.15 * indep["err"])}
    return r

if __name__ == "__main__":
    primary = evaluate(list(range(1, 65)))
    robust = evaluate(list(range(201, 265)))
    # E1 verdict requires the same floor passing in both sets
    shared = sorted(set(primary["E1"]["passing_floors"]) &
                    set(robust["E1"]["passing_floors"]))
    primary["E1"]["shared_passing_floors"] = shared
    primary["E1"]["pass"] = bool(shared)
    robust["E1"]["shared_passing_floors"] = shared
    robust["E1"]["pass"] = bool(shared)
    with open("results_v0.3.0.json", "w") as f:
        json.dump({"primary": primary, "robustness": robust}, f, indent=2)
    for c in primary:
        print(c, "PASS" if primary[c]["pass"] else "FAIL",
              "| robust", "PASS" if robust[c]["pass"] else "FAIL")
    print(json.dumps(primary, indent=1))
