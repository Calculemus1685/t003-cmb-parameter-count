#!/usr/bin/env python
"""Phase 6, measurement 2: how far the six cosmological parameters' uncertainties move
when the nuisance parameters are marginalised over versus held fixed. METHOD.md 5.6.

METHOD 5.6 fixes an order of preference and this script records where it landed.

  1. A published chain of the same data combination with the nuisances not varied.
     A `plik_lite` baseline chain is not held: it lives in a PLA product this project
     could not retrieve. NOT AVAILABLE.
  2. Importance reweighting onto the nuisance-fixed case. Requires evaluating clik.
     NOT AVAILABLE.
  3. The conditional width: the weighted sd of each cosmological parameter over the
     chain samples whose nuisances lie within a fixed distance of their best fit.
     Computable, and computed here -- but at 21 nuisance dimensions the slab that would
     be thin enough to mean "fixed" retains no samples at all. The retained weight is
     printed for every threshold so the failure is visible rather than asserted.
  4. Therefore, and logged as ASSUMPTIONS A31: the Gaussian conditional. The target of
     item 3 is the conditional distribution p(theta | nu = nu_hat, d), which for a
     joint posterior with covariance C is the Schur complement
         C_cond = C_cc - C_cn C_nn^{-1} C_nc,
     exact for a Gaussian posterior and estimated here from the chain's own weighted
     covariance. It is the same target as item 3, estimated without a slab, and item 3
     is run beside it at every thickness that retains samples so the two can be
     compared where both exist.

Conditioning on the nuisances is not an approximation to holding them fixed: the
conditional of the posterior at nu = nu_hat is proportional to L(theta, nu_hat) pi(theta),
i.e. exactly the posterior of a run with the nuisances fixed there. The Gaussian step is
in estimating that conditional, not in the meaning of it.

Output: results/nuisance_impact_2026-09-08.json
Usage:  python code/nuisance_impact.py
"""
import datetime
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paramfiles  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AUDIT = os.path.join(ROOT, "results", "parameter_audit_2026-09-08.json")
OUT = os.path.join(ROOT, "results", "nuisance_impact_2026-09-08.json")

VINTAGES = {
    "Planck 2018 (PR3)": {
        "dir": os.path.join(ROOT, "data", "extracted", "chains_PR3_base_plikHM",
                            "base", "plikHM_TTTEEE_lowl_lowE_lensing"),
        "stem": "base_plikHM_TTTEEE_lowl_lowE_lensing", "nchain": 4,
        "groups": {
            "calibration (calPlanck, cal0, cal2)": ["calPlanck", "cal0", "cal2"],
            "galactic dust TT (kgal*)": ["kgal100", "kgal143", "kgal143217", "kgal217"],
            "galactic dust TE (galfTE*)": ["galfTE100", "galfTE100143", "galfTE100217",
                                           "galfTE143", "galfTE143217", "galfTE217"],
            "point sources (aps*)": ["aps100", "aps143", "aps143217", "aps217"],
            "SZ and CIB (acib217, asz143, aksz, xi)": ["acib217", "asz143", "aksz", "xi"],
        },
    },
    "Planck 2013 (PR1)": {
        "dir": os.path.join(ROOT, "data", "extracted", "chains_PR1",
                            "base_planck_lowl_lowLike", "base", "planck_lowl_lowLike"),
        "stem": "base_planck_lowl_lowLike", "nchain": 8,
        "groups": {
            "calibration (cal0, cal2)": ["cal0", "cal2"],
            "beam eigenmode (bm_1_1)": ["bm_1_1"],
            "point sources (aps*, psr)": ["aps100", "aps143", "aps217", "psr"],
            "CIB (acib143, acib217, cibr, ncib)": ["acib143", "acib217", "cibr", "ncib"],
            "SZ (asz143, aksz, xi)": ["asz143", "aksz", "xi"],
        },
    },
}

COSMO = ["omegabh2", "omegach2", "theta", "tau", "logA", "ns"]


def wcov(X, w):
    """Weighted mean vector and weighted covariance matrix, denominator sum(w)."""
    sw = w.sum()
    mu = (w[:, None] * X).sum(axis=0) / sw
    Y = X - mu
    return mu, (Y * w[:, None]).T @ Y / sw


def read_minimum(path):
    """The run's best fit: `index value name label` lines after a two-line header."""
    out = {}
    for line in open(path):
        p = line.split()
        if len(p) >= 3:
            try:
                out[p[2]] = float(p[1])
            except ValueError:
                continue
    return out


def do_vintage(vname, cfg, audit):
    d, stem, nch = cfg["dir"], cfg["stem"], cfg["nchain"]
    v = audit["vintages"][vname]
    names = [e["name"] for e in
             paramfiles.read_paramnames(os.path.join(d, stem + ".paramnames"))]
    col = {n: 2 + k for k, n in enumerate(names)}

    sampled = [rr["name"] for rr in v["table"] if rr["klass"] in ("C", "U")]
    nuis = [n for n in sampled if n not in COSMO]
    idx_c = [sampled.index(n) for n in COSMO]
    idx_n = [sampled.index(n) for n in nuis]

    chains = [np.loadtxt(os.path.join(d, "%s_%d.txt" % (stem, i))) for i in range(1, nch + 1)]
    A = np.vstack(chains)
    w = A[:, 0]
    X = np.column_stack([A[:, col[n]] for n in sampled])
    mu, C = wcov(X, w)

    sd_marg = np.sqrt(np.diag(C))

    def conditional_sd(fix_idx):
        """sd of each cosmological parameter with the parameters in fix_idx held fixed
        and every other sampled parameter still marginalised over."""
        keep = [i for i in range(len(sampled)) if i not in fix_idx]
        Ck = C[np.ix_(keep, keep)]
        pos = {j: k for k, j in enumerate(keep)}
        if not fix_idx:
            return np.array([math.sqrt(Ck[pos[i], pos[i]]) for i in idx_c])
        Ccc = Ck[np.ix_([pos[i] for i in idx_c], [pos[i] for i in idx_c])]
        Ccn = C[np.ix_(idx_c, fix_idx)]
        Cnn = C[np.ix_(fix_idx, fix_idx)]
        Ccond = Ccc - Ccn @ np.linalg.solve(Cnn, Ccn.T)
        return np.sqrt(np.diag(Ccond))

    sd_fixed_all = conditional_sd(idx_n)
    sd_marg_c = np.array([sd_marg[i] for i in idx_c])

    per_group = {}
    for gname, gnames in cfg["groups"].items():
        gi = [sampled.index(n) for n in gnames if n in sampled]
        sdg = conditional_sd(gi)
        per_group[gname] = {
            "parameters": [n for n in gnames if n in sampled],
            "sigma_fixed_over_marginal": {c: float(sdg[k] / sd_marg_c[k])
                                          for k, c in enumerate(COSMO)},
        }

    # --- METHOD 5.6 item 3, run to the point where it breaks --------------------
    best = read_minimum(os.path.join(d, stem + ".minimum"))
    nu_hat = np.array([best[n] for n in nuis])
    Nu = np.column_stack([A[:, col[n]] for n in nuis])
    sd_nu = np.array([sd_marg[sampled.index(n)] for n in nuis])
    Cnn = C[np.ix_(idx_n, idx_n)]
    Dm = Nu - nu_hat
    maha = np.einsum("ij,jk,ik->i", Dm, np.linalg.inv(Cnn), Dm)

    slice_rule = {}
    for label, dist in (("fraction of the marginal width, max_j |nu_j-nu_hat_j|/sigma_j",
                         np.abs(Dm / sd_nu).max(axis=1)),
                        ("fraction of the best-fit value, max_j |nu_j-nu_hat_j|/|nu_hat_j|",
                         np.abs(Dm / np.where(np.abs(nu_hat) > 0, nu_hat, np.nan)).max(axis=1)),
                        ("Mahalanobis radius in the nuisance block", np.sqrt(maha))):
        rows = []
        for thr in (0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0):
            m = dist <= thr
            kept_w = float(w[m].sum())
            row = {"threshold": thr, "samples_kept": int(m.sum()),
                   "weight_kept": kept_w,
                   "weight_fraction": kept_w / float(w.sum())}
            if m.sum() >= 200:
                _, Cs = wcov(X[m], w[m])
                row["sigma_slice_over_marginal"] = {
                    c: float(math.sqrt(Cs[idx_c[k], idx_c[k]]) / sd_marg_c[k])
                    for k, c in enumerate(COSMO)}
            else:
                row["sigma_slice_over_marginal"] = None
                row["note"] = "fewer than 200 samples; no width computed"
            rows.append(row)
        slice_rule[label] = rows

    # --- does the chain covariance match the one the release shipped? -----------
    shipped = None
    p = os.path.join(d, "dist", stem + ".covmat")
    if os.path.isfile(p):
        hdr = open(p).readline().lstrip("#").split()
        M = np.loadtxt(p)
        if hdr == sampled:
            shipped = {
                "file": os.path.relpath(p, ROOT),
                "order_matches_sampled_list": True,
                "max_rel_dev_of_diagonal": float(
                    np.max(np.abs(np.sqrt(np.diag(M)) / sd_marg - 1.0))),
                "max_abs_dev_of_correlation": float(np.max(np.abs(
                    M / np.outer(np.sqrt(np.diag(M)), np.sqrt(np.diag(M)))
                    - C / np.outer(sd_marg, sd_marg)))),
            }
        else:
            shipped = {"file": os.path.relpath(p, ROOT),
                       "order_matches_sampled_list": False,
                       "header": hdr}

    return {
        "vintage": vname,
        "n_sampled": len(sampled), "n_nuisance": len(nuis),
        "nuisance_names": nuis,
        "sigma_marginal": {c: float(sd_marg_c[k]) for k, c in enumerate(COSMO)},
        "sigma_fixed_all_nuisances": {c: float(sd_fixed_all[k]) for k, c in enumerate(COSMO)},
        "ratio_fixed_over_marginal": {c: float(sd_fixed_all[k] / sd_marg_c[k])
                                      for k, c in enumerate(COSMO)},
        "inflation_marginal_over_fixed": {c: float(sd_marg_c[k] / sd_fixed_all[k])
                                          for k, c in enumerate(COSMO)},
        "per_nuisance_group": per_group,
        "method_5_6_item_3_slices": slice_rule,
        "best_fit_nuisances": {n: float(x) for n, x in zip(nuis, nu_hat)},
        "shipped_covmat_check": shipped,
        "estimator": "Gaussian conditional (Schur complement) on the chain's weighted "
                     "covariance; METHOD 5.6 item 4 as added by ASSUMPTIONS A31",
        "label": "indicated - a conditional estimated under a Gaussian approximation to "
                 "the posterior, not a rerun with the nuisances fixed",
    }


def main():
    audit = json.load(open(AUDIT))
    res = {
        "_what": "Phase 6 measurement 2: the six cosmological parameters' widths with "
                 "the nuisances marginalised over against held at their best fit.",
        "produced_by": "code/nuisance_impact.py",
        "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method_5_6_preference_reached": "item 4 (see the module docstring and A31); "
                                         "items 1 and 2 are not available and item 3 "
                                         "retains no samples at a thickness that means "
                                         "'fixed'",
        "vintages": {},
        "not_testable": {
            "Planck 2015 (PR2)": "no baseline chain held; not reproducible",
            "WMAP 1-year (2003)": "no public chain, and no nuisance parameter to fix",
            "WMAP 3/5/7/9-year": "chains held and the test is possible with the single "
                                 "nuisance A_SZ; reported in this file",
        },
    }
    for vname, cfg in VINTAGES.items():
        res["vintages"][vname] = do_vintage(vname, cfg, audit)

    # WMAP: one nuisance, so the conditional is a single correlation coefficient.
    wm = {}
    for vname, sub, layout in (
            ("WMAP 3-year (2006)", "wmap3_lcdm_wmap_chains_v2p2", "wmap3"),
            ("WMAP 5-year (2008)", "wmap5_lcdm_sz_lens_wmap5_chains_v3/chain1", "percol"),
            ("WMAP 7-year (2011)", "wmap7_lcdm_sz_lens_wmap7_chains_norm_v4/chain1", "percol"),
            ("WMAP 9-year (2013)", "wmap9_lcdm_wmap9_chains_v5", "percol")):
        d = os.path.join(ROOT, "data", "extracted", "wmap", sub)
        if layout == "wmap3":
            import glob
            cols = ("weight -lnL omegabh2 omegach2 theta tau omegak fnu_or_Nrel w ns nt "
                    "dnsdlnk logA r asz omegal age omegam sigma8 zrei ZERO H0 beta_SDSS "
                    "b_SDSS z_bg").split()
            a = np.vstack([np.loadtxt(f) for f in
                           sorted(glob.glob(os.path.join(d, "lcdm.wmap_*.txt")))])
            w = a[:, 0]
            get = lambda n: a[:, cols.index(n)]  # noqa: E731
            cosmo_here = ["omegabh2", "omegach2", "theta", "tau", "ns", "logA"]
        else:
            def rc(name):
                vals = []
                for line in open(os.path.join(d, name)):
                    p = line.replace(",", " ").split()
                    if len(p) >= 2:
                        vals.append(float(p[1]))
                return np.asarray(vals)
            w = rc("weight")
            get = rc
            cosmo_here = ["omegabh2", "omegach2", "omegal", "tau", "ns002", "a002"]
        X = np.column_stack([get(n) for n in cosmo_here] + [get("asz")])
        _, C = wcov(X, w)
        sd = np.sqrt(np.diag(C))
        rho = C[:-1, -1] / (sd[:-1] * sd[-1])
        wm[vname] = {
            "sampled_cosmological_names_in_this_release": cosmo_here,
            "correlation_with_A_SZ": {n: float(r) for n, r in zip(cosmo_here, rho)},
            "ratio_fixed_over_marginal": {n: float(math.sqrt(1 - r ** 2))
                                          for n, r in zip(cosmo_here, rho)},
            "note": "with one nuisance the conditional sd is sigma*sqrt(1-rho^2) exactly, "
                    "under the same Gaussian approximation as the Planck rows",
        }
    res["wmap"] = wm

    json.dump(res, open(OUT, "w"), indent=2)

    for vname in VINTAGES:
        v = res["vintages"][vname]
        print("==", vname, " (%d nuisances)" % v["n_nuisance"])
        if v["shipped_covmat_check"]:
            s = v["shipped_covmat_check"]
            if s.get("order_matches_sampled_list"):
                print("   shipped .covmat: diagonal agrees to %.2e, correlations to %.2e"
                      % (s["max_rel_dev_of_diagonal"], s["max_abs_dev_of_correlation"]))
        print("   %-10s %-12s %-12s %-8s %s" % ("param", "sigma_marg", "sigma_fixed",
                                                "ratio", "inflation from marginalising"))
        for c in COSMO:
            print("   %-10s %-12.5g %-12.5g %-8.4f x%.3f"
                  % (c, v["sigma_marginal"][c], v["sigma_fixed_all_nuisances"][c],
                     v["ratio_fixed_over_marginal"][c], v["inflation_marginal_over_fixed"][c]))
        print("   -- METHOD 5.6 item 3, weight retained by the slab:")
        for label, rows in v["method_5_6_item_3_slices"].items():
            print("      %s" % label)
            for r in rows:
                got = ("sigma/sigma_marg(omegach2) = %.3f" %
                       r["sigma_slice_over_marginal"]["omegach2"]
                       if r["sigma_slice_over_marginal"] else r.get("note", ""))
                print("        thr %-5.2f  samples %-7d weight frac %.3e  %s"
                      % (r["threshold"], r["samples_kept"], r["weight_fraction"], got))
        print("   -- one group of nuisances fixed at a time:")
        for g, e in v["per_nuisance_group"].items():
            print("      %-42s %s" % (g, "  ".join(
                "%s %.3f" % (c, e["sigma_fixed_over_marginal"][c]) for c in COSMO)))
    print()
    for k, v in res["wmap"].items():
        print("%-22s A_SZ correlations: %s" % (k, "  ".join(
            "%s %+.3f" % (n, r) for n, r in v["correlation_with_A_SZ"].items())))
        print("%-22s ratio fixed/marginal: %s" % ("", "  ".join(
            "%s %.3f" % (n, r) for n, r in v["ratio_fixed_over_marginal"].items())))
    print("\nwritten:", os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
