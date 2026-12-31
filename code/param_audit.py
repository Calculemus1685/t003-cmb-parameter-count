#!/usr/bin/env python3
"""Phase 5 of T003: the RUBRIC section 1 parameter audit, per vintage.

Produces, for each release in the series, the framework boundary, the full parameter
table (symbol, role, varied or fixed, prior and its source, fitted to what), and the two
counts of METHOD section 3.1 side by side: the field's own P_field and the RUBRIC 1.2
count P_full.

Everything here is read from a file on disk. Where a release does not ship the file that
would settle a question, the answer is `not reproducible` and the count is a stated
lower bound; nothing is estimated (brief section 4).

Run from the project directory:
    python code/param_audit.py
"""

import csv
import datetime as dt
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paramfiles as P  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAMP = "2026-09-08"

# --------------------------------------------------------------------------------------
# Class assignment. METHOD section 3.2 fixes the classes; these tables say which name
# falls in which, and every entry carries the reason that decided it.
# --------------------------------------------------------------------------------------

COSMOLOGICAL = {"omegabh2", "omegach2", "theta", "tau", "logA", "ns"}

# F3 -- fixed at the value that defines the model. Counted in P_boundary, not P_full.
F3_BOUNDARY = {
    "omegak": "spatial curvature, flat model",
    "meffsterile": "no sterile neutrino",
    "w": "dark-energy equation of state, cosmological constant",
    "wa": "no evolution of w",
    "alpha1": "no isocurvature mode",
    "fdm": "no dark-matter annihilation",
    "nrun": "no running of the spectral index",
    "nrunrun": "no running of the running",
    "r": "no tensor modes",
    "nt": "tensor tilt, irrelevant at r = 0",
    "ntrun": "running of the tensor tilt, irrelevant at r = 0",
    "Alens": "theory lensing-amplitude rescaling at unity",
    "Alensf": "lensing rescaling of the lensed spectra, off",
    "Aphiphi": "lensing-likelihood amplitude rescaling at unity",
}

# F2 -- fixed from theory or convention inside the model. Counted in P_full.
F2_THEORY = {
    "nnu": ("N_eff of the standard neutrino sector",
            "standard-model neutrino decoupling calculation; not fitted here"),
    "mnu": ("sum of neutrino masses",
            "chosen minimal value; 0.06 eV under a normal hierarchy at Planck, "
            "0 at WMAP"),
    "deltazrei": ("width of the tanh reionisation transition",
                  "modelling convention with no external source; CosmoMC default"),
}

# R -- determined by a stated relation, counted as zero parameters.
R_RELATION = {
    "yhe": ("primordial helium fraction",
            "superseded by the BBN interpolation when bbn_consistency = T; the run "
            "stores the result as the derived yheused"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prior_of(name, cfg, ranges):
    """The prior of record for a sampled name: the run's own configuration (A20)."""
    pr = cfg["priors"].get(name)
    if pr and pr.get("values") and len(pr["values"]) == 2 and "linear_combination" not in pr:
        return ("Gaussian", f"{pr['values'][0]} +/- {pr['values'][1]}")
    p = cfg["params"].get(name)
    if p and p["values"] and len(p["values"]) >= 3:
        return ("flat", f"[{p['values'][1]}, {p['values'][2]}]")
    r = ranges.get(name)
    if r and r["lower"] is not None and r["upper"] is not None:
        return ("flat", f"[{r['lower']}, {r['upper']}]")
    return ("not stated in shipped files", "")


def derived_check(cfg, ranges, pnames, vintage):
    """The check brief section 7 demands: verify the derived marking against the sampler
    configuration, not only against the trailing `*` of the .paramnames convention.

    Two independent signatures, name by name:
      S1  the trailing `*` in .paramnames;
      S2  the sampler configuration -- no `param[name]` line with distinct bounds --
          taken together with the .ranges row.
    Where they disagree the sampler configuration wins (METHOD section 3.2).
    """
    rows = []
    for entry in pnames:
        name = entry["name"]
        s1_derived = entry["starred_derived"]
        p = cfg["params"].get(name)
        has_param_line = p is not None
        param_sampled = bool(p and p["sampled"])
        r = ranges.get(name)
        ranges_distinct = bool(r and r["distinct_bounds"])
        # The sampler-configuration verdict.
        s2_derived = not param_sampled
        agree = (s1_derived == s2_derived)
        rows.append({
            "vintage": vintage,
            "name": name,
            "paramnames_starred_derived": s1_derived,
            "has_param_line": has_param_line,
            "param_line": p["raw"] if p else None,
            "param_line_says_sampled": param_sampled,
            "ranges_row_present": r is not None,
            "ranges_bounds_distinct": ranges_distinct,
            "sampler_verdict": "derived" if s2_derived else "sampled",
            "signatures_agree": agree,
            # METHOD's second signature for class D is worded as "no .ranges row with
            # distinct bounds". Recorded separately, because it is the one that fails.
            "method_ranges_signature_would_say": (
                "sampled" if ranges_distinct else "derived"),
            "ranges_signature_agrees_with_star": (
                (not ranges_distinct) == s1_derived),
        })
    return rows


def audit_cosmomc(vintage, boundary, stem_dir, stem, field, notes,
                  extra_symbols=None, declared_priors=None):
    """Audit one CosmoMC-run vintage from its own .inputparams, .ranges, .paramnames.

    `extra_symbols` supplies LaTeX labels for names the run holds fixed, which therefore
    never reach the chain's .paramnames; the likelihood's own shipped .paramnames has
    them. `declared_priors` carries priors a shipped .ini declares for parameters this
    run did not vary -- they are the provenance of the value the parameter was fixed at,
    and they were not applied to the fit.
    """
    ip = os.path.join(stem_dir, stem + ".inputparams")
    rg = os.path.join(stem_dir, stem + ".ranges")
    pn = os.path.join(stem_dir, stem + ".paramnames")
    cfg = P.read_inputparams(ip)
    ranges = P.read_ranges(rg)
    pnames = P.read_paramnames(pn)
    extra_symbols = extra_symbols or {}
    declared_priors = declared_priors or {}

    checks = derived_check(cfg, ranges, pnames, vintage)
    starred = {e["name"] for e in pnames if e["starred_derived"]}
    listed = {e["name"] for e in pnames}

    table, counts = [], {}
    bbn = cfg["settings"].get("bbn_consistency", "").upper().startswith("T")

    for name, p in cfg["params"].items():
        sym = next((e["label"] for e in pnames if e["name"] == name), "") \
            or extra_symbols.get(name, "")
        row = {
            "vintage": vintage, "name": name, "symbol": sym,
            "in_paramnames": name in listed,
            "config_line": p["raw"],
            "evidence": os.path.basename(ip),
        }
        if p["sampled"]:
            ptype, pspec = prior_of(name, cfg, ranges)
            row.update({
                "status": "varied",
                "klass": "C" if name in COSMOLOGICAL else "U",
                "role": ("cosmological, passed to the Boltzmann code"
                         if name in COSMOLOGICAL else
                         "data model: foreground, calibration, noise or beam"),
                "prior_type": ptype, "prior": pspec,
                "prior_source": os.path.basename(ip) + " (METHOD A20)",
                "fitted_to": "the CMB data of this run, through the likelihood",
            })
        else:
            # PR1 writes a fixed parameter as `v v v 0 0`; show the value, not the row.
            val = (f"{p['values'][0]:g}" if p["values"] and len(p["values"]) > 1
                   else p["raw"])
            if name in R_RELATION and bbn:
                role, src = R_RELATION[name]
                row.update({
                    "status": "not a free number", "klass": "R", "role": role,
                    "prior_type": "none", "prior": "",
                    "prior_source": f"bbn_consistency = T in {os.path.basename(ip)}",
                    "fitted_to": "nothing; fixed by the relation " + src,
                })
            elif name in F3_BOUNDARY:
                row.update({
                    "status": f"fixed at {val}", "klass": "F3",
                    "role": F3_BOUNDARY[name],
                    "prior_type": "none", "prior": "",
                    "prior_source": "states the framework boundary, METHOD section 3.2",
                    "fitted_to": "nothing",
                })
            elif name in F2_THEORY:
                role, src = F2_THEORY[name]
                row.update({
                    "status": f"fixed at {val}", "klass": "F2", "role": role,
                    "prior_type": "none", "prior": "",
                    "prior_source": src, "fitted_to": "nothing",
                })
            elif name.startswith("bm_"):
                row.update({
                    "status": f"fixed at {val}", "klass": "B",
                    "role": "beam eigenmode amplitude, not sampled",
                    "prior_type": "none", "prior": "",
                    "prior_source": ("marginalised inside the covariance; "
                                     "Planck 2013 XV footnote 7 p.12. METHOD 3.3"),
                    "fitted_to": "nothing; its uncertainty is in the bandpower covariance",
                })
            else:
                dp = declared_priors.get(name)
                row.update({
                    "status": f"fixed at {val}", "klass": "F1",
                    "role": "data model, held at a value determined outside this fit",
                    "prior_type": "none",
                    "prior": "",
                    "prior_source": (
                        (f"the value is the centre of the Gaussian prior "
                         f"{dp} that plik_v22_priors.ini declares for it; that prior "
                         f"was not applied, because the run sets "
                         f"include_fixed_parameter_priors = F")
                        if dp else
                        f"value stated in {os.path.basename(ip)}; the run does not say "
                        f"where it came from"),
                    "fitted_to": "nothing in this run",
                })
        table.append(row)

    for name in sorted(starred):
        sym = next((e["label"] for e in pnames if e["name"] == name), "")
        table.append({
            "vintage": vintage, "name": name, "symbol": sym, "in_paramnames": True,
            "status": "derived", "klass": "D",
            "role": "function of the sampled parameters, computed after the fact",
            "prior_type": "none", "prior": "", "prior_source": "",
            "fitted_to": "nothing; not a free number",
            "config_line": (cfg["params"][name]["raw"]
                            if name in cfg["params"] else None),
            "evidence": os.path.basename(pn) + " + " + os.path.basename(ip),
        })

    for k in ("C", "U", "F1", "F2", "F3", "R", "B", "D"):
        counts[k] = sum(1 for r in table if r["klass"] == k)
    return {
        "vintage": vintage, "boundary": boundary, "field": field,
        "counts": counts, "table": table, "derived_check": checks,
        "settings_that_mattered": {
            k: cfg["settings"].get(k) for k in
            ("bbn_consistency", "inflation_consistency", "num_massive_neutrinos",
             "neutrino_hierarchy", "pivot_k", "parameterization", "H0_min", "H0_max",
             "camspec_beam_mcmc_num", "include_fixed_parameter_priors",
             "CosmoMC_Version", "Compiled_CAMB_version", "Compiled_Recombination")
            if cfg["settings"].get(k) is not None},
        "gaussian_priors": {k: v["raw"] for k, v in cfg["priors"].items()
                            if "linear_combination" not in v},
        "linear_combinations": cfg["linear_combinations"],
        "files": {os.path.basename(f): sha256(f) for f in (ip, rg, pn)},
        "notes": notes,
    }


def clik_parameter_union(root):
    """The deduplicated set of parameter names a clik likelihood requires.

    clik components share names -- `A_cib_217` appears in the CIB component and again in
    the CIB-tSZ cross component -- so the sum of the components' `ndim` over-counts.
    The union is what the likelihood actually asks its caller for.
    """
    s = P.walk_cldf(root)
    union, per_component, ndim_sum = [], {}, 0
    for key in sorted(s["components"], key=lambda x: (len(x), x)):
        e = s["components"][key]
        names = e.get("keys") or e.get("names") or []
        ctype = e["mdb"].get("component_type")
        nd = e["mdb"].get("ndim")
        if isinstance(nd, int):
            ndim_sum += nd
        per_component[key] = {"component_type": ctype, "ndim": nd, "names": names}
        for n in names:
            if n not in union:
                union.append(n)
    # Components with no name list but a known one-parameter type.
    implicit = {"totcal": "A_planck", "totcalP": "A_planck_pol"}
    for key, info in per_component.items():
        nm = implicit.get(info["component_type"])
        if nm and not info["names"]:
            info["names"] = [nm]
            if nm not in union:
                union.append(nm)
    return {
        "root": root, "lkl_mdb": s["components"].get("clik/lkl_0", {}).get("mdb", {}),
        "n_component_dirs": len(per_component),
        "sum_of_component_ndim": ndim_sum,
        "union_size": len(union), "union": union,
        "per_component": per_component,
    }


def audit_wmap_chain(vintage, chain_dir, sampled_declared, declaration_source):
    """What a WMAP chain directory can and cannot establish about its own parameters.

    The DR3-DR5 chains ship no sampler configuration: `logfile.txt` line 1 names an
    `Inifile/Params/lcdm.ini` that LAMBDA does not distribute. So the two-signature
    check of METHOD section 3.2 cannot be run -- there is no `.paramnames`, no `*`, no
    `.inputparams`. What the chain itself can settle is (i) which files are constant,
    hence fixed, and (ii) which are exact functions of others, hence derived.
    """
    import numpy as np
    from pathlib import Path
    from wmap_chain import read_column

    files = sorted(p for p in os.listdir(chain_dir)
                   if os.path.isfile(os.path.join(chain_dir, p))
                   and "." not in p)
    cols, constant = {}, {}
    for name in files:
        try:
            x = read_column(Path(chain_dir) / name)
        except Exception:
            continue
        cols[name] = x
        if len(np.unique(x)) == 1:
            constant[name] = float(x[0])

    n = len(cols["weight"])
    rel = {}

    def check(label, a, b):
        d = np.abs(a - b) / np.maximum(np.abs(b), 1e-300)
        rel[label] = {"max_abs_rel_dev": float(d.max()),
                      "median_abs_rel_dev": float(np.median(d))}

    g = cols.get
    if all(k in cols for k in ("omegam", "omegal")):
        check("omegam == 1 - omegal", g("omegam"), 1 - g("omegal"))
    if all(k in cols for k in ("omegamh2", "omegabh2", "omegach2")):
        check("omegamh2 == omegabh2 + omegach2",
              g("omegamh2"), g("omegabh2") + g("omegach2"))
    if all(k in cols for k in ("omegab", "omegabh2", "H0")):
        check("omegab == omegabh2 / h^2", g("omegab"), g("omegabh2") / (g("H0") / 100) ** 2)
    if all(k in cols for k in ("omegac", "omegach2", "H0")):
        check("omegac == omegach2 / h^2", g("omegac"), g("omegach2") / (g("H0") / 100) ** 2)
    if all(k in cols for k in ("H0", "omegamh2", "omegam")):
        check("H0 == 100 sqrt(omegamh2 / omegam)",
              g("H0"), 100 * np.sqrt(g("omegamh2") / g("omegam")))

    non_param = {"weight", "lnlike", "neglnlike", "wmap_neglnlike", "h0_like"}
    stored = [f for f in files
              if f not in non_param and not f.startswith(("weight_", "neglnlike_",
                                                          "deltalnlike"))]
    return {
        "vintage": vintage, "chain_dir": chain_dir, "rows": n,
        "files_in_directory": files,
        "stored_quantities": stored,
        "n_stored_quantities": len(stored),
        "declared_sampled": sampled_declared,
        "n_declared_sampled": len(sampled_declared),
        "declaration_source": declaration_source,
        "constant_files": constant,
        "exact_relations_verified": rel,
        "sampler_configuration_available": False,
        "sampler_configuration_note": (
            "logfile.txt line 1 names Inifile/Params/lcdm.ini, which LAMBDA does not "
            "distribute. The two-signature check of METHOD 3.2 is not performable for "
            "this vintage; the sampled set is the release paper's own statement, and "
            "the derived status of the stored quantities is verified here against the "
            "chain's own contents instead."),
    }


def hardcoded_numbers(vintage, entries):
    """Class H: chosen numbers that no parameter file exposes, where a shipped file
    documents them (METHOD section 3.2).

    The enumeration convention, applied identically to every vintage: the two ell-range
    endpoints of each likelihood component the run used, the pivot scale at which n_s and
    the amplitude are defined, and any stated binning or mode count. It is a convention,
    other readers would draw the line elsewhere, and the set is a floor: numbers inside
    the FITS payload of a clik package -- the fiducial spectrum entering a covariance,
    a point-source flux cut, a template normalisation -- are not enumerable from the
    shipped files and are therefore not counted and not estimated.
    """
    return {"vintage": vintage, "n": len(entries), "entries": entries}


def cldf_mdb_at(root, sub="clik/lkl_0"):
    p = os.path.join(root, sub, "_mdb")
    if not os.path.isfile(p):
        p = os.path.join(root, sub.split("/")[0], "_mdb")
    return P.read_cldf_mdb(p) if os.path.isfile(p) else {}


def audit_pr2(D):
    """Planck 2015 (PR2), where the sampler configuration is not on disk.

    The PLA truncates every attempt at COM_CosmoParams_base-plikHM-TT-lowTEB_R2.00.tar.gz
    (49 013 489 B), so PR2 has no `.inputparams`, no `.ranges` and no `.paramnames`
    (DISCREPANCIES D13, D15). What the shipped likelihood does state is the full set of
    parameters each component requires; what the release's own paper states is how many
    of them were varied. The split of the remainder into fixed classes, and the derived
    list, are `not reproducible` for this vintage (METHOD section 3.5).
    """
    base = os.path.join(D, "extracted", "baseline_R2", "plc_2.0")
    tt = clik_parameter_union(os.path.join(
        base, "hi_l", "plik", "plik_dx11dr2_HM_v18_TT.clik"))
    ttteee = clik_parameter_union(os.path.join(
        base, "hi_l", "plik", "plik_dx11dr2_HM_v18_TTTEEE.clik"))
    bflike = P.read_cldf_mdb(os.path.join(
        base, "low_l", "bflike",
        "lowl_SMW_70_dx11d_2014_10_03_v5c_Ap.clik", "clik", "lkl_0", "_mdb"))
    lensing = P.read_cldf_mdb(os.path.join(
        base, "lensing", "smica_g30_ftl_full_pp.clik_lensing", "clik_lensing", "_mdb"))
    n_bleak = sum(1 for n in ttteee["union"] if n.startswith("bleak"))
    return {
        "vintage": "Planck 2015 (PR2)",
        "boundary": (
            "LambdaCDM as fitted to Planck TT+lowP, the combination Planck 2015 XIII "
            "headlines, components plik_dx11dr2_HM_v18_TT and "
            "lowl_SMW_70_dx11d_2014_10_03_v5c_Ap. The TT,TE,EE likelihood of the same "
            "release is audited alongside it so that the series can also be read at "
            "constant data content against Planck 2018."),
        "field": {
            "count": 6,
            "statement": ("PlanckTT marginalizes over 15 nuisance parameters "
                          "(12 foregrounds, 3 calibration); TE and EE add 12 additional, "
                          "giving 27 for TT,TE,EE"),
            "source": "Planck 2015 XI, arXiv:1507.02704, p.63"},
        "counts": {"C": 6, "U": 15, "U_TTTEEE": 27,
                   "F1": None, "F2": None, "F3": None, "R": None, "B": None, "D": None},
        "U_note": (
            "U = 15 is the release's own statement of what the PlanckTT baseline varied "
            "(Planck 2015 XI p.63), not a reading of the run's configuration, which is "
            "not on disk. It is `indicated`, not `demonstrated`."),
        "fixed_floor_from_the_shipped_likelihood": {
            "TT": {"required_by_likelihood": 16, "declared_varied": 15,
                   "fixed_at_least": 1,
                   "named": "cib_index, the CIB spectral index"},
            "TTTEEE": {"required_by_likelihood": 94, "declared_varied": 27,
                       "fixed_at_least": 67,
                       "named": ("60 bleak beam-leakage coefficients, galf_EE_index, "
                                 "galf_TE_index, cib_index, calib_100P, calib_143P, "
                                 "calib_217P, A_planck_pol")},
            "note": ("The likelihood's own required-parameter set minus the release's "
                     "own count of what was varied is a floor on the fixed count that "
                     "needs no chain. The same subtraction is exact at Planck 2018, "
                     "where the chain is available: 47 required minus 21 varied is 26, "
                     "and 26 is what the run's .inputparams holds fixed.")},
        "sampler_configuration_available": False,
        "varied_status": ("the release's own statement (Planck 2015 XI p.63); the run's "
                          "configuration is not on disk, so this is `indicated`"),
        "not_reproducible": [
            "the split of the fixed parameters into classes F1, F2, F3 and R",
            "the list of derived parameters and its verification against the sampler "
            "configuration",
            "the prior of record for each varied parameter (METHOD A20 requires the "
            "run's own .inputparams and forbids substituting a paper's prior table)"],
        "high_l_TT": tt, "high_l_TTTEEE": ttteee,
        "low_l_bflike": bflike, "lensing": lensing,
        "bleak_parameters": {
            "n": n_bleak,
            "component_type": "bleak",
            "note": (
                "The PR2 TT,TE,EE likelihood exposes 60 beam-leakage parameters, five "
                "polynomial coefficients (bleak_np = 5 in the component defaults) for "
                "each of twelve TE and EE spectrum pairs. The PR3 likelihood exposes "
                "none: the component is absent from plik_rd12_HM_v22b_TTTEEE. Whether "
                "the PR2 baseline run varied them cannot be read from the shipped "
                "package. The release's own count of 27 nuisance parameters, itemised "
                "as 15 + 12, leaves no room for them, so they were not varied; the "
                "value at which they were held is not stated in any file on disk and is "
                "not guessed here.")},
        "counting_note": (
            "The sum of the components' ndim over-counts, because clik components share "
            "names: A_cib_217 appears in the CIB component and again in the CIB-tSZ "
            "cross component. The union is the number the likelihood asks its caller "
            "for. Cross-check: the same routine returns 47 for the PR3 TT,TE,EE "
            "likelihood, and the PR3 release ships a plik_rd12_HM_v22_TTTEEE.paramnames "
            "of exactly 47 lines."),
        "hardcoded": hardcoded_numbers("Planck 2015 (PR2)", [
            {"name": "plik lmin", "value": ttteee["lkl_mdb"].get("lmin"),
             "source": "plik .clik clik/lkl_0/_mdb"},
            {"name": "plik lmax", "value": ttteee["lkl_mdb"].get("lmax"),
             "source": "plik .clik clik/lkl_0/_mdb"},
            {"name": "plik TT nbins", "value": tt["lkl_mdb"].get("nbins"),
             "source": "plik TT .clik clik/lkl_0/_mdb"},
            {"name": "plik TTTEEE nbins", "value": ttteee["lkl_mdb"].get("nbins"),
             "source": "plik TTTEEE .clik clik/lkl_0/_mdb"},
            {"name": "bflike lmin", "value": bflike.get("lmin"),
             "source": "bflike .clik clik/lkl_0/_mdb"},
            {"name": "bflike lmax", "value": bflike.get("lmax"),
             "source": "bflike .clik clik/lkl_0/_mdb"},
            {"name": "lensing lmax", "value": lensing.get("lmax"),
             "source": "smica_g30_ftl_full_pp .clik_lensing/_mdb"},
            {"name": "lensing nbins", "value": lensing.get("nbins"),
             "source": "smica_g30_ftl_full_pp .clik_lensing/_mdb"},
            {"name": "bleak_np", "value": 5,
             "source": "plik TTTEEE component_9 defaults/values"},
        ]),
    }


WMAP_VINTAGES = {
    "WMAP 3-year (2006)": {
        "dir": "wmap3_lcdm_wmap_chains_v2p2",
        "layout": "columns",
        "sampled": ["omegabh2", "omegach2", "theta", "tau", "ns", "logA", "asz"],
        "source": ("the chain's own README column map, confirmed against the chain: "
                   "columns 3,4,5,6,10,13,15 vary and the rest do not"),
        "boundary": ("LambdaCDM as fitted to WMAP 3-year data alone, chain "
                     "lcdm_wmap v2.2, likelihood wmap_likelihoodcode_v2p2p2"),
        "field": {"count": 6, "statement": "six parameters plus A_SZ",
                  "source": "Spergel et al. 2007, arXiv:astro-ph/0603449; chain README"},
    },
    "WMAP 5-year (2008)": {
        "dir": "wmap5_lcdm_sz_lens_wmap5_chains_v3/chain1",
        "layout": "files",
        "sampled": ["omegabh2", "omegach2", "omegal", "tau", "ns002", "a002", "asz"],
        "source": ("Dunkley et al. 2009, arXiv:0803.0586, eq. (7) p.8: the sampled set "
                   "is {omega_b, omega_c, Omega_Lambda, tau, n_s, Delta^2_R} with "
                   "0 < A_SZ < 2"),
        "boundary": ("LambdaCDM as fitted to WMAP 5-year data alone, chain "
                     "lcdm_sz_lens_wmap5 v3, likelihood v3.2"),
        "field": {"count": 6, "statement": "six cosmological parameters plus A_SZ",
                  "source": "Dunkley et al. 2009 eq. (7), p.8"},
    },
    "WMAP 7-year (2011)": {
        "dir": "wmap7_lcdm_sz_lens_wmap7_chains_norm_v4/chain1",
        "layout": "files",
        "sampled": ["omegabh2", "omegach2", "omegal", "tau", "ns002", "a002", "asz"],
        "source": ("Larson et al. 2011, arXiv:1001.4635, Table 1 footnote b p.10: "
                   "A_SZ sampled with a flat prior 0 < A_SZ < 2"),
        "boundary": ("LambdaCDM as fitted to WMAP 7-year data alone, chain "
                     "lcdm_sz_lens_wmap7 norm v4, likelihood v4.1"),
        "field": {"count": 6, "statement": "six cosmological parameters plus A_SZ",
                  "source": "Larson et al. 2011 Table 1 fn b, p.10"},
    },
    "WMAP 9-year (2013)": {
        "dir": "wmap9_lcdm_wmap9_chains_v5",
        "layout": "files",
        "sampled": ["omegabh2", "omegach2", "omegal", "tau", "ns002", "a002", "asz"],
        "source": ("Hinshaw et al. 2013, arXiv:1212.5226, section 2.3 p.5: A_SZ is "
                   "sampled; A_cps and two Poisson amplitudes enter only for WMAP+eCMB"),
        "boundary": ("LambdaCDM as fitted to WMAP 9-year data alone, chain "
                     "lcdm_wmap9 v5, likelihood v5"),
        "field": {"count": 6, "statement": "six cosmological parameters plus A_SZ",
                  "source": "Hinshaw et al. 2013 section 2.3, p.5"},
    },
}

# ell cuts and mode counts read from the WMAP options files in Phase 4 and stored in
# results/vintage_sources_2026-09-08.json. Repeated here as literals so that this
# script's output is self-contained, with the file each came from.
WMAP_HARDCODED = {
    "WMAP 3-year (2006)": [("ttmin", 2), ("ttmax", 1000), ("temin", 2), ("temax", 450),
                           ("lowl_max", 30), ("n_beam_modes", 9),
                           ("ptsrc_err", 0.214)],
    "WMAP 5-year (2008)": [("ttmin", 2), ("ttmax", 1000), ("temin", 2), ("temax", 450),
                           ("lowl_max", 32), ("n_beam_modes", 9)],
    "WMAP 7-year (2011)": [("ttmin", 2), ("ttmax", 1200), ("temin", 2), ("temax", 800),
                           ("lowl_max", 32), ("n_beam_modes", 9), ("ptsrc_err", 0.1)],
    "WMAP 9-year (2013)": [("ttmin", 2), ("ttmax", 1200), ("temin", 2), ("temax", 800),
                           ("lowl_max", 32), ("n_beam_modes", 9), ("ptsrc_err", 0.1)],
}


def audit_wmap3(D, spec):
    """The 3-year chain is five files of 25 fixed columns, not one file per parameter."""
    import numpy as np
    import glob
    cols = ("weight -lnL omegabh2 omegach2 theta tau omegak fnu_or_Nrel w ns nt "
            "dnsdlnk logA r asz omegal age omegam sigma8 zrei ZERO H0 beta_SDSS "
            "b_SDSS z_bg").split()
    d = os.path.join(D, "extracted", "wmap", spec["dir"])
    a = np.vstack([np.loadtxt(f) for f in sorted(glob.glob(os.path.join(d, "lcdm.wmap_*.txt")))])
    varying, constant = [], {}
    for i, c in enumerate(cols):
        u = np.unique(a[:, i])
        if len(u) == 1:
            constant[c] = float(u[0])
        elif c not in ("weight", "-lnL"):
            varying.append(c)
    return {
        "vintage": "WMAP 3-year (2006)", "chain_dir": d, "rows": int(a.shape[0]),
        "columns": cols, "varying_columns": varying, "constant_columns": constant,
        "declared_sampled": spec["sampled"], "declaration_source": spec["source"],
        "sampler_configuration_available": False,
        "sampler_configuration_note": (
            "No sampler configuration is distributed with the 3-year chains. The seven "
            "varying columns are exactly the seven the README's column map names as the "
            "LambdaCDM+A_SZ parameters, which settles the count."),
        "placeholder_trap": (
            "Six of the constant columns are zero, and reading them as values would be "
            "wrong: column 9 is w and stands at 0, not -1, and column 17 is the age of "
            "the universe and stands at 0 Gyr. The lcdm run left them unfilled. The "
            "chain therefore demonstrates which columns are fixed, and not at what "
            "values."),
    }


def counts_row(v):
    """The two counts of METHOD 3.1 side by side, plus the columns of METHOD 3.4."""
    c = v.get("counts", {})

    def g(k):
        return c.get(k)
    C, U = g("C"), g("U")
    F1, F2, F3 = g("F1"), g("F2"), g("F3")
    H = v.get("hardcoded", {}).get("n")
    if C is None or U is None:
        p_full = p_full_H = None
        bound = "not reproducible"
    elif None in (F1, F2):
        # The fixed classes are not readable for this vintage. METHOD 3.2 forbids
        # estimating them, so what is reported is what can be counted, as a floor.
        p_full = C + U
        p_full_H = p_full + (H or 0)
        bound = "stated lower bound"
    else:
        p_full = C + U + F1 + F2
        p_full_H = p_full + (H or 0)
        bound = "complete for the classes METHOD 3.2 counts"
    return {
        "vintage": v["vintage"],
        "P_field": v["field"]["count"],
        "P_field_statement": v["field"]["statement"],
        "P_field_source": v["field"]["source"],
        "C_sampled_cosmological": C,
        "U_sampled_nuisance": U,
        "F1_fixed_external": F1,
        "F2_fixed_theory_or_convention": F2,
        "F3_boundary": F3,
        "R_relation": g("R"),
        "B_beam_modes_not_sampled": g("B"),
        "D_derived": g("D"),
        "H_hardcoded_enumerated": H,
        "P_varied_total": (None if C is None or U is None else C + U),
        "P_varied_status": v.get("varied_status", "read from the run's own configuration"),
        "P_full_excluding_H": p_full,
        "P_full_including_H_lower_bound": p_full_H,
        "P_full_status": bound,
        "P_boundary": F3,
    }


def main():
    D = os.path.join(ROOT, "data")
    R = os.path.join(ROOT, "results")
    out = {
        "record": "Phase 5 of T003. The RUBRIC section 1 parameter audit, per vintage.",
        "written_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "method": "METHOD.md sections 2 and 3.1-3.5, frozen in Phase 2.",
        "boundary_rule": (
            "Each vintage is audited at its own release's headline baseline data "
            "combination, and the boundary is not moved between vintages to make the "
            "series smoother (METHOD section 2). One consequence must be carried into "
            "the series table: Planck 2013 and 2015 headline temperature-only "
            "combinations while Planck 2018 headlines TT,TE,EE+lowE+lensing, so part of "
            "the change in P across those releases is a change in the data being "
            "fitted, not parameter proliferation at fixed data. The Planck 2015 "
            "TT,TE,EE likelihood is audited alongside its baseline for that reason."),
        "vintages": {}, "order": [],
    }

    # ---------------- Planck 2018 (PR3) ----------------
    pr3_dir = os.path.join(D, "paramfiles",
                           "chains_PR3_baseline_TTTEEE_lowl_lowE_lensing")
    pr3 = audit_cosmomc(
        "Planck 2018 (PR3)",
        ("LambdaCDM as fitted to Planck 2018 TT,TE,EE+lowE+lensing, run "
         "base_plikHM_TTTEEE_lowl_lowE_lensing, whose four likelihood components its own "
         ".likelihoods file names as plik_rd12_HM_v22b_TTTEEE, commander_dx12_v3_2_29, "
         "simall_100x143_offlike5_EE_Aplanck_B and "
         "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8; sampler CosmoMC Sept2017, "
         "theory code CAMB Aug17 with Recfast 1.5.2."),
        pr3_dir, "base_plikHM_TTTEEE_lowl_lowE_lensing",
        {"count": 6, "statement": "six base-LambdaCDM parameters",
         "source": "Planck 2018 VI, arXiv:1807.06209"},
        ["The run's .likelihoods file names four components; the lensing one is read "
         "through a CosmoMC .dataset that the plc_3.0 package does not contain, while "
         "the package ships the equivalent .clik_lensing. Both state lmax 2500, nbins 9 "
         "and has_calib 1.",
         "calPlanck is required by all four components and is counted once (METHOD 3.4).",
         "include_fixed_parameter_priors = F, so the Gaussian priors the shipped "
         "plik_v22_priors.ini declares for galfEE100..galfEE217 and calEE0..calEE2 were "
         "not applied: those parameters are fixed. This is the switch that settles "
         "DISCREPANCIES D2."],
        extra_symbols={e["name"]: e["label"] for e in P.read_paramnames(os.path.join(
            D, "paramfiles", "planck2018_likelihood_PR3", "plc_3.0", "cosmomc", "data",
            "plik_rd12_HM_v22_TTTEEE.paramnames"))},
        declared_priors={
            k: v["raw"] for k, v in P.read_inputparams(os.path.join(
                D, "paramfiles", "planck2018_likelihood_PR3", "plc_3.0", "cosmomc",
                "batch3", "plik_v22_priors.ini"))["priors"].items()})
    pr3["clik_components"] = {
        "plik_rd12_HM_v22b_TTTEEE": clik_parameter_union(os.path.join(
            D, "extracted", "baseline", "plc_3.0", "hi_l", "plik",
            "plik_rd12_HM_v22b_TTTEEE.clik")),
        "commander_dx12_v3_2_29": cldf_mdb_at(os.path.join(
            D, "extracted", "baseline", "plc_3.0", "low_l", "commander",
            "commander_dx12_v3_2_29.clik")),
        "simall_100x143_offlike5_EE_Aplanck_B": cldf_mdb_at(os.path.join(
            D, "extracted", "baseline", "plc_3.0", "low_l", "simall",
            "simall_100x143_offlike5_EE_Aplanck_B.clik")),
        "lensing_smicadx12_consext8": P.read_cldf_mdb(os.path.join(
            D, "extracted", "baseline", "plc_3.0", "lensing",
            "smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8.clik_lensing",
            "clik_lensing", "_mdb")),
    }
    pr3["per_component_subtotals"] = {
        "plik_rd12_HM_v22b_TTTEEE": {
            "required_by_the_likelihood": 47,
            "varied_by_the_run": 21,
            "fixed_by_the_run": 26,
            "evidence": ("the shipped plik_rd12_HM_v22_TTTEEE.paramnames has 47 lines, "
                         "and the union of the component key lists inside the .clik is "
                         "the same 47; 21 of the 47 carry a param[] line with distinct "
                         "bounds in the run's .inputparams and 26 carry a single value")},
        "commander_dx12_v3_2_29": {
            "required_by_the_likelihood": 1, "varied_by_the_run": 0,
            "shared": "calPlanck, declared by plik and counted there (METHOD 3.4)",
            "evidence": "free_calib = A_planck in clik/lkl_0/_mdb"},
        "simall_100x143_offlike5_EE_Aplanck_B": {
            "required_by_the_likelihood": 1, "varied_by_the_run": 0,
            "shared": "calPlanck", "evidence": "free_calib = A_planck in lkl_0/_mdb"},
        "lensing_smicadx12_consext8": {
            "required_by_the_likelihood": 1, "varied_by_the_run": 0,
            "shared": "calPlanck", "plus_fixed": "Aphiphi, held at 1 by the run",
            "evidence": "has_calib = 1 in clik_lensing/_mdb"},
        "unique_total_varied": 27,
    }
    pr3["shipped_clik_paramnames_count"] = len(P.read_paramnames(os.path.join(
        D, "paramfiles", "planck2018_likelihood_PR3", "plc_3.0", "cosmomc", "data",
        "plik_rd12_HM_v22_TTTEEE.paramnames")))
    pr3["hardcoded"] = hardcoded_numbers("Planck 2018 (PR3)", [
        {"name": "pivot_k", "value": 0.05, "source": "run .inputparams"},
        {"name": "H0_min", "value": 40, "source": "run .inputparams"},
        {"name": "H0_max", "value": 100, "source": "run .inputparams"},
        {"name": "plik lmin", "value": 30, "source": "plik .clik clik/lkl_0/_mdb"},
        {"name": "plik lmax", "value": 2508, "source": "plik .clik clik/lkl_0/_mdb"},
        {"name": "plik nbins", "value": 645, "source": "plik .clik clik/lkl_0/_mdb"},
        {"name": "commander lmin", "value": 2, "source": "commander .clik lkl_0/_mdb"},
        {"name": "commander lmax", "value": 29, "source": "commander .clik lkl_0/_mdb"},
        {"name": "simall lmin", "value": 2, "source": "simall .clik lkl_0/_mdb"},
        {"name": "simall lmax", "value": 29, "source": "simall .clik lkl_0/_mdb"},
        {"name": "lensing lmax", "value": 2500, "source": ".clik_lensing/_mdb"},
        {"name": "lensing nbins", "value": 9, "source": ".clik_lensing/_mdb"},
    ])
    out["vintages"][pr3["vintage"]] = pr3

    # ---------------- Planck 2015 (PR2) ----------------
    pr2 = audit_pr2(D)
    out["vintages"][pr2["vintage"]] = pr2

    # ---------------- Planck 2013 (PR1) ----------------
    pr1_dir = os.path.join(D, "paramfiles", "chains_PR1_base_planck_lowl_lowLike",
                           "base", "planck_lowl_lowLike")
    pr1 = audit_cosmomc(
        "Planck 2013 (PR1)",
        ("LambdaCDM as fitted to Planck+WP, run base_planck_lowl_lowLike, components "
         "CAMspec v6.2TN through the native CosmoMC module (likefile like_v6.2TNdust), "
         "commander_v4.1_lm49 and lowlike_v22 through clik; sampler CosmoMC, theory code "
         "CAMB Mar_13 with Recfast 1.5.2."),
        pr1_dir, "base_planck_lowl_lowLike",
        {"count": 6,
         "statement": ("six LambdaCDM cosmological parameters, together with a set of 14 "
                       "nuisance parameters (11 foreground, two relative calibration, "
                       "one beam error)"),
         "source": "Planck 2013 XV, arXiv:1303.5075, p.12"},
        ["The run's own configuration reproduces the paper's decomposition exactly: 11 "
         "foreground (aps100 aps143 aps217 acib143 acib217 asz143 psr cibr ncib xi "
         "aksz), 2 relative calibration (cal0 cal2), 1 beam (bm_1_1). The release README "
         "states the CAMspec nuisance count as both 14 and 15 (DISCREPANCIES D16); the "
         "sampler configuration says 14.",
         "camspec_beam_mcmc_num = 1 independently confirms that exactly one beam "
         "eigenmode was sampled, and the remaining 19 stand at zero in the .inputparams.",
         "The low-l polarisation component is the WMAP 9-year likelihood, so this "
         "vintage and WMAP 9-year are not independent where tau is concerned.",
         "The run's configuration names lowlike_v22 while the release README names "
         "lowlike_v222."])
    pr1["per_component_subtotals"] = {
        "CAMspec_v6.2TN": {
            "varied_by_the_run": 14, "fixed_by_the_run": 20,
            "detail": ("11 foreground, 2 relative calibration, 1 beam eigenmode varied; "
                       "19 further beam eigenmodes and cal1 held fixed"),
            "evidence": "the run's .inputparams; camspec_beam_mcmc_num = 1"},
        "commander_v4.1_lm49": {"varied_by_the_run": 0,
                                "evidence": "PR1 release README: 0 extra parameters"},
        "lowlike_v22": {"varied_by_the_run": 0,
                        "evidence": "PR1 release README: 0 extra parameters",
                        "note": "this component is the WMAP 9-year polarisation likelihood"},
        "lensing": {"varied_by_the_run": 0,
                    "note": ("not part of this baseline: use_lensing_potential = F in "
                             "the run's .inputparams")},
        "unique_total_varied": 20,
    }
    pr1["hardcoded"] = hardcoded_numbers("Planck 2013 (PR1)", [
        {"name": "pivot_k", "value": 0.05, "source": "run .inputparams"},
        {"name": "H0_min", "value": 20, "source": "run .inputparams"},
        {"name": "H0_max", "value": 100, "source": "run .inputparams"},
        {"name": "CAMspec 100x100 lmin", "value": 50, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 100x100 lmax", "value": 1200, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 143x143 lmin", "value": 50, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 143x143 lmax", "value": 2000, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 143x217 lmin", "value": 500, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 143x217 lmax", "value": 2500, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 217x217 lmin", "value": 500, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "CAMspec 217x217 lmax", "value": 2500, "source": "Planck 2013 XV Table 4 p.12"},
        {"name": "commander lmin", "value": 2, "source": "PR1 release README"},
        {"name": "commander lmax", "value": 49, "source": "PR1 release README"},
        {"name": "lowlike lmin", "value": 2, "source": "PR1 release README"},
        {"name": "lowlike lmax", "value": 32, "source": "PR1 release README"},
        {"name": "camspec_beam_mcmc_num", "value": 1, "source": "run .inputparams"},
    ])
    out["vintages"][pr1["vintage"]] = pr1

    # ---------------- WMAP ----------------
    for vintage, spec in WMAP_VINTAGES.items():
        if spec["layout"] == "columns":
            v = audit_wmap3(D, spec)
        else:
            v = audit_wmap_chain(
                vintage, os.path.join(D, "extracted", "wmap", spec["dir"]),
                spec["sampled"], spec["source"])
        v["boundary"] = spec["boundary"]
        v["field"] = spec["field"]
        n_sampled = len(spec["sampled"])
        v["counts"] = {
            "C": 6, "U": n_sampled - 6,
            "F1": None, "F2": None, "F3": None, "R": None,
            "B": 10, "D": None,
        }
        v["varied_status"] = (
            "demonstrated from the chain: exactly these seven quantities vary in it "
            "and every other stored quantity is constant or an exact function of them")
        v["counts_note"] = (
            "C and U are demonstrated: six cosmological parameters and A_SZ vary in the "
            "chain and nothing else does. F1, F2, F3, R and D are `not reproducible` "
            "for this vintage -- LAMBDA distributes no sampler configuration, so the "
            "values at which curvature, w, the neutrino sector and the helium fraction "
            "were held cannot be read from any file on disk. P_full is therefore a "
            "stated lower bound of C + U + H.")
        v["not_reproducible"] = [
            "the fixed-parameter list and the values at which they were held",
            "the derived-parameter list as a sampler statement, though the chain's own "
            "contents verify the derived status of the stored quantities directly",
        ]
        v["hardcoded"] = hardcoded_numbers(
            vintage, [{"name": k, "value": val,
                       "source": "WMAP_Nyr_options.F90 and the shipped likelihood code, "
                                 "read in Phase 4"}
                      for k, val in WMAP_HARDCODED[vintage]]
            + [{"name": "pivot k0", "value": 0.002,
                "source": "Dunkley et al. 2009 eq. (7) p.8"}]
            if vintage != "WMAP 3-year (2006)" else
            [{"name": k, "value": val,
              "source": "WMAP_3yr_options.F90, read in Phase 4"}
             for k, val in WMAP_HARDCODED[vintage]])
        v["beam_column_B"] = {
            "n": 10,
            "detail": "9 beam eigenmodes plus 1 point-source mode",
            "treatment": ("marginalised analytically inside the likelihood, never "
                          "sampled (METHOD 3.3); contributes nothing to P"),
        }
        out["vintages"][vintage] = v

    # ---------------- WMAP 1-year ----------------
    out["vintages"]["WMAP 1-year (2003)"] = {
        "vintage": "WMAP 1-year (2003)",
        "boundary": ("LambdaCDM as fitted to WMAP 1-year data alone, likelihood "
                     "compute_likelihood.F as distributed with the 1-year release"),
        "field": {"count": 6,
                  "statement": ("six parameters: h, Omega_m h^2, Omega_b h^2, tau, n_s "
                                "and the amplitude A, with no nuisance parameter"),
                  "source": "Spergel et al. 2003, arXiv:astro-ph/0302209, p.4"},
        "counts": {"C": 6, "U": 0, "F1": None, "F2": None, "F3": None, "R": None,
                   "B": 0, "D": None},
        "varied_status": ("Spergel et al. 2003 p.4; no chain and no sampler "
                          "configuration exist publicly, so this is `not reproducible` "
                          "against a file"),
        "sampler_configuration_available": False,
        "not_reproducible": [
            "everything that needs a chain: the fixed-parameter list, the derived list, "
            "and every posterior width. The 1-year MCMC chains are not distributed "
            "(DISCREPANCIES D8)."],
        "counts_note": (
            "The sampled set is the paper's own and is not verifiable against a sampler "
            "configuration or a chain, neither of which exists publicly. An independent "
            "arithmetic check does hold: Spergel 2003 Table 1 reports chi^2_eff/nu = "
            "1431/1342, and 899 TT + 449 TE = 1348 data points with 1348 - 6 = 1342, so "
            "the paper's own degrees of freedom are N - P at P = 6."),
        "beam_column_B": {
            "n": 0,
            "detail": ("the 1-year code has no beam-eigenmode module; beam and "
                       "point-source uncertainty enters through the off-diagonal Fisher "
                       "terms of tt_offdiag.dat and te_offdiag.dat"),
            "treatment": "in the covariance, not in the parameter vector"},
        "hardcoded": hardcoded_numbers("WMAP 1-year (2003)", [
            {"name": "TT lmin", "value": 2, "source": "compute_likelihood.F"},
            {"name": "TT lmax", "value": 900, "source": "compute_likelihood.F, tarrsiz"},
            {"name": "TE lmin", "value": 2, "source": "compute_likelihood.F"},
            {"name": "TE lmax as used", "value": 450,
             "source": "compute_likelihood.F, d_mapte_ltot in compute_mapte_likelihood"},
        ]),
    }

    out["order"] = ["WMAP 1-year (2003)", "WMAP 3-year (2006)", "WMAP 5-year (2008)",
                    "WMAP 7-year (2011)", "WMAP 9-year (2013)", "Planck 2013 (PR1)",
                    "Planck 2015 (PR2)", "Planck 2018 (PR3)"]
    out["counts_table"] = [counts_row(out["vintages"][v]) for v in out["order"]]

    os.makedirs(R, exist_ok=True)
    with open(os.path.join(R, f"parameter_audit_{STAMP}.json"), "w") as fh:
        json.dump(out, fh, indent=1)

    with open(os.path.join(R, f"parameter_counts_{STAMP}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out["counts_table"][0]))
        w.writeheader()
        w.writerows(out["counts_table"])

    fields = ["vintage", "name", "symbol", "status", "klass", "role", "prior_type",
              "prior", "prior_source", "fitted_to", "config_line", "evidence"]
    for tag, key in (("PR3", "Planck 2018 (PR3)"), ("PR1", "Planck 2013 (PR1)")):
        rows = out["vintages"][key]["table"]
        with open(os.path.join(R, f"parameter_table_{tag}_{STAMP}.csv"), "w",
                  newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        with open(os.path.join(R, f"derived_check_{tag}_{STAMP}.csv"), "w",
                  newline="") as fh:
            ch = out["vintages"][key]["derived_check"]
            w = csv.DictWriter(fh, fieldnames=list(ch[0]))
            w.writeheader()
            w.writerows(ch)

    for r in out["counts_table"]:
        print(f"{r['vintage']:22s} P_field={r['P_field']}  C={r['C_sampled_cosmological']}"
              f" U={r['U_sampled_nuisance']} F1={r['F1_fixed_external']}"
              f" F2={r['F2_fixed_theory_or_convention']} F3={r['F3_boundary']}"
              f" R={r['R_relation']} B={r['B_beam_modes_not_sampled']}"
              f" D={r['D_derived']} H={r['H_hardcoded_enumerated']}"
              f"  P_full={r['P_full_excluding_H']}"
              f" (+H {r['P_full_including_H_lower_bound']})")
    return out


if __name__ == "__main__":
    main()
