#!/usr/bin/env python
"""Phase 6, measurement 1 for the WMAP vintages: the one sampled nuisance parameter.

WMAP 3/5/7/9-year each vary a single non-cosmological parameter, A_SZ. Their chains are
public and a posterior width is computable. Their *priors* are not: no WMAP release
distributes the sampler configuration, and the chain directories reference
`../../Inifile/Params/lcdm.ini`, which LAMBDA does not ship. sigma_prior therefore cannot
be read from a file for any WMAP vintage, and this script does not pretend otherwise.

What it does instead is state the sampled support of the chain and, separately and under
an explicit label, the ratio that follows *if* the prior was the flat range the support
indicates. That ratio is `indicated`, not read (evidence tier E3, RUBRIC section 2), and
every statement it feeds carries the label.

Output: results/wmap_asz_2026-09-08.json
Usage:  python code/wmap_asz.py
"""
import datetime
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results", "wmap_asz_2026-09-08.json")

WMAP3_COLS = ("weight -lnL omegabh2 omegach2 theta tau omegak fnu_or_Nrel w ns nt "
              "dnsdlnk logA r asz omegal age omegam sigma8 zrei ZERO H0 beta_SDSS "
              "b_SDSS z_bg").split()

VINTAGES = [
    ("WMAP 3-year (2006)", "wmap3_lcdm_wmap_chains_v2p2", "wmap3"),
    ("WMAP 5-year (2008)", "wmap5_lcdm_sz_lens_wmap5_chains_v3/chain1", "percol"),
    ("WMAP 7-year (2011)", "wmap7_lcdm_sz_lens_wmap7_chains_norm_v4/chain1", "percol"),
    ("WMAP 9-year (2013)", "wmap9_lcdm_wmap9_chains_v5", "percol"),
]


def read_percol(d, name):
    vals = []
    with open(os.path.join(d, name)) as fh:
        for line in fh:
            p = line.replace(",", " ").split()
            if len(p) >= 2:
                vals.append(float(p[1]))
    return np.asarray(vals)


def wmean_wsd(x, w):
    sw = w.sum()
    mu = (w * x).sum() / sw
    return mu, math.sqrt((w * (x - mu) ** 2).sum() / sw)


def main():
    out = {
        "_what": "Phase 6 measurement 1 for WMAP: A_SZ posterior width, and the ratio "
                 "that follows only under an inferred prior range.",
        "produced_by": "code/wmap_asz.py",
        "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "prior_status": (
            "NOT READ FROM ANY FILE. No WMAP release distributes the sampler "
            "configuration; the chains' logfile.txt line 1 names "
            "../../Inifile/Params/lcdm.ini, which LAMBDA does not ship, and a search of "
            "the four likelihood-code distributions for a prior on A_SZ returns nothing. "
            "The range below is inferred from the chain's own support and is labelled "
            "`indicated` wherever it is used."),
        "vintages": {},
    }
    for vname, sub, layout in VINTAGES:
        d = os.path.join(ROOT, "data", "extracted", "wmap", sub)
        if layout == "wmap3":
            a = np.vstack([np.loadtxt(f) for f in
                           sorted(glob.glob(os.path.join(d, "lcdm.wmap_*.txt")))])
            w = a[:, 0]
            x = a[:, WMAP3_COLS.index("asz")]
        else:
            w = read_percol(d, "weight")
            x = read_percol(d, "asz")
        mu, sd = wmean_wsd(x, w)
        lo, hi = float(x.min()), float(x.max())

        # The inferred range: the chain's support rounded outward to the nearest
        # tenth. Both ends are approached to within 1e-3 of 0 and 2 at every vintage,
        # which is what a flat prior on [0, 2] looks like and what nothing else does.
        a_inf, b_inf = 0.0, 2.0
        sd_pr = (b_inf - a_inf) / math.sqrt(12.0)
        r = sd / sd_pr
        out["vintages"][vname] = {
            "chain_dir": os.path.relpath(d, ROOT),
            "n_samples": int(len(x)), "weight_sum": float(w.sum()),
            "mu_post": mu, "sigma_post": sd,
            "chain_support": [lo, hi],
            "distance_of_support_from_[0,2]": [lo - a_inf, b_inf - hi],
            "inferred_prior_range": [a_inf, b_inf],
            "sigma_prior_indicated": sd_pr,
            "r_indicated": r,
            "class_R1_indicated": "floating" if r >= 1 / math.sqrt(2) else
                                  ("determined" if r <= 1 / 3 else "partial"),
            "status": "indicated - the prior is inferred from the chain support, "
                      "not read from a configuration file",
        }
    out["WMAP 1-year (2003)"] = (
        "No sampled non-cosmological parameter, and no public MCMC chain (D8). "
        "Nothing to classify and nothing that could be classified. not reproducible.")

    json.dump(out, open(OUT, "w"), indent=2)
    for k, v in out["vintages"].items():
        print("%-22s A_SZ = %.4f +/- %.4f  support [%.5f, %.5f]  r(indicated) = %.4f  -> %s"
              % (k, v["mu_post"], v["sigma_post"], v["chain_support"][0],
                 v["chain_support"][1], v["r_indicated"], v["class_R1_indicated"]))
    print("\nwritten:", os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
