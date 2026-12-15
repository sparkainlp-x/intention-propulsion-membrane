# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import json
import propulsion as P

def evaluate(seeds):
    r = {}
    # C1
    pure = P.aggregate_propulsion(seeds, planner=False)
    plan = P.aggregate_propulsion(seeds, planner=True)
    r["C1"] = {"pure": pure, "planner": plan,
               "pass": bool(plan["success"] >= 0.90 and
                            plan["success"] >= pure["success"] + 0.30)}
    # C2
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    cont = P.aggregate(seeds, P.ctrl_continuous, alpha=0.5, **kw)
    ift = P.aggregate(seeds, P.ctrl_ifthen, alpha=0.5, **kw)
    r["C2"] = {"continuous": cont, "ifthen": ift,
               "pass": bool(ift["energy"] <= 0.70 * cont["energy"] and
                            ift["lock"] >= cont["lock"] - 0.05)}
    # C3
    kw3 = dict(kappa=0.05, sd_omega=0.01, noise=0.03, steps=300,
               init="zero")
    grat = P.aggregate(seeds, P.ctrl_none, **kw3)
    woop = P.aggregate(seeds, P.ctrl_woop, expectancy=0.8, **kw3)
    woop_low = P.aggregate(seeds, P.ctrl_woop, expectancy=0.3, **kw3)
    r["C3"] = {"gratitude": grat, "woop": woop, "woop_low": woop_low,
               "pass": bool(woop["err"] <= 0.50 * grat["err"] and
                            woop["lock"] >= grat["lock"] + 0.30)}
    # C4
    kw4 = dict(sd_omega=0.008, noise=0.03, steps=300)
    both = P.aggregate(seeds, P.ctrl_none, init="preload", kappa=0.1, **kw4)
    pre = P.aggregate(seeds, P.ctrl_none, init="preload", kappa=0.0, **kw4)
    coup = P.aggregate(seeds, P.ctrl_none, init="uniform", kappa=0.1, **kw4)
    r["C4"] = {"both": both, "preload_only": pre, "coupling_only": coup,
               "pass": bool(both["err"] <= 0.70 * min(pre["err"], coup["err"])
                            and both["lock"] >= pre["lock"] + 0.20
                            and both["lock"] >= coup["lock"] + 0.20)}
    # C5
    sigmas = [0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.2]
    sr = [P.run_sr(s, seed0=seeds[0]) for s in sigmas]
    interior = max(sr[1:-1], key=lambda d: d["success"])
    r["C5"] = {"sweep": sr, "peak": interior,
               "pass": bool(interior["success"] >= sr[0]["success"] + 0.20
                            and interior["success"] >= sr[-1]["success"] + 0.10)}
    # C6
    kw6 = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    analog = {str(s): P.aggregate(seeds, P.ctrl_analog, s=s, **kw6)
              for s in (1.0, 0.4, 0.2, 0.1)}
    digital = {str(s): P.aggregate(seeds, P.ctrl_digital, s=s, **kw6)
               for s in (1.0, 0.4, 0.2, 0.1)}
    deg_a = analog["0.1"]["err"] / analog["1.0"]["err"]
    deg_d = digital["0.1"]["err"] / digital["1.0"]["err"]
    r["C6"] = {"analog": analog, "digital": digital,
               "degradation_analog": deg_a, "degradation_digital": deg_d,
               "pass": bool(analog["0.1"]["err"] <= 0.70 * digital["0.1"]["err"]
                            and deg_a < deg_d)}
    return r

def sweeps(seeds):
    out = {}
    out["gain_delay"] = {}
    for alpha in (0.2, 0.5, 1.0, 1.5, 2.2):
        for delay in (0, 1, 2):
            out["gain_delay"][f"a{alpha}_d{delay}"] = P.aggregate(
                seeds, P.ctrl_continuous, alpha=alpha, delay=delay,
                kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    out["noise"] = {str(s): P.aggregate(
        seeds, P.ctrl_continuous, alpha=0.5, kappa=0.05,
        sd_omega=0.01, noise=s, steps=300)
        for s in (0.0, 0.03, 0.1, 0.3)}
    out["coupling_preload"] = {str(k): P.aggregate(
        seeds, P.ctrl_none, init="preload", kappa=k,
        sd_omega=0.008, noise=0.03, steps=300)
        for k in (0.0, 0.02, 0.05, 0.1, 0.3)}
    return out

if __name__ == "__main__":
    primary = evaluate(list(range(1, 65)))
    robust = evaluate(list(range(201, 265)))
    result = {"primary": primary, "robustness": robust,
              "sweeps": sweeps(list(range(1, 65))),
              "pass_primary": sum(primary[c]["pass"] for c in primary),
              "pass_robust": sum(robust[c]["pass"] for c in robust)}
    with open("results_v0.1.0.json", "w") as f:
        json.dump(result, f, indent=2)
    for c in primary:
        print(c, "PASS" if primary[c]["pass"] else "FAIL",
              "| robust", "PASS" if robust[c]["pass"] else "FAIL")
    print(json.dumps(primary, indent=1))
