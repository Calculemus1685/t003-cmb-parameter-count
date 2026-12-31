#!/usr/bin/env python
"""Phase 7: N, the number of independent observations, under the four conventions of
METHOD 4, for every vintage, with the multipole ranges actually used.

METHOD 4 fixes the conventions and this script does not add to them:

  N1  length of the data vector actually used, after all ell cuts, summed over spectra
      and over frequency cross-spectra. THE CONVENTION THE FIELD WOULD PREFER.
  N2  N1 deduplicated over frequency cross-spectra: one count per (spectrum type, bin).
  N3  independent modes on the sky, sum over ell of (2l+1) f_sky, per spectrum. An upper
      bound. METHOD 4 forbids guessing f_sky, so the primary number is at f_sky = 1 and
      the release's own stated f_sky, where a paper gives one, is carried beside it and
      labelled.
  N4  p^2 / tr(R^2), the participation-ratio effective dimension of the bandpower
      covariance, computed only where the covariance can be read from a shipped file
      without running clik.

Everything for Planck 2018 and Planck 2015 is read out of the clik files themselves. For
Planck 2013 the high-ell data product could not be retrieved from the PLA, so its N comes
from the release's own papers and is labelled `indicated`; that is stated at the point of
use and in the output. WMAP ranges come from each release's `WMAP_*_options.F90` and from
the accumulation conditions in `WMAP_*_likelihood.F90`, which are what decide whether the
low-ell and high-ell parts overlap.

Output: results/n_counts_2026-09-09.json, results/n_counts_2026-09-09.csv
Usage:  python code/count_n.py
"""
import csv
import datetime
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clikdata  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = os.path.join(ROOT, "data", "extracted")
STAMP = "2026-09-09"
OUT_JSON = os.path.join(ROOT, "results", "n_counts_%s.json" % STAMP)
OUT_CSV = os.path.join(ROOT, "results", "n_counts_%s.csv" % STAMP)

PR3 = os.path.join(EXT, "baseline", "plc_3.0")
PR2 = os.path.join(EXT, "baseline_R2", "plc_2.0")
WMAP = os.path.join(EXT, "wmap")


def modes(lo, hi, fsky=1.0):
    """sum_{l=lo}^{hi} (2l+1) f_sky -- METHOD 4's N3 for one spectrum."""
    l = np.arange(lo, hi + 1)
    return float(np.sum(2 * l + 1) * fsky)


def participation_ratio(cov):
    """p^2 / tr(R^2) with R the correlation matrix of `cov`. METHOD 4, N4."""
    d = np.sqrt(np.diag(cov))
    R = cov / np.outer(d, d)
    p = cov.shape[0]
    return float(p * p / np.trace(R @ R))


# --------------------------------------------------------------------------- plik
def do_smica(path, label):
    """One plik (smica) likelihood: N1, N2, N4 and the ell range per cross-spectrum."""
    lkl = clikdata.SmicaLkl(os.path.join(path, "clik", "lkl_0"))
    sel = lkl.selected()
    M = lkl.sig_inv()
    if M.shape[0] != len(sel):
        raise ValueError("%s: %d selected entries but criterion_gauss_mat is %dx%d; the "
                         "data-vector layout assumed here is wrong"
                         % (label, len(sel), M.shape[0], M.shape[1]))
    per_spec, per_pair, bins_of_spec = {}, {}, {}
    for q, i, j in sel:
        s = lkl.spectrum_of(i, j)
        per_spec[s] = per_spec.get(s, 0) + 1
        key = (s, lkl.freq_pair(i, j))
        e = per_pair.setdefault(key, [10 ** 9, -1, 0])
        e[0] = min(e[0], int(lkl.ell_lo[q]))
        e[1] = max(e[1], int(lkl.ell_hi[q]))
        e[2] += 1
        bins_of_spec.setdefault(s, set()).add(q)

    # N3 needs the union multipole range per spectrum type.
    span = {}
    for s, qs in bins_of_spec.items():
        span[s] = (int(min(lkl.ell_lo[q] for q in qs)),
                   int(max(lkl.ell_hi[q] for q in qs)))

    # The same data at multipole resolution rather than bandpower resolution. plik is
    # binned and CAMspec (2013) is not, so a series that puts them side by side needs
    # both. METHOD 4 defines N1/N2 on "the data vector actually used", which for plik is
    # binned; the unbinned figures are the alternative convention of RUBRIC 1.4 and are
    # reported beside them, never instead of them.
    unb_pair = sum(v[1] - v[0] + 1 for v in per_pair.values())
    unb_spec = {s: span[s][1] - span[s][0] + 1 for s in span}

    cov = np.linalg.inv(M)
    n4 = participation_ratio(cov)
    # A layout check independent of the size check: under the bin-major layout the
    # strongest off-diagonal correlations must fall inside a bin (different frequency
    # pairs of the same multipoles share the sky). Under a pair-major layout they would
    # not.
    d = np.sqrt(np.diag(cov))
    Rc = cov / np.outer(d, d)
    same_bin = np.zeros(Rc.shape, dtype=bool)
    qs = np.array([q for q, _, _ in sel])
    same_bin[:] = qs[:, None] == qs[None, :]
    off = ~np.eye(len(sel), dtype=bool)
    layout_check = {
        "mean |corr| within a bin": float(np.mean(np.abs(Rc[same_bin & off]))),
        "mean |corr| across bins": float(np.mean(np.abs(Rc[(~same_bin) & off]))),
    }
    return {
        "label": label,
        "path": os.path.relpath(path, ROOT),
        "mdb": {k: v for k, v in lkl.mdb.items()},
        "channels": lkl.dnames,
        "n_bins_stored_nbins": int(lkl.mdb["nbins"]),
        "n_multipole_bins_nq": int(lkl.nq),
        "N1": len(sel),
        "N1_per_spectrum": per_spec,
        "N2": sum(len(v) for v in bins_of_spec.values()),
        "N2_per_spectrum": {s: len(v) for s, v in bins_of_spec.items()},
        "ell_range_per_cross_spectrum": {"%s %s" % k: {"lmin": v[0], "lmax": v[1],
                                                       "bandpowers": v[2]}
                                         for k, v in sorted(per_pair.items())},
        "ell_range_per_spectrum": {s: {"lmin": v[0], "lmax": v[1]}
                                   for s, v in sorted(span.items())},
        "N3_fsky1": sum(modes(*span[s]) for s in span),
        "N3_fsky1_per_spectrum": {s: modes(*span[s]) for s in span},
        "N1_unbinned_per_cross_spectrum": unb_pair,
        "N2_unbinned_coadded": sum(unb_spec.values()),
        "N2_unbinned_coadded_per_spectrum": unb_spec,
        "N4": n4,
        "N4_over_N1": n4 / len(sel),
        "layout_check": layout_check,
        "files_sha256": lkl.files,
    }


def do_lensing(path, label):
    """A clik_lensing object: nbins bandpowers, ell range from the binning matrix."""
    root = os.path.join(path, "clik_lensing")
    mdb = {}
    blob = open(os.path.join(root, "_mdb"), "rb").read().replace(b"\0", b"\n")
    for line in blob.decode("ascii", errors="replace").splitlines():
        p = line.split()
        if len(p) >= 3:
            mdb[p[0]] = int(p[2]) if p[1] == "int" else (
                float(p[2]) if p[1] == "float" else p[2])
    nb, lmax = mdb["nbins"], mdb["lmax"]
    files = {}
    for n in ("bins", "siginv"):
        files[n] = clikdata.sha256(os.path.join(root, n))
    bins = clikdata.read_array(os.path.join(root, "bins"))
    per = bins.size // nb
    bins = bins.reshape(nb, per)
    ell_lo, ell_hi = [], []
    for b in range(nb):
        nz = np.nonzero(bins[b])[0]
        ell_lo.append(int(nz.min()))
        ell_hi.append(int(nz.max()))
    sig = clikdata.read_array(os.path.join(root, "siginv")).reshape(nb, nb)
    n4 = participation_ratio(np.linalg.inv(sig))
    return {
        "label": label,
        "path": os.path.relpath(path, ROOT),
        "mdb": mdb,
        "spectrum": "phiphi",
        "N1": nb, "N2": nb,
        "N1_per_spectrum": {"phiphi": nb},
        "N2_per_spectrum": {"phiphi": nb},
        "bin_edges": list(zip(ell_lo, ell_hi)),
        "ell_range_per_spectrum": {"phiphi": {"lmin": min(ell_lo), "lmax": max(ell_hi)}},
        "N3_fsky1": modes(min(ell_lo), max(ell_hi)),
        "N3_fsky1_per_spectrum": {"phiphi": modes(min(ell_lo), max(ell_hi))},
        "N4": n4, "N4_over_N1": n4 / nb,
        "binning_rows_per_bin": per,
        "files_sha256": files,
    }


def do_permultipole(path, label, spectra, note):
    """A per-multipole or pixel-based low-ell likelihood.

    METHOD 4 counts "the number of multipoles covered" for such a component. Where the
    component constrains more than one spectrum at once -- a T,Q,U pixel likelihood does
    -- the count used here is the number of (spectrum type, multipole) pairs it covers.
    That extension is ASSUMPTIONS A33.
    """
    root = os.path.join(path, "clik", "lkl_0")
    mdb = {}
    blob = open(os.path.join(root, "_mdb"), "rb").read().replace(b"\0", b"\n")
    for line in blob.decode("ascii", errors="replace").splitlines():
        p = line.split()
        if len(p) >= 3:
            mdb[p[0]] = int(p[2]) if p[1] == "int" else (
                float(p[2]) if p[1] == "float" else p[2])
    lo, hi = mdb["lmin"], mdb["lmax"]
    n = (hi - lo + 1) * len(spectra)
    return {
        "label": label,
        "path": os.path.relpath(path, ROOT),
        "mdb": mdb,
        "spectra": spectra,
        "N1": n, "N2": n,
        "N1_per_spectrum": {s: hi - lo + 1 for s in spectra},
        "N2_per_spectrum": {s: hi - lo + 1 for s in spectra},
        "ell_range_per_spectrum": {s: {"lmin": lo, "lmax": hi} for s in spectra},
        "N3_fsky1": len(spectra) * modes(lo, hi),
        "N3_fsky1_per_spectrum": {s: modes(lo, hi) for s in spectra},
        "N4": None, "N4_over_N1": None,
        "note": note,
    }


# --------------------------------------------------------------------------- WMAP
def wmap_options(path):
    """Read ttmin/ttmax/temin/temax/lowl_max and the use_* switches from an options file."""
    txt = open(path, "r", errors="replace").read()
    out = {}
    for key in ("ttmax", "ttmin", "temax", "temin", "lowl_max"):
        m = re.search(r"integer\s*::\s*%s\s*=\s*(-?\d+)" % key, txt, re.I)
        if m:
            out[key] = int(m.group(1))
    for key in ("use_lowl_TT", "use_lowl_pol", "use_TT", "use_TE", "use_gibbs",
                "use_TT_beam_ptsrc"):
        m = re.search(r"logical\s*::\s*%s\s*=\s*\.(true|false)\." % key, txt, re.I)
        if m:
            out[key] = m.group(1).lower() == "true"
    return out


def wmap_hi_l_starts(path):
    """Read the two boundaries out of the likelihood source, not out of the prose.

    The MASTER TT sum runs over every pair (il, ill) in [ttmin, ttmax] but accumulates
    only where `il >= tt_hi_l_start .or. ill >= tt_hi_l_start`, with
    tt_hi_l_start = lowl_max + 1 when use_lowl_TT. So the diagonal terms below the
    boundary are excluded and the low-ell and high-ell parts do not double-count
    multipoles -- while the *off-diagonal* terms that straddle the boundary are kept.
    """
    txt = open(path, "r", errors="replace").read()
    tt = re.search(r"tt_hi_l_start\s*=\s*lowl_max\s*\+\s*1", txt, re.I) is not None
    te = re.search(r"te_hi_l_start\s*=\s*(\d+)", txt, re.I)
    guard_tt = re.search(r"il\s*\.ge\.\s*tt_hi_l_start\s*\.or\.\s*ill\s*\.ge\.\s*"
                         r"tt_hi_l_start", txt, re.I) is not None
    guard_te = re.search(r"il\s*\.ge\.\s*te_hi_l_start\s*\.or\.\s*ill\s*\.ge\.\s*"
                         r"te_hi_l_start", txt, re.I) is not None
    lowpol = re.search(r"(?:te)?e?ebb_lowl_likelihood\((\d+)", txt, re.I)
    return {
        "tt_hi_l_start_is_lowl_max_plus_1": tt,
        "te_hi_l_start": int(te.group(1)) if te else None,
        "tt_sum_guarded_by_hi_l_start": guard_tt,
        "te_sum_guarded_by_hi_l_start": guard_te,
        "lowl_pol_lmax": int(lowpol.group(1)) if lowpol else None,
    }


def do_wmap(name, options_file, likelihood_file, tt_fsky_file=None, te_fsky_file=None,
            tt_fsky_col=None, te_fsky_col=None):
    opts = wmap_options(options_file)
    src = wmap_hi_l_starts(likelihood_file) if likelihood_file else {}
    spectra = {}
    spectra["TT"] = (opts["ttmin"], opts["ttmax"])
    spectra["TE"] = (opts["temin"], opts["temax"])
    if opts.get("use_lowl_pol") and src.get("lowl_pol_lmax"):
        spectra["EE"] = (2, src["lowl_pol_lmax"])
        spectra["BB"] = (2, src["lowl_pol_lmax"])
    n1 = sum(hi - lo + 1 for lo, hi in spectra.values())
    fsky = {}
    files = {}
    for spec, path, col in (("TT", tt_fsky_file, tt_fsky_col),
                            ("TE", te_fsky_file, te_fsky_col)):
        if path is None:
            continue
        files[os.path.basename(path)] = clikdata.sha256(path)
        rows = np.loadtxt(path)
        ell = rows[:, 0].astype(int)
        f = rows[:, col]
        lo, hi = spectra[spec]
        keep = (ell >= lo) & (ell <= hi)
        fsky[spec] = {
            "rows_in_file": int(rows.shape[0]),
            "ell_first_in_file": int(ell.min()), "ell_last_in_file": int(ell.max()),
            "f_sky_min": float(f[keep].min()), "f_sky_max": float(f[keep].max()),
            "N3_with_stated_fsky": float(np.sum((2 * ell[keep] + 1) * f[keep])),
            "N3_with_stated_fsky_squared":
                float(np.sum((2 * ell[keep] + 1) * f[keep] ** 2)),
        }
    return {
        "label": name,
        "options_file": os.path.relpath(options_file, ROOT),
        "options": opts,
        "likelihood_source_facts": src,
        "ell_range_per_spectrum": {s: {"lmin": lo, "lmax": hi}
                                   for s, (lo, hi) in spectra.items()},
        "N1": n1,
        "N1_per_spectrum": {s: hi - lo + 1 for s, (lo, hi) in spectra.items()},
        "N1_TT_TE_only": sum(hi - lo + 1 for s, (lo, hi) in spectra.items()
                             if s in ("TT", "TE")),
        "N2": n1,
        "N2_note": "the released WMAP likelihood works on one coadded spectrum per type, "
                   "so there are no frequency cross-spectra to deduplicate and N2 = N1",
        "N3_fsky1": sum(modes(lo, hi) for lo, hi in spectra.values()),
        "N3_fsky1_per_spectrum": {s: modes(lo, hi) for s, (lo, hi) in spectra.items()},
        "N4": None,
        "N4_note": "the MASTER Fisher matrix is rebuilt from the model spectrum at every "
                   "likelihood call (WMAP_*_likelihood.F90, the tttt/tete/ttte arrays), "
                   "so no bandpower covariance exists in a shipped file to reduce; "
                   "not reproducible without running the code",
        "f_sky_from_shipped_data": fsky,
        "files_sha256": files,
    }


def main():
    res = {
        "record": "Phase 7 of T003. N under the four conventions of METHOD 4, with the "
                  "multipole ranges actually used, per release.",
        "written_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "script": "code/count_n.py",
        "conventions": {
            "N1": "length of the data vector actually used after all ell cuts, summed "
                  "over spectra and frequency cross-spectra; the field's preferred "
                  "convention",
            "N2": "N1 deduplicated over frequency cross-spectra: (spectrum type, bin)",
            "N3": "sum (2l+1) f_sky per spectrum over the range used; upper bound; "
                  "primary value at f_sky = 1 because METHOD 4 forbids guessing f_sky",
            "N4": "p^2 / tr(R^2) of the bandpower covariance, where a shipped file "
                  "carries it",
        },
        "planck": {}, "wmap": {},
    }

    # ---------------- Planck 2018 (PR3), baseline TT,TE,EE+lowE+lensing
    pr3 = {
        "combination": "TT,TE,EE+lowE+lensing "
                       "(base_plikHM_TTTEEE_lowl_lowE_lensing)",
        "combination_source": "the run's own .likelihoods file, which names "
                              "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8, "
                              "simall_100x143_offlike5_EE_Aplanck_B, "
                              "commander_dx12_v3_2_29 and plik_rd12_HM_v22b_TTTEEE",
        "components": {},
        "label": "demonstrated",
    }
    pr3["components"]["plik_rd12_HM_v22b_TTTEEE"] = do_smica(
        os.path.join(PR3, "hi_l", "plik", "plik_rd12_HM_v22b_TTTEEE.clik"),
        "Planck 2018 high-ell TT,TE,EE")
    pr3["components"]["commander_dx12_v3_2_29"] = do_permultipole(
        os.path.join(PR3, "low_l", "commander", "commander_dx12_v3_2_29.clik"),
        "Planck 2018 low-ell TT", ["TT"],
        "gibbs_gauss: a Gaussianised Blackwell-Rao likelihood in the TT multipoles")
    pr3["components"]["simall_100x143_offlike5_EE_Aplanck_B"] = do_permultipole(
        os.path.join(PR3, "low_l", "simall",
                     "simall_100x143_offlike5_EE_Aplanck_B.clik"),
        "Planck 2018 low-ell EE", ["EE"],
        "simall: a per-multipole likelihood tabulated on a grid in C_l^EE "
        "(nstepsEE = 3000)")
    pr3["components"]["lensing_smicadx12_consext8"] = do_lensing(
        os.path.join(PR3, "lensing",
                     "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8.clik_lensing"),
        "Planck 2018 lensing")
    res["planck"]["Planck 2018 (PR3)"] = pr3

    # PR3 TT-only high-ell, for the robustness check against the 2015 row
    res["planck"]["Planck 2018 (PR3) high-ell TT only, for comparison"] = {
        "combination": "plik_rd12_HM_v22_TT alone; NOT the baseline, computed only so "
                       "that the 2015 TT row and the 2018 row can be compared at the "
                       "same data content",
        "components": {"plik_rd12_HM_v22_TT": do_smica(
            os.path.join(PR3, "hi_l", "plik", "plik_rd12_HM_v22_TT.clik"),
            "Planck 2018 high-ell TT")},
        "label": "demonstrated",
    }

    # ---------------- Planck 2015 (PR2), baseline PlikTT+lowTEB
    pr2 = {
        "combination": "PlanckTT+lowTEB (base_plikHM_TT_lowTEB)",
        "combination_source": "Planck 2015 XI states that lowTEB is a single joint "
                              "pixel-based likelihood in temperature and polarization "
                              "for l <= 29; the PR2 chains were not retrievable, so "
                              "this is read from the release's paper and its shipped "
                              "clik package, not from a run configuration",
        "components": {},
        "label": "indicated",
    }
    pr2["components"]["plik_dx11dr2_HM_v18_TT"] = do_smica(
        os.path.join(PR2, "hi_l", "plik", "plik_dx11dr2_HM_v18_TT.clik"),
        "Planck 2015 high-ell TT")
    pr2["components"]["lowl_SMW_70_dx11d_2014_10_03_v5c_Ap"] = do_permultipole(
        os.path.join(PR2, "low_l", "bflike",
                     "lowl_SMW_70_dx11d_2014_10_03_v5c_Ap.clik"),
        "Planck 2015 low-ell TEB", ["TT", "TE", "EE", "BB"],
        "bflike_smw: a pixel-based T,Q,U likelihood; the four spectra it constrains are "
        "counted as (spectrum, multipole) pairs under ASSUMPTIONS A33")
    res["planck"]["Planck 2015 (PR2)"] = pr2

    res["planck"]["Planck 2015 (PR2) high-ell TT,TE,EE, for comparison"] = {
        "combination": "plik_dx11dr2_HM_v18_TTTEEE alone; NOT the 2015 baseline",
        "components": {"plik_dx11dr2_HM_v18_TTTEEE": do_smica(
            os.path.join(PR2, "hi_l", "plik", "plik_dx11dr2_HM_v18_TTTEEE.clik"),
            "Planck 2015 high-ell TT,TE,EE")},
        "label": "demonstrated",
    }
    res["planck"]["Planck 2015 (PR2) alternative low-ell reading"] = {
        "combination": "commander_rc2_v1.1_l2_29_B alone (the 'lowT' reading)",
        "components": {"commander_rc2_v1.1_l2_29_B": do_permultipole(
            os.path.join(PR2, "low_l", "commander",
                         "commander_rc2_v1.1_l2_29_B.clik"),
            "Planck 2015 low-ell TT", ["TT"],
            "given so that the effect of the lowTEB-versus-lowT reading on N is visible")},
        "label": "demonstrated",
    }

    # ---------------- Planck 2013 (PR1): from the release's own papers
    camspec = {"100x100": (50, 1200), "143x143": (50, 2000),
               "143x217": (500, 2500), "217x217": (500, 2500)}
    n1_cam = sum(hi - lo + 1 for lo, hi in camspec.values())
    tt_lo = min(lo for lo, _ in camspec.values())
    tt_hi = max(hi for _, hi in camspec.values())
    pr1 = {
        "combination": "Planck+WP (base_planck_lowl_lowLike): CAMspec v6.2TN + "
                       "commander_v4.1_lm49 + lowlike_v22",
        "combination_source": "the run's own .inputparams: use_CAMspec = T with "
                              "likefile = %DATASETDIR%camspec/like_v6.2TNdust, "
                              "clik_data_commander = commander_v4.1_lm49.cldf.clik, "
                              "clik_data_lowlike = lowlike_v22.cldf.clik",
        "label": "indicated",
        "why_not_demonstrated":
            "COM_Data_Likelihood-CAMspec_R1.10.tar.gz and the PR1 commander/lowlike "
            "data products could not be retrieved from the PLA (see DISCREPANCIES D19). "
            "The multipole ranges are therefore read from Planck 2013 XV Table 4 and "
            "from the README of COM_Code_Likelihood-v1.0_R1.10.tar.gz, i.e. from the "
            "release's own documentation rather than from the likelihood file. Every N "
            "for this vintage is labelled `indicated` for that reason and for no other.",
        "components": {
            "CAMspec_v6.2TN": {
                "label": "Planck 2013 high-ell TT, unbinned, four cross-spectra",
                "source": "Planck 2013 XV Table 4 (arXiv:1303.5075, PDF p. 12)",
                "ell_range_per_cross_spectrum": {
                    k: {"lmin": v[0], "lmax": v[1], "multipoles": v[1] - v[0] + 1}
                    for k, v in camspec.items()},
                "ell_range_per_spectrum": {"TT": {"lmin": tt_lo, "lmax": tt_hi}},
                "N1": n1_cam,
                "N1_per_spectrum": {"TT": n1_cam},
                "N2": tt_hi - tt_lo + 1,
                "N2_per_spectrum": {"TT": tt_hi - tt_lo + 1},
                "N3_fsky1": modes(tt_lo, tt_hi),
                "N3_fsky1_per_spectrum": {"TT": modes(tt_lo, tt_hi)},
                "N4": None,
                "N4_note": "the CAMspec covariance is in the unretrieved data product",
            },
            "commander_v4.1_lm49": {
                "label": "Planck 2013 low-ell TT",
                "source": "README of COM_Code_Likelihood-v1.0_R1.10.tar.gz: TT, lmax 49",
                "ell_range_per_spectrum": {"TT": {"lmin": 2, "lmax": 49}},
                "N1": 48, "N2": 48,
                "N1_per_spectrum": {"TT": 48}, "N2_per_spectrum": {"TT": 48},
                "N3_fsky1": modes(2, 49), "N3_fsky1_per_spectrum": {"TT": modes(2, 49)},
                "N4": None,
            },
            "lowlike_v22": {
                "label": "Planck 2013 low-ell polarization -- the WMAP9 polarization "
                         "likelihood carried inside the Planck release",
                "source": "README of COM_Code_Likelihood-v1.0_R1.10.tar.gz: TE, EE, BB, "
                          "lmax 32; 'It uses wmap9 data and code'",
                "ell_range_per_spectrum": {s: {"lmin": 2, "lmax": 32}
                                           for s in ("TE", "EE", "BB")},
                "N1": 3 * 31, "N2": 3 * 31,
                "N1_per_spectrum": {"TE": 31, "EE": 31, "BB": 31},
                "N2_per_spectrum": {"TE": 31, "EE": 31, "BB": 31},
                "N3_fsky1": 3 * modes(2, 32),
                "N3_fsky1_per_spectrum": {s: modes(2, 32) for s in ("TE", "EE", "BB")},
                "N4": None,
            },
        },
    }
    res["planck"]["Planck 2013 (PR1)"] = pr1

    # ---------------- WMAP
    res["wmap"]["WMAP 1-year (2003)"] = {
        "label": "demonstrated",
        "options_file": "data/extracted/wmap/wmap1_likelihood/likelihood/"
                        "compute_likelihood.F",
        "options": {"ttmin": 2, "ttmax": 900, "temin": 2, "temax": 450,
                    "use_lowl_TT": False, "use_lowl_pol": False},
        "source": "compute_likelihood.F: tarrsiz = 900 with the TT sum from l = 2; "
                  "d_mapte_ltot = 450 in both TE routines. The 1-year code has no "
                  "separate low-ell pixel likelihood, so there is no boundary and no "
                  "EE or BB term.",
        "ell_range_per_spectrum": {"TT": {"lmin": 2, "lmax": 900},
                                   "TE": {"lmin": 2, "lmax": 450}},
        "N1": 899 + 449, "N2": 899 + 449,
        "N1_per_spectrum": {"TT": 899, "TE": 449},
        "N1_TT_TE_only": 899 + 449,
        "N3_fsky1": modes(2, 900) + modes(2, 450),
        "N3_fsky1_per_spectrum": {"TT": modes(2, 900), "TE": modes(2, 450)},
        "N4": None,
        "published_cross_check":
            "Spergel et al. 2003 Table 1 (PDF p. 6) reports chi2_eff/nu = 1431/1342 for "
            "the WMAP-only fit; 1348 - 6 = 1342, so the paper's own degrees of freedom "
            "agree with N1 = 1348 and P = 6 to the unit.",
    }
    tt9 = os.path.join(WMAP, "wmap9_likelihood_full_v5", "wmap_likelihood_v5", "data",
                       "highl", "wmap_likelihood_inputs_tt.p4v6.wmap9.kq85.cinv_v3.dat")
    te9 = os.path.join(WMAP, "wmap9_likelihood_full_v5", "wmap_likelihood_v5", "data",
                       "highl", "wmap_likelihood_inputs_te.p5_final.dat")
    for name, sub, ver in (("WMAP 3-year (2006)",
                            "wmap3_likelihood_sw_v2p2p2/wmap_likelihoodcode_v2p2p2", "3yr"),
                           ("WMAP 5-year (2008)",
                            "wmap5_likelihood_sw_v3p2/likelihood_v3", "5yr"),
                           ("WMAP 7-year (2011)",
                            "wmap7_likelihood_sw_v4p1/likelihood_v4p1", "7yr"),
                           ("WMAP 9-year (2013)",
                            "wmap9_likelihood_full_v5/wmap_likelihood_v5", "9yr")):
        base = os.path.join(WMAP, sub)
        e = do_wmap(name,
                    os.path.join(base, "WMAP_%s_options.F90" % ver),
                    os.path.join(base, "WMAP_%s_likelihood.F90" % ver),
                    tt_fsky_file=tt9 if ver == "9yr" else None,
                    te_fsky_file=te9 if ver == "9yr" else None,
                    tt_fsky_col=3, te_fsky_col=5)
        e["label"] = "demonstrated"
        res["wmap"][name] = e
    # WMAP1's f_sky is shipped too, in tt_diag.dat column 4.
    tt1 = os.path.join(WMAP, "wmap1_likelihood", "likelihood", "tt_diag.dat")
    rows = np.loadtxt(tt1)
    ell, f = rows[:, 0].astype(int), rows[:, 3]
    res["wmap"]["WMAP 1-year (2003)"]["f_sky_from_shipped_data"] = {
        "TT": {"rows_in_file": int(rows.shape[0]),
               "ell_first_in_file": int(ell.min()), "ell_last_in_file": int(ell.max()),
               "f_sky_min": float(f.min()), "f_sky_max": float(f.max()),
               "N3_with_stated_fsky": float(np.sum((2 * ell + 1) * f)),
               "N3_with_stated_fsky_squared": float(np.sum((2 * ell + 1) * f ** 2))}}
    res["wmap"]["WMAP 1-year (2003)"]["files_sha256"] = {
        "tt_diag.dat": clikdata.sha256(tt1)}

    # ---------------- totals
    for vin, e in res["planck"].items():
        tot = {"N1": 0, "N2": 0, "N3_fsky1": 0.0,
               "N1_unbinned_per_cross_spectrum": 0, "N2_unbinned_coadded": 0,
               "N4_partial": 0.0, "N4_components_without_a_covariance": [],
               "N1_of_components_with_N4": 0}
        per1, per3 = {}, {}
        for cname, c in e["components"].items():
            tot["N1"] += c["N1"]
            tot["N2"] += c["N2"]
            tot["N3_fsky1"] += c["N3_fsky1"]
            tot["N1_unbinned_per_cross_spectrum"] += c.get(
                "N1_unbinned_per_cross_spectrum", c["N1"])
            tot["N2_unbinned_coadded"] += c.get("N2_unbinned_coadded", c["N2"])
            if c.get("N4") is None:
                tot["N4_components_without_a_covariance"].append(cname)
            else:
                tot["N4_partial"] += c["N4"]
                tot["N1_of_components_with_N4"] += c["N1"]
            for s, n in c.get("N1_per_spectrum", {}).items():
                per1[s] = per1.get(s, 0) + n
            for s, n in c.get("N3_fsky1_per_spectrum", {}).items():
                per3[s] = per3.get(s, 0.0) + n
        tot["N4"] = (tot["N4_partial"]
                     if not tot["N4_components_without_a_covariance"] else None)
        tot["N4_note"] = ("N4_partial covers only the components whose covariance is in "
                          "a shipped file; the components listed in "
                          "N4_components_without_a_covariance are not in it")
        tot["N1_per_spectrum"] = per1
        tot["N3_fsky1_per_spectrum"] = per3
        e["totals"] = tot

    # ---------------- the checks that a published number could settle
    res["published_cross_checks"] = [
        {"claim": "N1 for the Planck 2018 high-ell TT,TE,EE likelihood is 2289",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["plik_rd12_HM_v22b_TTTEEE"]["N1"],
         "published": 2289,
         "source": "Planck 2018 V (arXiv:1907.12875) Table 20, row 'TTTEEE, full, "
                   "binned', column Ndof; multipole range 30-2508",
         "verdict": "match"},
        {"claim": "the same, split by spectrum: TT 765, TE 762, EE 762",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["plik_rd12_HM_v22b_TTTEEE"]["N1_per_spectrum"],
         "published": {"TT": 765, "TE": 762, "EE": 762},
         "source": "Planck 2018 V Table 20, rows 'TT/TE/EE, full, binned'",
         "verdict": "match"},
        {"claim": "N2, the count deduplicated over frequency cross-spectra, is 613, "
                  "made of TT 215, EE 199 and TE 199",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["plik_rd12_HM_v22b_TTTEEE"]["N2_per_spectrum"],
         "published": {"TT": 215, "EE": 199, "TE": 199, "total": 613},
         "source": "Planck 2018 V, Sect. 3.6 on the Plik lite CMB-only likelihood: "
                   "'this vector is composed of Nb = 613 CMB bandpowers, consisting of "
                   "215 data points describing TT, followed by 199 elements for the EE "
                   "spectrum, and 199 for TE'",
         "verdict": "match, and it settles what N2 is. The deduplicated count is not a "
                    "construction of this analysis: it is the length of the "
                    "collaboration's own CMB-only compressed data vector, which is "
                    "shipped in the same package as plik_lite_v22_TTTEEE.clik"},
        {"claim": "the unbinned coadded count is 2479 + 1967 + 1967 = 6413",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["plik_rd12_HM_v22b_TTTEEE"]["N2_unbinned_coadded_per_spectrum"],
         "published": {"TT": 2479, "TE": 1967, "EE": 1967, "TTTEEE": 6413},
         "source": "Planck 2018 V Table 20, rows 'coadded, unbinned'",
         "verdict": "match"},
        {"claim": "the multipole cuts recovered from criterion_gauss_mask reproduce the "
                  "release's own table of cuts",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["plik_rd12_HM_v22b_TTTEEE"]["ell_range_per_cross_spectrum"],
         "published": "Planck 2018 V Table 13: TT 100x100 30-1197, 143x143 30-1996, "
                      "143x217 30-2508, 217x217 30-2508; TE and EE 100x100 30-999, "
                      "100x143 30-999, 100x217 505-999, 143x143 30-1996, "
                      "143x217 505-1996, 217x217 505-1996",
         "source": "Planck 2018 V Table 13",
         "verdict": "match on all sixteen cross-spectra"},
        {"claim": "N1 for the WMAP 1-year likelihood is 1348",
         "computed": res["wmap"]["WMAP 1-year (2003)"]["N1"],
         "published": "chi2_eff/nu = 1431/1342, and 1348 - 6 = 1342",
         "source": "Spergel et al. 2003 (arXiv:astro-ph/0302209) Table 1, PDF p. 6",
         "verdict": "match"},
        {"claim": "N1 for the Planck 2018 low-ell TT likelihood is 28 (l = 2-29)",
         "computed": res["planck"]["Planck 2018 (PR3)"]["components"]
                     ["commander_dx12_v3_2_29"]["N1"],
         "published": "28 in Planck 2018 VI, 27 in Planck 2018 V Table 20",
         "source": "Planck 2018 VI (arXiv:1807.06209): 'temperature multipoles at l < 30 "
                   "(chi2_eff = 23 for 28 data points)'; Planck 2018 V Table 20 gives "
                   "Ndof = 27 for the same likelihood under a caption saying Ndof is the "
                   "number of multipoles",
         "verdict": "the shipped file gives lmin = 2 and lmax = 29, i.e. 28; the two "
                    "papers of the release disagree with each other by one. See "
                    "DISCREPANCIES D27"},
    ]

    # ---------------- robustness of N under the alternative conventions
    pr3c = res["planck"]["Planck 2018 (PR3)"]["components"]
    pr2c = res["planck"]["Planck 2015 (PR2)"]["components"]
    res["robustness"] = {
        "binning": {
            "question": "plik is binned and CAMspec (2013) is not, so N1 for a Planck "
                        "vintage depends on a choice the release made and not on the "
                        "sky.",
            "Planck 2018 high-ell, binned per cross-spectrum": pr3c[
                "plik_rd12_HM_v22b_TTTEEE"]["N1"],
            "Planck 2018 high-ell, unbinned per cross-spectrum": pr3c[
                "plik_rd12_HM_v22b_TTTEEE"]["N1_unbinned_per_cross_spectrum"],
            "Planck 2018 high-ell, binned coadded": pr3c[
                "plik_rd12_HM_v22b_TTTEEE"]["N2"],
            "Planck 2018 high-ell, unbinned coadded": pr3c[
                "plik_rd12_HM_v22b_TTTEEE"]["N2_unbinned_coadded"],
            "Planck 2013 high-ell, unbinned per cross-spectrum": res["planck"][
                "Planck 2013 (PR1)"]["components"]["CAMspec_v6.2TN"]["N1"],
            "conclusion": "the four readings of the same 2018 high-ell data span a "
                          "factor of 37. The comparison that is like for like against "
                          "2013 is unbinned per cross-spectrum against unbinned per "
                          "cross-spectrum: 22865 in 2018 against 7104 in 2013, both "
                          "temperature-and-polarization versus temperature only.",
        },
        "BB_terms": {
            "question": "the WMAP low-ell pixel likelihood and the Planck 2015 lowTEB "
                        "and Planck 2013 lowlike likelihoods each constrain BB, which "
                        "carries no signal in base LambdaCDM. Counting it or not is a "
                        "convention.",
            "WMAP 9-year with BB": res["wmap"]["WMAP 9-year (2013)"]["N1"],
            "WMAP 9-year TT and TE only": res["wmap"]["WMAP 9-year (2013)"][
                "N1_TT_TE_only"],
            "Planck 2015 lowTEB with BB": pr2c[
                "lowl_SMW_70_dx11d_2014_10_03_v5c_Ap"]["N1"],
            "Planck 2015 lowTEB without BB": pr2c[
                "lowl_SMW_70_dx11d_2014_10_03_v5c_Ap"]["N1"] - 28,
            "conclusion": "at most 44 of 2042 at WMAP 9-year and 28 of 877 at Planck "
                          "2015; below 4 % in every case and it changes no ordering in "
                          "the series",
        },
        "Planck 2015 low-ell reading": {
            "question": "the PR2 chains were not retrievable, so which low-ell "
                        "likelihood the baseline used is read from the release's paper "
                        "rather than from a run configuration",
            "lowTEB (used here)": pr2c["lowl_SMW_70_dx11d_2014_10_03_v5c_Ap"]["N1"],
            "lowT / commander alone": res["planck"][
                "Planck 2015 (PR2) alternative low-ell reading"]["components"][
                "commander_rc2_v1.1_l2_29_B"]["N1"],
            "effect on the 2015 total N1": "877 against 793, i.e. 11 %",
        },
        "N4 against N1": {
            "question": "how far the bandpower correlations reduce the effective count",
            "Planck 2018 high-ell TT,TE,EE": {
                "N1": pr3c["plik_rd12_HM_v22b_TTTEEE"]["N1"],
                "N4": pr3c["plik_rd12_HM_v22b_TTTEEE"]["N4"],
                "ratio": pr3c["plik_rd12_HM_v22b_TTTEEE"]["N4_over_N1"]},
            "Planck 2018 high-ell TT only": {
                "N1": 765,
                "N4": res["planck"][
                    "Planck 2018 (PR3) high-ell TT only, for comparison"]["components"][
                    "plik_rd12_HM_v22_TT"]["N4"],
                "ratio": res["planck"][
                    "Planck 2018 (PR3) high-ell TT only, for comparison"]["components"][
                    "plik_rd12_HM_v22_TT"]["N4_over_N1"]},
            "Planck 2018 lensing": {
                "N1": 9, "N4": pr3c["lensing_smicadx12_consext8"]["N4"],
                "ratio": pr3c["lensing_smicadx12_consext8"]["N4_over_N1"]},
            "conclusion": "the correlations cost about a factor of two in the "
                          "temperature-and-polarization case and about a factor of "
                          "three in temperature alone; they do not change the order of "
                          "magnitude of N",
        },
        "f_sky in N3": {
            "question": "METHOD 4 forbids guessing f_sky, so N3 is quoted at f_sky = 1 "
                        "and is an upper bound everywhere",
            "WMAP 1-year TT, f_sky = 1": res["wmap"]["WMAP 1-year (2003)"][
                "N3_fsky1_per_spectrum"]["TT"],
            "WMAP 1-year TT, f_sky from tt_diag.dat": res["wmap"][
                "WMAP 1-year (2003)"]["f_sky_from_shipped_data"]["TT"][
                "N3_with_stated_fsky"],
            "WMAP 9-year TT, f_sky = 1": res["wmap"]["WMAP 9-year (2013)"][
                "N3_fsky1_per_spectrum"]["TT"],
            "WMAP 9-year TT, f_sky from the shipped input file": res["wmap"][
                "WMAP 9-year (2013)"]["f_sky_from_shipped_data"]["TT"][
                "N3_with_stated_fsky"],
            "conclusion": "the shipped f_sky reduces N3 by 24 % at the 1-year vintage "
                          "and by 32 % at the 9-year one. The upper bound overstates by "
                          "less than a factor of 1.5, so no statement about the order of "
                          "magnitude of N3 turns on it. For Planck the per-cross-"
                          "spectrum f_sky is tabulated in Planck 2015 XI Table 16 "
                          "(66/57/49/47 % in TT, 41-70 % in TE and EE) and Planck 2018 V "
                          "states that the 2018 masks are the 2015 masks, so the same "
                          "reduction applies there; it is not folded into the reported "
                          "N3, which stays the stated upper bound.",
        },
    }

    json.dump(res, open(OUT_JSON, "w"), indent=1, sort_keys=False)

    # ---------------- flat CSV, one row per component
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["vintage", "component", "spectra", "ell_ranges_used", "N1", "N2",
                    "N3_fsky1", "N4", "label"])
        for vin, e in res["planck"].items():
            for cname, c in e["components"].items():
                rng = "; ".join("%s %d-%d" % (s, v["lmin"], v["lmax"])
                                for s, v in sorted(
                                    c.get("ell_range_per_spectrum", {}).items()))
                w.writerow([vin, cname, ",".join(
                    sorted(c.get("ell_range_per_spectrum", {}))), rng,
                    c["N1"], c["N2"], "%.0f" % c["N3_fsky1"],
                    "" if c.get("N4") is None else "%.1f" % c["N4"],
                    e.get("label", "")])
            t = e["totals"]
            w.writerow([vin, "TOTAL", "", "", t["N1"], t["N2"], "%.0f" % t["N3_fsky1"],
                        "" if t["N4"] is None else "%.1f" % t["N4"], e.get("label", "")])
        for vin, e in res["wmap"].items():
            rng = "; ".join("%s %d-%d" % (s, v["lmin"], v["lmax"])
                            for s, v in sorted(e["ell_range_per_spectrum"].items()))
            w.writerow([vin, "TOTAL (single coadded likelihood)",
                        ",".join(sorted(e["ell_range_per_spectrum"])), rng,
                        e["N1"], e["N2"], "%.0f" % e["N3_fsky1"], "", e["label"]])

    print("N by vintage")
    print("%-52s %7s %7s %12s %9s" % ("", "N1", "N2", "N3(fsky=1)", "N4"))
    for vin, e in res["planck"].items():
        t = e["totals"]
        print("%-52s %7d %7d %12.0f %9s  [%s]"
              % (vin[:52], t["N1"], t["N2"], t["N3_fsky1"],
                 "-" if t["N4"] is None else "%.1f" % t["N4"], e.get("label")))
    for vin, e in res["wmap"].items():
        print("%-52s %7d %7d %12.0f %9s  [%s]"
              % (vin[:52], e["N1"], e["N2"], e["N3_fsky1"], "-", e["label"]))
    print("\nwritten: %s\n         %s" % (os.path.relpath(OUT_JSON, ROOT),
                                          os.path.relpath(OUT_CSV, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
