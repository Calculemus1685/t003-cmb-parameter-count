#!/usr/bin/env python
"""Phase 8: the figures of report/draft.tex.

Nothing is recomputed here that an earlier phase already computed. Figure 1 reads the
Planck 2018 baseline chain directly, because a histogram needs the samples and not a
summary; its widths are checked against results/classification_PR3_2026-09-08.csv and
the script fails if they disagree by more than 1e-6 relative. Figures 2 and 3 read the
Phase 5/6/7 result tables and draw them.

Output: report/figures/{prior_posterior,series,ratios,spectrum}.pdf and a JSON of every number
that appears on a figure, results/figure_values_2026-09-09.json.

Usage:  python code/make_figures.py
"""
import csv
import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paramfiles  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIGS = os.path.join(ROOT, "report", "figures")
CHAIN = os.path.join(ROOT, "data", "extracted", "chains_PR3_base_plikHM",
                     "base", "plikHM_TTTEEE_lowl_lowE_lensing")
STEM = "base_plikHM_TTTEEE_lowl_lowE_lensing"

plt.rcParams.update({
    "font.size": 9,
    "axes.linewidth": 0.8,
    "figure.dpi": 200,
    "savefig.bbox": "tight",
})

# Colour and line style vary together, so the figures survive greyscale printing and
# colour-blind readers (WRITING section 3).
STYLE = {
    "supplied":   dict(color="#1b1b1b", ls="-",  lw=1.6),
    "determined": dict(color="#0072b2", ls="--", lw=1.6),
    "floating":   dict(color="#d55e00", ls="-.", lw=1.6),
    "prior":      dict(color="#7a7a7a", ls=":",  lw=1.3),
}


def wstats(x, w):
    m = np.average(x, weights=w)
    return m, math.sqrt(np.average((x - m) ** 2, weights=w))


def load_chain():
    names = [e["name"] for e in
             paramfiles.read_paramnames(os.path.join(CHAIN, STEM + ".paramnames"))]
    col = {n: 2 + k for k, n in enumerate(names)}
    rows = np.vstack([np.loadtxt(os.path.join(CHAIN, "%s_%d.txt" % (STEM, i)))
                      for i in range(1, 5)])
    return rows, col


def read_classification():
    path = os.path.join(ROOT, "results", "classification_PR3_2026-09-08.csv")
    out = {}
    with open(path) as fh:
        for row in csv.DictReader(fh):
            out[row["name"]] = row
    return out


def weighted_density(x, w, grid, bins=90):
    """Histogram density on a common grid, lightly smoothed by linear interpolation of
    the bin centres. No kernel is fitted: the reader sees the samples."""
    lo, hi = x.min(), x.max()
    counts, edges = np.histogram(x, bins=bins, range=(lo, hi), weights=w, density=True)
    centres = 0.5 * (edges[:-1] + edges[1:])
    return np.interp(grid, centres, counts, left=0.0, right=0.0)


def fig_prior_posterior(rows, col, cls, record):
    """One supplied, one determined and one floating parameter on the same axes.

    The three have priors of different kinds and values spanning five orders of
    magnitude, so the abscissa is the deviation from the prior centre in units of the
    prior width. In those units every prior is a fixed shape -- a unit Gaussian, or a
    box of half-width sqrt(3) -- and the only thing that differs between the curves is
    what the data did to it.
    """
    picks = [("cal2", "supplied", u"$c_{217}$, calibration of the 217 GHz channel"),
             ("aps143", "determined", u"$A^{\\rm PS}_{143}$, point sources at 143 GHz"),
             ("xi", "floating", u"$\\xi^{\\rm tSZ-CIB}$, tSZ\u2013CIB correlation")]

    fig, ax = plt.subplots(figsize=(5.8, 3.5))
    grid = np.linspace(-2.6, 2.6, 900)

    # The two flat priors share one box in these units; the Gaussian prior is the unit
    # normal. Both are drawn once, and underneath the posteriors.
    half = math.sqrt(3.0)
    box = np.where(np.abs(grid) <= half, 1.0 / (2.0 * half), 0.0)
    ax.plot(grid, box, color="#bdbdbd", ls="-", lw=3.4,
            label="prior, flat (either of the two)")
    ax.plot(grid, np.exp(-0.5 * grid ** 2) / math.sqrt(2 * math.pi),
            color="#bdbdbd", ls=(0, (7, 2)), lw=3.4, label="prior, Gaussian")

    for name, klass, label in picks:
        row = cls[name]
        sp = float(row["sigma_prior"])
        if row["prior_kind"] == "flat":
            a, b = [float(v) for v in row["prior_of_record"].strip("[]").split(",")]
            centre = 0.5 * (a + b)
        else:
            centre = float(row["prior_of_record"].split()[0])
        x = rows[:, col[name]]
        m, s = wstats(x, rows[:, 0])
        assert abs(s / float(row["sigma_post"]) - 1.0) < 1e-6, name
        z = (x - centre) / sp
        dens = weighted_density(z, rows[:, 0], grid)
        ax.plot(grid, dens, label="%s (%s)" % (label, klass), **STYLE[klass])
        record[name] = dict(prior_kind=row["prior_kind"], prior_centre=centre,
                            sigma_prior=sp, mean=m, sigma_post=s,
                            r=float(row["r"]), z_mean=(m - centre) / sp,
                            klass=klass)

    ax.set_xlabel(r"deviation from the prior centre, in units of the prior width "
                  r"$(\theta-\theta_{\rm prior})/\sigma_{\rm prior}$")
    ax.set_ylabel("marginalised probability density")
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(0, 7.4)
    ax.legend(fontsize=7.0, loc="upper right", framealpha=0.98)
    fig.savefig(os.path.join(FIGS, "prior_posterior.pdf"))
    plt.close(fig)


def fig_series(record):
    path = os.path.join(ROOT, "results", "series_2026-09-09.csv")
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    x = np.arange(len(rows))
    short = {"WMAP 1-year (2003)": "WMAP1\n2003", "WMAP 3-year (2006)": "WMAP3\n2006",
             "WMAP 5-year (2008)": "WMAP5\n2008", "WMAP 7-year (2011)": "WMAP7\n2011",
             "WMAP 9-year (2013)": "WMAP9\n2013", "Planck 2013 (PR1)": "Planck\n2013",
             "Planck 2015 (PR2)": "Planck\n2015", "Planck 2018 (PR3)": "Planck\n2018"}
    lab = [short[r["release"]] for r in rows]

    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    series = [
        ("P_field", "P as the release counts it", "supplied"),
        ("P_varied (sampled)", "P varied by the sampler", "determined"),
        ("P_full (RUBRIC 1.2)", "P including numbers fixed from elsewhere", "floating"),
    ]
    for key, label, st in series:
        y = [float(r[key]) for r in rows]
        ax.plot(x, y, marker="o", ms=4, label=label, **STYLE[st])
        record.setdefault("series", {})[label] = y

    for key, label, ls, mk in [("N1", "N as each release distributes it", "-", "s"),
                               ("N1_unbinned", "N at multipole resolution", "--", "^")]:
        y = [float(r[key]) for r in rows]
        ax.plot(x, y, color="#009e73", ls=ls, lw=1.6, marker=mk, ms=4, label=label)
        record["series"][label] = y

    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(lab, fontsize=7.4)
    ax.set_ylabel("count")
    ax.set_ylim(3, 3e6)   # room for the legend above the data
    ax.grid(axis="y", ls=":", lw=0.5, color="#bbbbbb")
    ax.legend(fontsize=7.0, loc="upper left", ncol=2, framealpha=0.95)
    fig.savefig(os.path.join(FIGS, "series.pdf"))
    plt.close(fig)


def fig_ratios(cls, record):
    order = ["calPlanck", "cal0", "cal2", "kgal100", "kgal143", "kgal143217", "kgal217",
             "galfTE100", "galfTE100143", "galfTE100217", "galfTE143", "galfTE143217",
             "galfTE217", "acib217", "aps100", "aps143", "aps143217", "aps217",
             "asz143", "aksz", "xi"]
    rs = [float(cls[n]["r"]) for n in order]
    kinds = [cls[n]["prior_kind"] for n in order]
    y = np.arange(len(order))

    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    for i, (n, r, k) in enumerate(zip(order, rs, kinds)):
        c = "#1b1b1b" if k == "Gaussian" else "#0072b2"
        ax.plot([0, r], [i, i], color=c, lw=1.0, ls="-" if k == "Gaussian" else "--")
        ax.plot([r], [i], marker="o" if k == "Gaussian" else "^", ms=4.5, color=c)
    ax.axvline(1.0 / 3.0, color="#7a7a7a", ls=":", lw=1.0)
    ax.axvline(1.0 / math.sqrt(2.0), color="#7a7a7a", ls="-.", lw=1.0)
    ax.text(1.0 / 3.0, len(order) + 0.4, "1/3", ha="center", fontsize=7, color="#555")
    ax.text(1.0 / math.sqrt(2.0), len(order) + 0.4, r"$1/\sqrt{2}$", ha="center",
            fontsize=7, color="#555")
    ax.set_yticks(y)
    ax.set_yticklabels([n.replace("_", r"\_") for n in order], fontsize=7)
    ax.set_xlim(0, 1.05)
    ax.set_ylim(-1.0, len(order) + 1.2)
    ax.set_xlabel(r"$r=\sigma_{\rm post}/\sigma_{\rm prior}$")
    ax.plot([], [], color="#1b1b1b", ls="-", marker="o", ms=4.5,
            label="Gaussian prior")
    ax.plot([], [], color="#0072b2", ls="--", marker="^", ms=4.5,
            label="flat prior")
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.13),
              ncol=2, frameon=False)
    ax.grid(axis="x", ls=":", lw=0.5, color="#cccccc")
    fig.savefig(os.path.join(FIGS, "ratios.pdf"))
    plt.close(fig)
    record["ratios"] = {n: float(cls[n]["r"]) for n in order}


def fig_spectrum(record):
    """Planck 2018 TT bandpowers with the best-fit model and the fitted foregrounds.

    Bandpowers, weights and covariance: the shipped plik_lite package. Its binning is
    offset by lmin=30. The covariance is a Fortran record holding the upper triangle.
    """
    ext = os.path.join(ROOT, "data", "extracted", "baseline", "plc_3.0", "hi_l", "plik_lite",
                       "plik_lite_v22_TT.clik", "clik", "lkl_0", "_external")
    n, lmin = 215, 30
    ell, cl, err = np.loadtxt(os.path.join(ext, "cl_cmb_plik_v22.dat"))[:n].T
    lo = np.loadtxt(os.path.join(ext, "blmin.dat"))[:n].astype(int) + lmin
    hi = np.loadtxt(os.path.join(ext, "blmax.dat"))[:n].astype(int) + lmin
    w = np.concatenate([np.zeros(lmin), np.loadtxt(os.path.join(ext, "bweight.dat"))])
    raw = np.fromfile(os.path.join(ext, "c_matrix_plik_v22.dat"), dtype=np.uint8)
    cov = np.frombuffer(raw[4:-4].tobytes(), dtype="<f8").reshape(613, 613)
    cov = np.triu(cov.T) + np.triu(cov.T, 1).T if np.allclose(np.tril(cov.T, -1), 0) \
        else np.triu(cov) + np.triu(cov, 1).T
    cov = cov[:n, :n]
    if not np.allclose(np.sqrt(np.diag(cov)), err, rtol=1e-3):
        raise SystemExit("bandpower errors do not match the covariance diagonal")

    th = np.loadtxt(os.path.join(CHAIN, STEM + ".minimum.theory_cl"))
    l_th, d_th = th[:, 0].astype(int), th[:, 1]
    c_th = np.zeros(l_th[-1] + 1)
    c_th[l_th] = d_th * 2 * np.pi / (l_th * (l_th + 1.0))
    cal = next(float(x.split()[1]) for x in open(os.path.join(CHAIN, STEM + ".minimum"))
               if len(x.split()) > 2 and x.split()[2] == "calPlanck")
    model = np.array([np.dot(w[a:b + 1], c_th[a:b + 1]) for a, b in zip(lo, hi)]) / cal ** 2
    res = cl - model
    chi2 = float(res @ np.linalg.solve(cov, res))
    fac = ell * (ell + 1) / (2 * np.pi)

    fg = np.loadtxt(os.path.join(CHAIN, STEM + ".minimum.plik_foregrounds"))
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.2, 4.6), sharex=True,
                                 gridspec_kw=dict(height_ratios=[3, 1], hspace=0.06))
    ax.errorbar(ell, cl * fac, err * fac, fmt="o", ms=2.2, lw=0.7, color="#7a7a7a",
                label="Planck 2018 TT bandpowers", zorder=1)
    ax.plot(l_th, d_th, color="#1b1b1b", lw=1.3, label="best-fit six-parameter model", zorder=2)
    for col, lab, c, ls, top in ((2, "fitted foregrounds, 143 GHz", "#0072b2", "--", 1996),
                                 (4, "fitted foregrounds, 217 GHz", "#d55e00", "-.", 2508)):
        m = (fg[:, 0] >= 30) & (fg[:, 0] <= top)
        ax.plot(fg[m, 0], fg[m, col], color=c, ls=ls, lw=1.4, label=lab)
    ax.set_yscale("log")
    ax.set_ylim(8, 2e4)
    ax.set_xlim(0, 2540)
    ax.set_ylabel(r"$\ell(\ell+1)C_\ell/2\pi$  [$\mu$K$^2$]")
    ax.legend(fontsize=7.0, loc="upper right", ncol=2, frameon=False)
    bx.axhline(0, color="#1b1b1b", lw=1.0)
    bx.errorbar(ell, res * fac, err * fac, fmt="o", ms=2.2, lw=0.7, color="#7a7a7a")
    bx.set_ylim(-250, 250)
    bx.set_ylabel(r"difference [$\mu$K$^2$]", fontsize=8)
    bx.set_xlabel(r"multipole $\ell$")
    fig.savefig(os.path.join(FIGS, "spectrum.pdf"))
    plt.close(fig)
    record["spectrum"] = {"bandpowers": n, "chi2_vs_bestfit": chi2, "calPlanck": cal}


def main():
    os.makedirs(FIGS, exist_ok=True)
    rows, col = load_chain()
    cls = read_classification()
    record = {}
    fig_prior_posterior(rows, col, cls, record)
    fig_series(record)
    fig_ratios(cls, record)
    fig_spectrum(record)
    out = os.path.join(ROOT, "results", "figure_values_2026-09-09.json")
    with open(out, "w") as fh:
        json.dump(record, fh, indent=1, sort_keys=True)
    print("wrote four figures and", out)
    for k in ("cal2", "aps143", "xi"):
        print(k, record[k])


if __name__ == "__main__":
    main()
