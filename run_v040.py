# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""v0.4.0 recalibration of E2/E3/E5 FAILs. Claims frozen
in prereg_v0.4.0.md before measuring; fresh seeds
primary 301-364, robustness 401-464."""
import json

import propulsion as P


def evaluate(seeds):
    r = {}
    # G1 wrap-linear anchor, E5 membrane + original bars
    kw5 = dict(kappa=0.3, sd_omega=0.01, noise=0.02, steps=300)
    indep = P.aggregate(seeds, P.ctrl_drift,
                        mode="independent", **kw5)
    common = P.aggregate(seeds, P.ctrl_drift,
                         mode="common", **kw5)
    anch = P.aggregate(seeds, P.ctrl_drift_wrap_anchor,
                       mode="anchored", anchor_k=0.8, **kw5)
    anch04 = P.aggregate(seeds, P.ctrl_drift_wrap_anchor,
                         mode="anchored", anchor_k=0.4, **kw5)
    r["G1"] = {"independent": indep, "common": common,
               "anchored_wrap_k08": anch,
               "common_over_independent":
                   common["err"] / indep["err"],
               "anchored_over_common":
                   anch["err"] / common["err"],
               "anchored_over_independent":
                   anch["err"] / indep["err"],
               "pass": bool(common["err"] >= 1.5 * indep["err"]
                            and anch["err"] <= 0.70 * common["err"]
                            and anch["err"] <= 1.15 * indep["err"])}
    # G2 error-feedback ternary, E2 membrane + original bar
    kw2 = dict(kappa=0.05, sd_omega=0.03, noise=0.03, steps=300)
    plain = P.aggregate(seeds, P.ctrl_digital_fixed, alpha=1.2,
                        s=0.05, step=0.05, sat_level=0.05, **kw2)
    ef = P.aggregate(seeds, P.ctrl_ternary_ef, alpha=1.2,
                     s=0.05, sat_level=0.05, **kw2)
    r["G2"] = {"plain_ternary": plain, "error_feedback": ef,
               "err_ratio_ef_over_plain": ef["err"] / plain["err"],
               "pass": bool(ef["err"] <= 0.95 * plain["err"]
                            and ef["lock"] >= plain["lock"] - 0.05)}
    # G3 analog boundary + precision edge, E3 arms
    analog = {f"{s:.2f}": P.aggregate(seeds, P.ctrl_analog,
                                  alpha=1.2, s=s, sat_level=s,
                                  **kw2)
              for s in (0.20, 0.05)}
    digital = {f"{s:.2f}": P.aggregate(seeds, P.ctrl_digital_fixed,
                                   alpha=1.2, s=s, step=0.05,
                                   sat_level=s, **kw2)
               for s in (0.20, 0.05)}
    deg_a = analog["0.05"]["err"] / analog["0.20"]["err"]
    deg_d = digital["0.05"]["err"] / digital["0.20"]["err"]
    r["G3"] = {"analog": analog, "digital_fixed": digital,
               "degradation_analog": deg_a,
               "degradation_digital": deg_d,
               "pass": bool(deg_a > deg_d
                            and analog["0.20"]["err"]
                            < digital["0.20"]["err"])}
    # exploratory recalibrated analog, no claim
    recal = {f"{s:.2f}": P.aggregate(seeds, P.ctrl_analog_recal,
                                 alpha=1.2, s=s, sat_level=s,
                                 **kw2)
             for s in (0.20, 0.05)}
    r["exploratory"] = {
        "analog_recal": recal,
        "degradation_analog_recal":
            recal["0.05"]["err"] / recal["0.20"]["err"],
        "anchored_wrap_k04": anch04}
    return r


if __name__ == "__main__":
    primary = evaluate(list(range(301, 365)))
    robust = evaluate(list(range(401, 465)))
    with open("results_v0.4.0.json", "w") as f:
        json.dump({"primary": primary, "robustness": robust},
                  f, indent=2)
    for c in ("G1", "G2", "G3"):
        print(c, "PASS" if primary[c]["pass"] else "FAIL",
              "| robust", "PASS" if robust[c]["pass"] else "FAIL")
    print(json.dumps(primary, indent=1))
    print("ROBUST G1", robust["G1"]["anchored_over_common"],
          robust["G1"]["anchored_over_independent"],
          robust["G1"]["common_over_independent"])
    print("ROBUST G2 ratio", robust["G2"]["err_ratio_ef_over_plain"])
    print("ROBUST G3 D", robust["G3"]["degradation_analog"],
          robust["G3"]["degradation_digital"],
          robust["G3"]["analog"]["0.20"]["err"],
          robust["G3"]["digital_fixed"]["0.20"]["err"])
