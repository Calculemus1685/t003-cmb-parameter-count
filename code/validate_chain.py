#!/usr/bin/env python
"""Phase 3: the mandatory chain validation of brief section 4, under METHOD.md section 6.

Recovers the marginalised mean and standard deviation of the six sampled cosmological
parameters from the four concatenated Planck 2018 PR3 baseline chains and compares them
against the published Planck 2018 VI table transcribed in
results/published_table_2018VI.json.

Structural preconditions (METHOD 6.5) are re-read from the run's own files and a failure
there stops the numerical comparison rather than being reported beside it.

Output: results/chain_validation_2018_baseline.json
Usage:  python code/validate_chain.py
"""
import hashlib
import json
import os
import sys
import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHAINDIR = os.path.join(
    ROOT, "data", "extracted", "chains_PR3_base_plikHM", "base",
    "plikHM_TTTEEE_lowl_lowE_lensing")
STEM = "base_plikHM_TTTEEE_lowl_lowE_lensing"
PUBLISHED = os.path.join(ROOT, "results", "published_table_2018VI.json")
OUT = os.path.join(ROOT, "results", "chain_validation_2018_baseline.json")

# METHOD 6.5: what the four preconditions must find.
EXPECT_LIKELIHOODS = [
    "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8",
    "simall_100x143_offlike5_EE_Aplanck_B",
    "commander_dx12_v3_2_29",
    "plik_rd12_HM_v22b_TTTEEE",
]
EXPECT_NCOL = 96
EXPECT_NNAMES = 94


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def preconditions():
    """METHOD 6.5. Returns (ok, report). Read from the files, not from METHOD.md."""
    rep = {}

    p = os.path.join(CHAINDIR, STEM + ".likelihoods")
    names = [ln.split()[3] for ln in open(p) if ln.strip()]
    rep["likelihoods"] = {"file": os.path.relpath(p, ROOT), "found": names,
                          "expected": EXPECT_LIKELIHOODS,
                          "pass": names == EXPECT_LIKELIHOODS}

    p = os.path.join(CHAINDIR, STEM + ".properties.ini")
    text = open(p).read()
    burn = [ln.strip() for ln in text.splitlines() if ln.startswith("burn_removed")]
    rep["burn_removed"] = {"file": os.path.relpath(p, ROOT), "line": burn,
                           "pass": burn == ["burn_removed=T"]}

    p = os.path.join(CHAINDIR, STEM + ".converge_stat")
    rminus1 = float(open(p).read().strip())
    rep["converge_stat"] = {"file": os.path.relpath(p, ROOT), "R_minus_1": rminus1,
                            "pass": abs(rminus1 - 0.01135) < 5e-6}

    p = os.path.join(CHAINDIR, STEM + ".paramnames")
    pn = [ln.split("\t")[0].strip() for ln in open(p) if ln.strip()]
    rep["paramnames"] = {"file": os.path.relpath(p, ROOT), "n_lines": len(pn),
                         "pass": len(pn) == EXPECT_NNAMES}

    ncols = []
    for i in (1, 2, 3, 4):
        with open(os.path.join(CHAINDIR, "%s_%d.txt" % (STEM, i))) as f:
            ncols.append(len(f.readline().split()))
    rep["chain_columns"] = {"n_columns": ncols, "expected": EXPECT_NCOL,
                            "identity": "96 = 2 + 94 (weight, -lnL, then one column per paramnames line)",
                            "pass": all(c == EXPECT_NCOL for c in ncols)
                                    and len(pn) + 2 == EXPECT_NCOL}

    return all(v["pass"] for v in rep.values()), rep, pn


def wmean_wstd(x, w):
    """Weighted mean and weighted standard deviation, denominator sum(w)."""
    sw = w.sum()
    mu = (w * x).sum() / sw
    var = (w * (x - mu) ** 2).sum() / sw
    return mu, np.sqrt(var)


def weighted_quantile(x, w, q):
    """Weighted quantile by the linearly-interpolated weighted CDF at the sample points."""
    o = np.argsort(x)
    xs, ws = x[o], w[o]
    cw = np.cumsum(ws)
    # midpoint convention: place each sample at the centre of its weight block
    p = (cw - 0.5 * ws) / ws.sum()
    return np.interp(q, p, xs)


def hpd_halfwidth(x, w, frac=0.68):
    """Half-width of the narrowest interval carrying `frac` of the weight."""
    o = np.argsort(x)
    xs, ws = x[o], w[o]
    cw = np.cumsum(ws) / ws.sum()
    lo_idx = np.searchsorted(cw, cw - frac, side="left")
    valid = lo_idx > 0
    widths = np.full(xs.shape, np.inf)
    widths[valid] = xs[valid] - xs[lo_idx[valid] - 1]
    j = int(np.argmin(widths))
    a, b = xs[lo_idx[j] - 1], xs[j]
    return 0.5 * (b - a), float(a), float(b)


def main():
    ok, prec, paramnames = preconditions()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    inputs = {}
    for i in (1, 2, 3, 4):
        p = os.path.join(CHAINDIR, "%s_%d.txt" % (STEM, i))
        inputs[os.path.relpath(p, ROOT)] = sha256(p)
    for suf in (".paramnames", ".likelihoods", ".properties.ini", ".converge_stat"):
        p = os.path.join(CHAINDIR, STEM + suf)
        inputs[os.path.relpath(p, ROOT)] = sha256(p)
    inputs[os.path.relpath(PUBLISHED, ROOT)] = sha256(PUBLISHED)

    result = {
        "_what": "METHOD.md section 6 validation of the PR3 baseline chain against Planck 2018 VI Table 1.",
        "produced_by": "code/validate_chain.py",
        "utc": stamp,
        "input_sha256": inputs,
        "chain_directory": os.path.relpath(CHAINDIR, ROOT),
        "preconditions": prec,
    }

    if not ok:
        result["verdict"] = "structural failure - numerical comparison not attempted"
        json.dump(result, open(OUT, "w"), indent=2)
        print("STRUCTURAL FAILURE; see", OUT)
        return 2

    # Load the four chains. Column 0 = weight, column 1 = -lnL, columns 2.. = paramnames.
    chains = []
    for i in (1, 2, 3, 4):
        chains.append(np.loadtxt(os.path.join(CHAINDIR, "%s_%d.txt" % (STEM, i))))
    allrows = np.vstack(chains)
    w = allrows[:, 0]

    result["chain_geometry"] = {
        "rows_per_chain": [int(c.shape[0]) for c in chains],
        "rows_total": int(allrows.shape[0]),
        "weight_sum_per_chain": [float(c[:, 0].sum()) for c in chains],
        "weight_sum_total": float(w.sum()),
        "burn_in": "not re-cut; .properties.ini records burn_removed=T (METHOD 6.5)",
        "thinning": "none",
    }

    pub = json.load(open(PUBLISHED))
    col = {n: 2 + k for k, n in enumerate(paramnames)}
    # derived names carry a trailing * in .paramnames
    col.update({n.rstrip("*"): v for n, v in col.items() if n.endswith("*")})

    def compare(name, entry, gating):
        x = allrows[:, col[name]]
        mu, sd = wmean_wstd(x, w)
        q16 = weighted_quantile(x, w, 0.16)
        q84 = weighted_quantile(x, w, 0.84)
        et = 0.5 * (q84 - q16)
        hpd, hlo, hhi = hpd_halfwidth(x, w, 0.68)
        # per-chain spread, as the Monte-Carlo scale on mu and sd
        per = [wmean_wstd(c[:, col[name]], c[:, 0]) for c in chains]
        mu_scatter = max(abs(m - mu) for m, _ in per)
        sd_scatter = max(abs(s - sd) for _, s in per)

        tol_mu = 0.1 * entry["sigma"] + 0.5 * entry["u_mu"]
        tol_sd = 0.05 * entry["sigma"] + 0.5 * entry["u_sigma"]

        # METHOD 6.4: if the 68% credible half-width differs from the weighted sd by
        # more than 5%, the credible half-width is the statistic compared.
        substituted = abs(et - sd) > 0.05 * sd
        sd_used = et if substituted else sd

        d_mu = mu - entry["mu"]
        d_sd = sd_used - entry["sigma"]
        return {
            "gating": gating,
            "published_mu": entry["mu"], "published_sigma": entry["sigma"],
            "published_printed": entry["printed"],
            "chain_mu": float(mu),
            "chain_sigma_weighted_sd": float(sd),
            "chain_68pc_halfwidth_equal_tailed": float(et),
            "chain_68pc_interval_equal_tailed": [float(q16), float(q84)],
            "chain_68pc_halfwidth_minimal": float(hpd),
            "chain_68pc_interval_minimal": [hlo, hhi],
            "sigma_statistic_compared":
                "68% credible half-width (equal-tailed), substituted under METHOD 6.4"
                if substituted else "weighted standard deviation",
            "chain_sigma_used": float(sd_used),
            "per_chain_mu": [float(m) for m, _ in per],
            "per_chain_sigma": [float(s) for _, s in per],
            "mc_scale_mu": float(mu_scatter), "mc_scale_sigma": float(sd_scatter),
            "delta_mu": float(d_mu), "tol_mu": float(tol_mu),
            "delta_mu_over_tol": float(abs(d_mu) / tol_mu),
            "mu_within_tolerance": bool(abs(d_mu) <= tol_mu),
            "delta_sigma": float(d_sd), "tol_sigma": float(tol_sd),
            "delta_sigma_over_tol": float(abs(d_sd) / tol_sd),
            "sigma_within_tolerance": bool(abs(d_sd) <= tol_sd),
            "delta_mu_in_published_sigma": float(d_mu / entry["sigma"]),
        }

    result["sampled"] = {n: compare(n, e, True) for n, e in pub["sampled"].items()}
    result["derived_not_gating"] = {
        n: compare(n, e, False) for n, e in pub["derived_reported_not_gating"].items()}

    # METHOD 6.3 verdict, on the twelve gating comparisons only.
    fails = []
    doubles = []
    for n, r in result["sampled"].items():
        for kind, inside, ratio in (("mean", r["mu_within_tolerance"], r["delta_mu_over_tol"]),
                                    ("sigma", r["sigma_within_tolerance"], r["delta_sigma_over_tol"])):
            if not inside:
                fails.append("%s/%s" % (n, kind))
                if ratio > 2.0:
                    doubles.append("%s/%s" % (n, kind))
    if not fails:
        verdict = "match"
    elif len(fails) == 1 and not doubles:
        verdict = "match with reservation"
    else:
        verdict = "no match"

    result["verdict"] = verdict
    result["verdict_detail"] = {
        "n_gating_comparisons": 12,
        "outside_tolerance": fails,
        "outside_twice_tolerance": doubles,
        "rule": "METHOD.md section 6.3",
    }

    json.dump(result, open(OUT, "w"), indent=2)

    # human-readable summary
    hdr = "%-10s %-22s %-22s %9s %9s %s"
    print("VERDICT:", verdict)
    print()
    print(hdr % ("param", "published", "chain", "d_mu/tol", "d_sd/tol", "stat"))
    for grp in ("sampled", "derived_not_gating"):
        print("--", grp)
        for n, r in result[grp].items():
            print(hdr % (
                n, r["published_printed"],
                "%.6g +/- %.4g" % (r["chain_mu"], r["chain_sigma_used"]),
                "%.2f" % r["delta_mu_over_tol"], "%.2f" % r["delta_sigma_over_tol"],
                "sd" if r["sigma_statistic_compared"].startswith("weighted") else "CI68"))
    print()
    print("written:", os.path.relpath(OUT, ROOT))
    return 0 if verdict != "no match" else 1


if __name__ == "__main__":
    sys.exit(main())
