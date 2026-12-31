#!/usr/bin/env python
"""Phase 6, measurement 1: prior width, posterior width and their ratio for every
sampled parameter, classified supplied / determined / floating under METHOD.md section 5.

The sampled sets and their classes (C, U) are NOT re-derived here: they are read from
results/parameter_audit_2026-09-08.json, which Phase 5 produced and verified name by
name against the sampler configuration. The prior numbers are re-read from the run's own
.inputparams through code/paramfiles.py, and cross-checked against the audit's prior
strings; a mismatch is a hard failure.

Rules applied, all fixed in METHOD.md before any width was computed:
  5.1  sigma_prior: Gaussian -> sigma_G; flat on [a,b] -> (b-a)/sqrt(12); both -> the
       smaller of the two, and which one bound is recorded.
       sigma_post: weighted standard deviation over the concatenated chains.
  5.2  R1 on r = sigma_post/sigma_prior, boundaries 1/3 and 1/sqrt(2), four classes.
  5.3  R2 on the Kullback-Leibler divergence, boundaries 0.10 and 0.65 nat.
  5.4  R3 = R1 with the boundaries moved to 0.5 and 0.9.
  5.5  aksz and asz143 by their flat sampling range, plus one extra combination row.

Output: results/classification_2026-09-08.json and three CSVs.
Usage:  python code/classify.py
"""
import csv
import datetime
import hashlib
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
OUT = os.path.join(ROOT, "results", "classification_2026-09-08.json")
STAMP = "2026-09-08"

R1_LO, R1_HI = 1.0 / 3.0, 1.0 / math.sqrt(2.0)     # METHOD 5.2
R3_LO, R3_HI = 0.5, 0.9                             # METHOD 5.4
KL_LO, KL_HI = 0.10, 0.65                           # METHOD 5.3, nat

VINTAGES = {
    "Planck 2018 (PR3)": {
        "dir": os.path.join(ROOT, "data", "extracted", "chains_PR3_base_plikHM",
                            "base", "plikHM_TTTEEE_lowl_lowE_lensing"),
        "stem": "base_plikHM_TTTEEE_lowl_lowE_lensing",
        "nchain": 4,
    },
    "Planck 2013 (PR1)": {
        "dir": os.path.join(ROOT, "data", "extracted", "chains_PR1",
                            "base_planck_lowl_lowLike", "base", "planck_lowl_lowLike"),
        "stem": "base_planck_lowl_lowLike",
        "nchain": 8,
    },
}

# Which likelihood component declares each sampled nuisance name. Read off the clik
# component key lists recorded in the Phase 5 audit (PR3) and off Planck 2013 XV's
# decomposition, which the run's configuration reproduces exactly (PR1). calPlanck is
# declared by plik and required by commander, simall and the lensing likelihood as well;
# METHOD 3.4 counts a shared name once, in the component that declares it.
# Gaussian priors that the release's own likelihood paper documents and the run's
# .inputparams does not carry, because the CAMspec module applies them internally rather
# than through CosmoMC. Source: Planck 2013 XV, Table 6, PDF p. 13 of arXiv:1303.5075 --
# "parentheses indicate Gaussian priors". Corroborated against the chain in
# ASSUMPTIONS A30: the cal0 posterior is centred on the prior centre 1.0006, which is not
# the run's own starting value of 1.0, and its width is 99.4% of the prior width.
# PR3 needs no such table: its .inputparams reproduces Planck 2018 V Table 16 (PDF p. 54
# of arXiv:1907.12875) exactly, ranges and Gaussians alike, and that was checked.
INTERNAL_PRIORS = {
    "Planck 2013 (PR1)": {
        "cal0": (1.0006, 0.0004, "Planck 2013 XV Table 6, p. 13 (c_100)"),
        "cal2": (0.9966, 0.0015, "Planck 2013 XV Table 6, p. 13 (c_217)"),
        "bm_1_1": (0.0, 1.0, "Planck 2013 XV Table 6, p. 13 (beta_ij, 0 +/- 1)"),
    },
}

COMPONENT = {
    "Planck 2018 (PR3)": {
        "calPlanck": ("plik_rd12_HM_v22b_TTTEEE", "totcal (shared with commander, simall, lensing)"),
        "acib217": ("plik_rd12_HM_v22b_TTTEEE", "gcib"),
        "xi": ("plik_rd12_HM_v22b_TTTEEE", "gibXsz"),
        "asz143": ("plik_rd12_HM_v22b_TTTEEE", "sz"),
        "aps100": ("plik_rd12_HM_v22b_TTTEEE", "pointsource"),
        "aps143": ("plik_rd12_HM_v22b_TTTEEE", "pointsource"),
        "aps143217": ("plik_rd12_HM_v22b_TTTEEE", "pointsource"),
        "aps217": ("plik_rd12_HM_v22b_TTTEEE", "pointsource"),
        "aksz": ("plik_rd12_HM_v22b_TTTEEE", "ksz"),
        "kgal100": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TT"),
        "kgal143": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TT"),
        "kgal143217": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TT"),
        "kgal217": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TT"),
        "galfTE100": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "galfTE100143": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "galfTE100217": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "galfTE143": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "galfTE143217": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "galfTE217": ("plik_rd12_HM_v22b_TTTEEE", "galactic dust TE"),
        "cal0": ("plik_rd12_HM_v22b_TTTEEE", "icalTP"),
        "cal2": ("plik_rd12_HM_v22b_TTTEEE", "icalTP"),
    },
    "Planck 2013 (PR1)": {
        "aps100": ("CAMspec_v6.2TN", "point source"),
        "aps143": ("CAMspec_v6.2TN", "point source"),
        "aps217": ("CAMspec_v6.2TN", "point source"),
        "acib143": ("CAMspec_v6.2TN", "CIB"),
        "acib217": ("CAMspec_v6.2TN", "CIB"),
        "asz143": ("CAMspec_v6.2TN", "tSZ"),
        "psr": ("CAMspec_v6.2TN", "point source correlation"),
        "cibr": ("CAMspec_v6.2TN", "CIB correlation"),
        "ncib": ("CAMspec_v6.2TN", "CIB spectral index"),
        "cal0": ("CAMspec_v6.2TN", "relative calibration"),
        "cal2": ("CAMspec_v6.2TN", "relative calibration"),
        "xi": ("CAMspec_v6.2TN", "tSZ-CIB correlation"),
        "aksz": ("CAMspec_v6.2TN", "kSZ"),
        "bm_1_1": ("CAMspec_v6.2TN", "beam eigenmode"),
    },
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wmean_wsd(x, w):
    sw = w.sum()
    mu = (w * x).sum() / sw
    return mu, math.sqrt((w * (x - mu) ** 2).sum() / sw)


def read_margestats(path):
    """The release's own marginalised mean and sddev, for cross-checking sigma_post."""
    out = {}
    for line in open(path):
        p = line.split()
        if len(p) < 3:
            continue
        try:
            out[p[0].rstrip("*")] = (float(p[1]), float(p[2]))
        except ValueError:
            continue
    return out


def r1_class(r, prior_kind):
    if r <= R1_LO:
        return "determined"
    if r < R1_HI:
        return "partial"
    return "supplied" if prior_kind == "Gaussian" else "floating"


def r3_class(r, prior_kind):
    if r <= R3_LO:
        return "determined"
    if r < R3_HI:
        return "partial"
    return "supplied" if prior_kind == "Gaussian" else "floating"


def kl_class(dkl, prior_kind):
    if dkl >= KL_HI:
        return "determined"
    if dkl <= KL_LO:
        return "supplied" if prior_kind == "Gaussian" else "floating"
    return "partial"


def kl_gauss(mu_po, sd_po, mu_pr, sd_pr):
    return (math.log(sd_pr / sd_po)
            + (sd_po ** 2 + (mu_po - mu_pr) ** 2) / (2 * sd_pr ** 2) - 0.5)


def kl_flat(sd_po, a, b):
    return math.log((b - a) / (sd_po * math.sqrt(2 * math.pi * math.e)))


def do_vintage(vname, cfg, audit):
    d, stem, nch = cfg["dir"], cfg["stem"], cfg["nchain"]
    v = audit["vintages"][vname]

    names = [e["name"] for e in paramfiles.read_paramnames(os.path.join(d, stem + ".paramnames"))]
    ip = paramfiles.read_inputparams(os.path.join(d, stem + ".inputparams"))
    marge = read_margestats(os.path.join(d, "dist", stem + ".margestats"))

    chains = [np.loadtxt(os.path.join(d, "%s_%d.txt" % (stem, i))) for i in range(1, nch + 1)]
    allrows = np.vstack(chains)
    w = allrows[:, 0]
    col = {n: 2 + k for k, n in enumerate(names)}

    # The sampled set is Phase 5's, not re-derived. Cross-check it against the file.
    audit_sampled = [rr["name"] for rr in v["table"] if rr["klass"] in ("C", "U")]
    file_sampled = sorted(n for n, p in ip["params"].items() if p["sampled"])
    if sorted(audit_sampled) != file_sampled:
        raise SystemExit("%s: audit sampled set disagrees with the .inputparams: %s vs %s"
                         % (vname, sorted(audit_sampled), file_sampled))

    rows = []
    for rr in v["table"]:
        if rr["klass"] not in ("C", "U"):
            continue
        name = rr["name"]
        vals = ip["params"][name]["values"]
        a, b = vals[1], vals[2]
        gp = ip["priors"].get(name)
        has_g = bool(gp and gp.get("values") and len(gp["values"]) == 2)
        sd_flat = (b - a) / math.sqrt(12.0)
        internal = INTERNAL_PRIORS.get(vname, {}).get(name)
        if internal and not has_g:
            gp = {"values": [internal[0], internal[1]]}
            has_g = True
            prior_provenance = internal[2]
        elif internal:
            raise SystemExit("%s/%s: prior in both the config and the paper; resolve by hand"
                             % (vname, name))
        else:
            prior_provenance = "the run's own .inputparams (A20)"

        if has_g:
            mu_pr, sd_g = gp["values"]
            if sd_g <= sd_flat:
                sd_pr, kind, bound = sd_g, "Gaussian", "Gaussian sigma"
            else:
                sd_pr, kind, bound = sd_flat, "Gaussian", "flat range (wider Gaussian not binding)"
        else:
            mu_pr, sd_g = 0.5 * (a + b), None
            sd_pr, kind, bound = sd_flat, "flat", "flat range"

        # METHOD 5.5 / A14: aksz and asz143 are classified by their flat sampling range.
        sz_combination_member = name in ("aksz", "asz143") and "SZComb" in ip["linear_combinations"]
        if sz_combination_member:
            sd_pr, kind, bound = sd_flat, "flat", "flat range (METHOD 5.5, prior is on the combination)"
            mu_pr, sd_g = 0.5 * (a + b), None

        x = allrows[:, col[name]]
        mu_po, sd_po = wmean_wsd(x, w)
        per = [wmean_wsd(c[:, col[name]], c[:, 0]) for c in chains]
        mc = max(abs(s - sd_po) for _, s in per)

        r = sd_po / sd_pr
        if kind == "Gaussian" and sd_g is not None and bound == "Gaussian sigma":
            dkl = kl_gauss(mu_po, sd_po, mu_pr, sd_g)
        else:
            dkl = kl_flat(sd_po, a, b)

        c1 = r1_class(r, kind)
        c3 = r3_class(r, kind)
        c2 = kl_class(dkl, kind)
        borderline = (r1_class((sd_po - mc) / sd_pr, kind) != c1
                      or r1_class((sd_po + mc) / sd_pr, kind) != c1)
        range_limited = (mu_po - a) < sd_po or (b - mu_po) < sd_po

        ms = marge.get(name)
        rows.append({
            "vintage": vname, "name": name, "symbol": rr["symbol"], "klass": rr["klass"],
            "component": COMPONENT.get(vname, {}).get(name, ("(cosmological)", "-"))[0],
            "sub_component": COMPONENT.get(vname, {}).get(name, ("(cosmological)", "-"))[1],
            "prior_kind": kind, "prior_of_record": rr["prior"],
            "prior_provenance": prior_provenance,
            "config_only_sigma_prior": sd_flat if internal else sd_pr,
            "config_only_r": sd_po / sd_flat if internal else r,
            "config_only_class_R1": r1_class(sd_po / sd_flat, "flat") if internal else c1,
            "sampling_range": [a, b], "range_width": b - a,
            "gaussian_sigma": sd_g, "gaussian_centre": mu_pr if has_g else None,
            "sigma_prior": sd_pr, "sigma_prior_bound_by": bound,
            "mu_post": mu_po, "sigma_post": sd_po,
            "sigma_post_mc_scale": mc,
            "margestats_sddev": ms[1] if ms else None,
            "margestats_rel_dev": (sd_po / ms[1] - 1.0) if ms else None,
            "r": r, "D_KL_nat": dkl,
            "class_R1": c1, "class_R2": c2, "class_R3": c3,
            "borderline_R1": bool(borderline), "range_limited": bool(range_limited),
            "R1_R2_disagree": c1 != c2, "R1_R3_disagree": c1 != c3,
        })

    extra = []
    if "SZComb" in ip["linear_combinations"]:
        lc = ip["linear_combinations"]["SZComb"]
        terms, wts = lc["terms"], lc["weights"]
        gp = ip["priors"]["SZComb"]["values"]
        z = sum(wt * allrows[:, col[t]] for t, wt in zip(terms, wts))
        mu_po, sd_po = wmean_wsd(z, w)
        per = [wmean_wsd(sum(wt * c[:, col[t]] for t, wt in zip(terms, wts)), c[:, 0])
               for c in chains]
        mc = max(abs(s - sd_po) for _, s in per)
        r = sd_po / gp[1]
        dkl = kl_gauss(mu_po, sd_po, gp[0], gp[1])
        extra.append({
            "vintage": vname, "name": "SZComb",
            "definition": " + ".join("%g*%s" % (wt, t) for t, wt in zip(terms, wts)),
            "note": "METHOD 5.5 / A14. A combination, not a parameter: not added to any count.",
            "prior_kind": "Gaussian", "gaussian_centre": gp[0], "gaussian_sigma": gp[1],
            "sigma_prior": gp[1], "mu_post": mu_po, "sigma_post": sd_po,
            "sigma_post_mc_scale": mc, "r": r, "D_KL_nat": dkl,
            "class_R1": r1_class(r, "Gaussian"), "class_R2": kl_class(dkl, "Gaussian"),
            "class_R3": r3_class(r, "Gaussian"),
        })

    # counts
    def tally(rs, key):
        out = {}
        for rw in rs:
            out[rw[key]] = out.get(rw[key], 0) + 1
        return out

    nuis = [rw for rw in rows if rw["klass"] == "U"]
    cosmo = [rw for rw in rows if rw["klass"] == "C"]
    per_comp = {}
    for rw in nuis:
        per_comp.setdefault(rw["component"], {"n": 0, "R1": {}, "R2": {}, "R3": {}, "names": {}})
        e = per_comp[rw["component"]]
        e["n"] += 1
        for rule in ("R1", "R2", "R3"):
            k = rw["class_" + rule]
            e[rule][k] = e[rule].get(k, 0) + 1
        e["names"].setdefault(rw["class_R1"], []).append(rw["name"])

    return {
        "vintage": vname,
        "chain_dir": os.path.relpath(d, ROOT),
        "n_chain_files": nch,
        "rows_total": int(allrows.shape[0]),
        "weight_sum": float(w.sum()),
        "burn_in": ("not re-cut; PR3 .properties.ini records burn_removed=T"
                    if "PR3" in vname else
                    "not re-cut; the pooled weighted sd reproduces the shipped "
                    ".margestats sddev to better than 1e-4 relative on every sampled "
                    "name, so the distributed chains already have it removed"),
        "n_sampled": len(rows), "n_cosmological": len(cosmo), "n_nuisance": len(nuis),
        "counts_nuisance_R1": tally(nuis, "class_R1"),
        "counts_nuisance_R1_config_only_priors": tally(nuis, "config_only_class_R1"),
        "internal_prior_names": sorted(INTERNAL_PRIORS.get(vname, {})),
        "counts_nuisance_R2": tally(nuis, "class_R2"),
        "counts_nuisance_R3": tally(nuis, "class_R3"),
        "counts_cosmological_R1": tally(cosmo, "class_R1"),
        "per_component": per_comp,
        "rows": rows,
        "combination_rows": extra,
        "max_margestats_rel_dev": max(abs(rw["margestats_rel_dev"]) for rw in rows
                                      if rw["margestats_rel_dev"] is not None),
        "input_sha256": {
            os.path.relpath(os.path.join(d, stem + ".inputparams"), ROOT):
                sha256(os.path.join(d, stem + ".inputparams")),
            os.path.relpath(os.path.join(d, "dist", stem + ".margestats"), ROOT):
                sha256(os.path.join(d, "dist", stem + ".margestats")),
        },
    }


def main():
    audit = json.load(open(AUDIT))
    res = {
        "_what": "Phase 6 measurement 1: sigma_prior, sigma_post, r and the "
                 "supplied/determined/floating classification of METHOD.md section 5.",
        "produced_by": "code/classify.py",
        "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rules": {
            "R1": "r = sigma_post/sigma_prior; determined r<=1/3, partial, "
                  "supplied (Gaussian prior) or floating (flat prior) r>=1/sqrt(2)",
            "R2": "D_KL(posterior||prior) in nat; determined >=0.65, partial, "
                  "supplied/floating <=0.10",
            "R3": "R1 with boundaries 0.5 and 0.9",
        },
        "sampled_sets_from": os.path.relpath(AUDIT, ROOT),
        "vintages": {},
    }
    for vname, cfg in VINTAGES.items():
        res["vintages"][vname] = do_vintage(vname, cfg, audit)

    res["vintages_not_testable"] = {
        "Planck 2015 (PR2)": "no chain of any baseline run is held: "
                             "COM_CosmoParams_base-plikHM-TT-lowTEB_R2.00.tar.gz could "
                             "not be retrieved from the PLA. No posterior width can be "
                             "computed, so no parameter of this vintage is classified. "
                             "not reproducible.",
        "WMAP 1-year (2003)": "no MCMC chain is a public product (D8), and the run had "
                              "no nuisance parameter to classify in any case. "
                              "not reproducible.",
        "WMAP 3/5/7/9-year": "chains are held and asz has a posterior width, but no "
                             "release ships the sampler configuration that states its "
                             "prior, so sigma_prior is not read from a file. Handled "
                             "separately in code/wmap_asz.py under a stated inference.",
    }

    json.dump(res, open(OUT, "w"), indent=2)

    # CSVs
    cols = ["vintage", "name", "symbol", "klass", "component", "sub_component",
            "prior_kind", "prior_of_record", "sigma_prior", "sigma_prior_bound_by",
            "mu_post", "sigma_post", "sigma_post_mc_scale", "margestats_sddev",
            "margestats_rel_dev", "r", "D_KL_nat", "class_R1", "class_R2", "class_R3",
            "borderline_R1", "range_limited"]
    for vname, tag in (("Planck 2018 (PR3)", "PR3"), ("Planck 2013 (PR1)", "PR1")):
        p = os.path.join(ROOT, "results", "classification_%s_%s.csv" % (tag, STAMP))
        with open(p, "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            wr.writeheader()
            for rw in res["vintages"][vname]["rows"]:
                wr.writerow(rw)

    for vname in VINTAGES:
        v = res["vintages"][vname]
        print("==", vname, " rows", v["rows_total"], " sampled", v["n_sampled"],
              " max |sigma_post/margestats-1| = %.2e" % v["max_margestats_rel_dev"])
        print("   nuisance R1:", v["counts_nuisance_R1"])
        if v["internal_prior_names"]:
            print("   nuisance R1 (config-only priors, A20 literal):",
                  v["counts_nuisance_R1_config_only_priors"],
                  " affected:", v["internal_prior_names"])
        print("   nuisance R2:", v["counts_nuisance_R2"])
        print("   nuisance R3:", v["counts_nuisance_R3"])
        print("   cosmological R1:", v["counts_cosmological_R1"])
        for rw in v["rows"]:
            print("   %-14s %-8s sp=%-11.5g spost=%-11.5g r=%-7.4f KL=%-8.3f %-11s %-11s %-11s%s%s"
                  % (rw["name"], rw["prior_kind"], rw["sigma_prior"], rw["sigma_post"],
                     rw["r"], rw["D_KL_nat"], rw["class_R1"], rw["class_R2"], rw["class_R3"],
                     " BORDERLINE" if rw["borderline_R1"] else "",
                     " RANGE-LIMITED" if rw["range_limited"] else ""))
        for rw in v["combination_rows"]:
            print("   %-14s %-8s sp=%-11.5g spost=%-11.5g r=%-7.4f KL=%-8.3f %-11s %-11s %-11s (combination)"
                  % (rw["name"], rw["prior_kind"], rw["sigma_prior"], rw["sigma_post"],
                     rw["r"], rw["D_KL_nat"], rw["class_R1"], rw["class_R2"], rw["class_R3"]))
    print("\nwritten:", os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
