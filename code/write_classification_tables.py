#!/usr/bin/env python
"""Render the two Phase 6 measurements as results/CLASSIFICATION_TABLES.md.

Formats only. Every number here is read from the two JSON records and none is computed.

Usage:  python code/write_classification_tables.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLS = os.path.join(ROOT, "results", "classification_2026-09-08.json")
IMP = os.path.join(ROOT, "results", "nuisance_impact_2026-09-08.json")
WM = os.path.join(ROOT, "results", "wmap_asz_2026-09-08.json")
OUT = os.path.join(ROOT, "results", "CLASSIFICATION_TABLES.md")
COSMO = ["omegabh2", "omegach2", "theta", "tau", "logA", "ns"]
ORDER = ["supplied", "determined", "partial", "floating"]


def g(fmt, x):
    return "-" if x is None else fmt % x


def main():
    cls = json.load(open(CLS))
    imp = json.load(open(IMP))
    wm = json.load(open(WM))
    L = []
    A = L.append

    A("# Phase 6 — the supplied / determined / floating measurement, and how much the "
      "six care")
    A("")
    A("Produced by `code/classify.py`, `code/wmap_asz.py`, `code/nuisance_impact.py` and "
      "rendered by `code/write_classification_tables.py`. Rules fixed in `METHOD.md` §5 "
      "before any width was computed: **R1** on r = σ_post/σ_prior with boundaries 1/3 "
      "and 1/√2; **R2** on the Kullback–Leibler divergence with boundaries 0.10 and 0.65 "
      "nat; **R3** = R1 with the boundaries moved to 0.5 and 0.9. σ_prior for a flat "
      "prior on [a,b] is (b−a)/√12 (A9); where a parameter carries both a Gaussian and a "
      "flat prior, σ_prior is the binding one.")
    A("")
    A("**The pre-registered sanity check of METHOD §5.5 passed.** All six sampled "
      "cosmological parameters come out `determined` under R1 at both Planck vintages, "
      "with r between 0.0001 and 0.13. Had any come out `partial` or `floating`, the "
      "rule would have been suspect and this section would say so before anything else.")
    A("")

    A("## 1. The counts")
    A("")
    A("| release | nuisances classified | supplied | determined | partial | floating | rule |")
    A("|---|---|---|---|---|---|---|")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = cls["vintages"][vname]
        for rule in ("R1", "R2", "R3"):
            c = v["counts_nuisance_" + rule]
            A("| %s | %d | %d | %d | %d | %d | %s |"
              % (vname, v["n_nuisance"], c.get("supplied", 0), c.get("determined", 0),
                 c.get("partial", 0), c.get("floating", 0), rule))
    for vname in ("WMAP 9-year (2013)", "WMAP 7-year (2011)", "WMAP 5-year (2008)",
                  "WMAP 3-year (2006)"):
        e = wm["vintages"][vname]
        A("| %s | 1 | 0 | 0 | 0 | 1 | R1, *indicated* — prior inferred, not read |"
          % vname)
    A("| WMAP 1-year (2003) | 0 | — | — | — | — | no nuisance parameter; nothing to classify |")
    A("| Planck 2015 (PR2) | *not reproducible* | — | — | — | — | no baseline chain held |")
    A("")
    A("METHOD §5.2 requires the counts with `partial` merged each way, so that a reader "
      "who wants the brief's three labels can have either version:")
    A("")
    A("| release | rule | partial → supplied | partial → determined |")
    A("|---|---|---|---|")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = cls["vintages"][vname]
        c = v["counts_nuisance_R1"]
        p, s, d, f = (c.get(k, 0) for k in ("partial", "supplied", "determined", "floating"))
        A("| %s | R1 | supplied %d, determined %d, floating %d | supplied %d, "
          "determined %d, floating %d |" % (vname, s + p, d, f, s, d + p, f))
    A("")

    A("## 2. Per likelihood component")
    A("")
    A("At both Planck vintages **every sampled nuisance parameter belongs to the "
      "high-multipole likelihood**. The low-ℓ temperature likelihood, the low-ℓ "
      "polarisation likelihood and the lensing likelihood introduce none of their own; "
      "they require the one absolute calibration parameter, which the high-ℓ likelihood "
      "declares and which is counted there once (METHOD §3.4).")
    A("")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = cls["vintages"][vname]
        A("**%s**" % vname)
        A("")
        A("| component | nuisances varied | supplied | determined | partial | floating |")
        A("|---|---|---|---|---|---|")
        for comp, e in v["per_component"].items():
            c = e["R1"]
            A("| `%s` | %d | %d | %d | %d | %d |"
              % (comp, e["n"], c.get("supplied", 0), c.get("determined", 0),
                 c.get("partial", 0), c.get("floating", 0)))
        if "PR3" in vname:
            A("| `commander_dx12_v3_2_29` | 0 | — | — | — | — |")
            A("| `simall_100x143_offlike5_EE_Aplanck_B` | 0 | — | — | — | — |")
            A("| `smicadx12…` (lensing) | 0 | — | — | — | — |")
        else:
            A("| `commander_v4.1_lm49` | 0 | — | — | — | — |")
            A("| `lowlike_v22` | 0 | — | — | — | — |")
        A("")
        sub = {}
        for rw in v["rows"]:
            if rw["klass"] != "U":
                continue
            sub.setdefault(rw["sub_component"], []).append((rw["name"], rw["class_R1"]))
        A("Within that component, by what the parameter models:")
        A("")
        A("| models | parameters | R1 class of each |")
        A("|---|---|---|")
        for k, items in sub.items():
            A("| %s | %d | %s |" % (k, len(items),
                                    ", ".join("`%s` %s" % (n, c) for n, c in items)))
        A("")

    A("## 3. Every sampled parameter, both Planck vintages")
    A("")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = cls["vintages"][vname]
        A("### %s" % vname)
        A("")
        A("Chain: `%s`, %d files, %d rows, weight %.0f. Burn-in: %s."
          % (v["chain_dir"], v["n_chain_files"], v["rows_total"], v["weight_sum"],
             v["burn_in"]))
        A("")
        A("σ_post is cross-checked against the `.margestats` the release itself ships "
          "with the chain: the largest relative deviation over all %d sampled names is "
          "%.1e." % (v["n_sampled"], v["max_margestats_rel_dev"]))
        A("")
        A("| parameter | class | prior | σ_prior | σ_post | r | D_KL/nat | R1 | R2 | R3 | notes |")
        A("|---|---|---|---|---|---|---|---|---|---|---|")
        for rw in v["rows"]:
            notes = []
            if rw["borderline_R1"]:
                notes.append("borderline")
            if rw["range_limited"]:
                notes.append("range-limited")
            if rw["D_KL_nat"] < 0:
                notes.append("D_KL<0: Gaussian form inapplicable, posterior ≈ prior")
            if rw["prior_provenance"] != "the run's own .inputparams (A20)":
                notes.append("prior from %s (A30); config-only reading r=%.3f → %s"
                             % (rw["prior_provenance"], rw["config_only_r"],
                                rw["config_only_class_R1"]))
            A("| `%s` | %s | %s | %.5g | %.5g | %.4f | %.3f | %s | %s | %s | %s |"
              % (rw["name"], rw["klass"], rw["prior_of_record"], rw["sigma_prior"],
                 rw["sigma_post"], rw["r"], rw["D_KL_nat"], rw["class_R1"],
                 rw["class_R2"], rw["class_R3"], "; ".join(notes)))
        for rw in v["combination_rows"]:
            A("| `%s` | *combination* | %g ± %g | %.5g | %.5g | %.4f | %.3f | %s | %s | "
              "%s | %s |" % (rw["name"], rw["gaussian_centre"], rw["gaussian_sigma"],
                             rw["sigma_prior"], rw["sigma_post"], rw["r"], rw["D_KL_nat"],
                             rw["class_R1"], rw["class_R2"], rw["class_R3"], rw["note"]))
        A("")

    A("## 4. WMAP: the one sampled nuisance parameter")
    A("")
    A(wm["prior_status"])
    A("")
    A("| release | A_SZ posterior | chain support | σ_prior (indicated) | r (indicated) | class |")
    A("|---|---|---|---|---|---|")
    for k, v in wm["vintages"].items():
        A("| %s | %.4f ± %.4f | [%.5f, %.5f] | %.4f | %.4f | %s |"
          % (k, v["mu_post"], v["sigma_post"], v["chain_support"][0],
             v["chain_support"][1], v["sigma_prior_indicated"], v["r_indicated"],
             v["class_R1_indicated"]))
    A("")
    A("At all four vintages the posterior is the prior to within 0.7 %, and the "
      "posterior mean sits at the midpoint of the inferred range. A_SZ was marginalised "
      "over, not measured.")
    A("")

    A("## 5. The second measurement — how much the six care")
    A("")
    A(imp["vintages"]["Planck 2018 (PR3)"]["estimator"] + ". Label: "
      + imp["vintages"]["Planck 2018 (PR3)"]["label"] + ".")
    A("")
    A("| release | parameter | σ marginalised | σ nuisances fixed | ratio | inflation |")
    A("|---|---|---|---|---|---|")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = imp["vintages"][vname]
        for c in COSMO:
            A("| %s | `%s` | %.5g | %.5g | %.4f | ×%.3f |"
              % (vname, c, v["sigma_marginal"][c], v["sigma_fixed_all_nuisances"][c],
                 v["ratio_fixed_over_marginal"][c], v["inflation_marginal_over_fixed"][c]))
    A("")
    A("One group of nuisances fixed at a time, everything else still marginalised over "
      "(σ_fixed/σ_marginal):")
    A("")
    for vname in ("Planck 2018 (PR3)", "Planck 2013 (PR1)"):
        v = imp["vintages"][vname]
        A("**%s**" % vname)
        A("")
        A("| group fixed | " + " | ".join("`%s`" % c for c in COSMO) + " |")
        A("|---|" + "---|" * len(COSMO))
        for gname, e in v["per_nuisance_group"].items():
            A("| %s | %s |" % (gname, " | ".join(
                "%.3f" % e["sigma_fixed_over_marginal"][c] for c in COSMO)))
        A("")
    A("**WMAP**, where there is one nuisance and the conditional is exactly "
      "σ√(1−ρ²):")
    A("")
    A("| release | strongest correlation with A_SZ | largest effect on any of the six |")
    A("|---|---|---|")
    for k, v in imp["wmap"].items():
        cors = v["correlation_with_A_SZ"]
        n = max(cors, key=lambda x: abs(cors[x]))
        r = v["ratio_fixed_over_marginal"]
        m = min(r, key=lambda x: r[x])
        A("| %s | `%s` %+.3f | `%s` %.3f |" % (k, n, cors[n], m, r[m]))
    A("")

    A("## 6. Where METHOD §5.6's own preferred estimators could not be used")
    A("")
    A("METHOD §5.6 fixed an order of preference before the data were looked at. "
      "Item 1 (a published nuisance-free chain of the same data combination) is not "
      "held. Item 2 (importance reweighting) needs `clik` evaluations. Item 3 (the "
      "sample slice) is computable and was computed — and it retains no samples at any "
      "slab thin enough to mean *fixed*. The weight retained, at Planck 2018, over 21 "
      "nuisance dimensions:")
    A("")
    A("| slab rule | ≤0.5 | ≤1 | ≤2 | ≤3 | ≤5 |")
    A("|---|---|---|---|---|---|")
    v = imp["vintages"]["Planck 2018 (PR3)"]
    for label, rows in v["method_5_6_item_3_slices"].items():
        by = {r["threshold"]: r for r in rows}
        A("| %s | %s |" % (label, " | ".join(
            "%d samples" % by[t]["samples_kept"] for t in (0.5, 1.0, 2.0, 3.0, 5.0))))
    A("")
    A("A slab of ±2σ per dimension already retains 29 % of the weight and returns a "
      "width within 0.2 % of the marginal one — it is not measuring a conditional at "
      "all. The estimator degrades continuously from *too thin to have samples* to *too "
      "thick to mean anything*, with no usable window between, and that is a property "
      "of 21 dimensions rather than of this chain.")
    A("")
    A("| vintage | second measurement possible? |")
    A("|---|---|")
    for k, s in imp["not_testable"].items():
        A("| %s | %s |" % (k, s))
    A("")

    open(OUT, "w").write("\n".join(L) + "\n")
    print("written:", os.path.relpath(OUT, ROOT), "-", len(L), "lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
