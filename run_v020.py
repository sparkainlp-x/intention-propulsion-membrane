# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import json
import numpy as np
import propulsion as P

def evaluate(seeds):
    r = {}
    pure = P.aggregate_propulsion(seeds, planner=False)
    rows = [P.run_propulsion2(s) for s in seeds]
    plan = {k: float(np.mean([x[k] for x in rows]))
            for k in ("success", "dist", "path")}
    r["D1"] = {"pure": pure, "planner2": plan,
               "pass": bool(plan["success"] >= 0.90 and
                            plan["success"] >= pure["success"] + 0.30)}
    kw6 = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300)
    analog = {str(s): P.aggregate(seeds, P.ctrl_analog, s=s, **kw6)
              for s in (1.0, 0.4, 0.2, 0.1)}
    digital = {str(s): P.aggregate(seeds, P.ctrl_digital_fixed, s=s, **kw6)
               for s in (1.0, 0.4, 0.2, 0.1)}
    deg_a = analog["0.1"]["err"] / analog["1.0"]["err"]
    deg_d = digital["0.1"]["err"] / digital["1.0"]["err"]
    r["D2"] = {"analog": analog, "digital_fixed": digital,
               "degradation_analog": deg_a, "degradation_digital": deg_d,
               "pass": bool(analog["0.1"]["err"] <= 0.70 * digital["0.1"]["err"]
                            and deg_a < deg_d)}
    kw = dict(kappa=0.05, sd_omega=0.01, noise=0.02, steps=300,
              init="preload")
    cont = P.aggregate(seeds, P.ctrl_continuous, alpha=0.5, **kw)
    hyb = P.aggregate(seeds, P.ctrl_hybrid, **kw)
    r["D3"] = {"continuous": cont, "hybrid": hyb,
               "pass": bool(hyb["energy"] <= 0.60 * cont["energy"] and
                            hyb["lock"] >= cont["lock"] - 0.05 and
                            hyb["err"] <= 2 * cont["err"])}
    return r

if __name__ == "__main__":
    primary = evaluate(list(range(1, 65)))
    robust = evaluate(list(range(201, 265)))
    with open("results_v0.2.0.json", "w") as f:
        json.dump({"primary": primary, "robustness": robust}, f, indent=2)
    for c in primary:
        print(c, "PASS" if primary[c]["pass"] else "FAIL",
              "| robust", "PASS" if robust[c]["pass"] else "FAIL")
    print(json.dumps(primary, indent=1))
