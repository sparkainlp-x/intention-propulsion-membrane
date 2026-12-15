# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""v0.5.0 recalibrated anchor/ternary. Claims frozen in
prereg_v0.5.0.md; fresh seeds 501-564 / 601-664."""
import json
import propulsion as P

def evaluate(seeds):
    r = {}
    kw5 = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    indep = P.aggregate(seeds, P.ctrl_drift, mode="independent", **kw5)
    common = P.aggregate(seeds, P.ctrl_drift, mode="common", **kw5)
    anch = P.aggregate(seeds, P.ctrl_drift_anchor_exempt,
                       mode="anchored", anchor_k=0.8, **kw5)
    r["H1"] = {"independent": indep, "common": common,
               "anchored_exempt_k08": anch,
               "common_over_independent": common["err"]/indep["err"],
               "anchored_over_common": anch["err"]/common["err"],
               "anchored_over_independent": anch["err"]/indep["err"],
               "pass": bool(common["err"] >= 1.5*indep["err"]
                            and anch["err"] <= 0.70*common["err"]
                            and anch["err"] <= 1.15*indep["err"])}
    kw2 = dict(kappa=0.05, sd_omega=0.03, noise=0.03, steps=300)
    plain = P.aggregate(seeds, P.ctrl_digital_fixed, alpha=1.2,
                        s=0.05, step=0.05, sat_level=0.05, **kw2)
    mem = P.aggregate(seeds, P.ctrl_ternary_memory, alpha=1.2,
                      s=0.05, mk=1.0, sat_level=0.05, **kw2)
    r["H2"] = {"plain_ternary": plain, "ternary_memory": mem,
               "err_ratio_memory_over_plain": mem["err"]/plain["err"],
               "pass": bool(mem["err"] <= 0.95*plain["err"]
                            and mem["lock"] >= plain["lock"]-0.05)}
    r["exploratory"] = {
        "anchored_exempt_wrap_k08": P.aggregate(
            seeds, P.ctrl_drift_anchor_exempt, mode="anchored",
            anchor_k=0.8, form="wrap", **kw5),
        "ternary_memory_mk05": P.aggregate(
            seeds, P.ctrl_ternary_memory, alpha=1.2, s=0.05,
            mk=0.5, sat_level=0.05, **kw2)}
    return r

if __name__ == "__main__":
    primary = evaluate(list(range(501, 565)))
    robust = evaluate(list(range(601, 665)))
    with open("results_v0.5.0.json", "w") as f:
        json.dump({"primary": primary, "robustness": robust}, f, indent=2)
    for c in ("H1", "H2"):
        print(c, "PASS" if primary[c]["pass"] else "FAIL",
              "| robust", "PASS" if robust[c]["pass"] else "FAIL")
    print(json.dumps(primary, indent=1))
    print("ROBUST H1 ratios", robust["H1"]["common_over_independent"],
          robust["H1"]["anchored_over_common"],
          robust["H1"]["anchored_over_independent"])
    print("ROBUST H2 ratio", robust["H2"]["err_ratio_memory_over_plain"])
