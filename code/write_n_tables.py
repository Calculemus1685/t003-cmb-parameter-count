#!/usr/bin/env python
"""Phase 7: render results/n_counts_2026-09-09.json for a reader. Formats only; computes
nothing. Usage: python code/write_n_tables.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "results", "n_counts_2026-09-09.json")
OUT = os.path.join(ROOT, "results", "N_TABLES.md")
ORDER = ["TT", "TE", "EE", "BB", "phiphi"]


def rng(d):
    return "; ".join("%s %d-%d" % (s, d[s]["lmin"], d[s]["lmax"])
                     for s in ORDER if s in d)


def main():
    r = json.load(open(SRC))
    L = []
    w = L.append
    w("# T003 — N, the number of independent observations\n")
    w("Rendered by `code/write_n_tables.py` from `results/n_counts_%s.json`. Every "
      "number here comes from that file.\n" % "2026-09-09")

    w("## The four conventions\n")
    for k in ("N1", "N2", "N3", "N4"):
        w("- **%s** — %s" % (k, r["conventions"][k]))
    w("")

    w("## Per component, with the multipole ranges actually used\n")
    w("| release | component | multipole ranges used | N1 | N2 | N3 (f_sky=1) | N4 |")
    w("|---|---|---|---|---|---|---|")
    for vin, e in r["planck"].items():
        for cname, c in e["components"].items():
            w("| %s | `%s` | %s | %d | %d | %.0f | %s |"
              % (vin, cname, rng(c.get("ell_range_per_spectrum", {})),
                 c["N1"], c["N2"], c["N3_fsky1"],
                 "—" if c.get("N4") is None else "%.1f" % c["N4"]))
        t = e["totals"]
        w("| **%s** | **total** | | **%d** | **%d** | **%.0f** | %s |"
          % (vin, t["N1"], t["N2"], t["N3_fsky1"],
             "%.1f (covers N1 = %d)" % (t["N4_partial"], t["N1_of_components_with_N4"])
             if t["N1_of_components_with_N4"] else "—"))
    for vin, e in r["wmap"].items():
        w("| %s | one coadded likelihood | %s | %d | %d | %.0f | — |"
          % (vin, rng(e["ell_range_per_spectrum"]), e["N1"], e["N2"], e["N3_fsky1"]))
    w("")
    w("N4 is blank where no shipped file carries a bandpower covariance. For WMAP that "
      "is structural rather than an omission: the MASTER Fisher matrix is rebuilt from "
      "the model spectrum at every likelihood call, so there is no covariance on disk "
      "to reduce.\n")

    w("## Planck 2018 high-ell: the multipole cut of every cross-spectrum\n")
    plik = r["planck"]["Planck 2018 (PR3)"]["components"]["plik_rd12_HM_v22b_TTTEEE"]
    w("Read out of `criterion_gauss_mask` and `bin_lmin`/`bin_lmax` in the likelihood "
      "file itself, not from the paper.\n")
    w("| spectrum and channel pair | l_min | l_max | bandpowers |")
    w("|---|---|---|---|")
    for k, v in plik["ell_range_per_cross_spectrum"].items():
        w("| %s | %d | %d | %d |" % (k, v["lmin"], v["lmax"], v["bandpowers"]))
    w("| **total** | | | **%d** |" % plik["N1"])
    w("")
    w("The channel names are the likelihood's own: %s. `nbins` in the file's header is "
      "%d, which is the binning operator applied to each of the three spectra and not "
      "the length of the data vector; the data vector is %d long because the mask keeps "
      "only some channel pairs in some bins.\n"
      % (", ".join("`%s`" % n for n in plik["channels"]),
         plik["n_bins_stored_nbins"], plik["N1"]))

    w("## Checks against numbers the releases published\n")
    for c in r["published_cross_checks"]:
        w("**%s**" % c["claim"])
        w("")
        w("- computed here: `%s`" % json.dumps(c["computed"])[:400])
        w("- published: `%s`" % json.dumps(c["published"])[:400])
        w("- source: %s" % c["source"])
        w("- verdict: **%s**" % c["verdict"])
        w("")

    w("## Robustness under the alternative conventions\n")
    for name, blk in r["robustness"].items():
        w("### %s\n" % name)
        for k, v in blk.items():
            if k in ("question", "conclusion"):
                continue
            w("- %s: %s" % (k, json.dumps(v) if isinstance(v, dict) else v))
        w("")
        w("%s" % blk.get("question", ""))
        w("")
        w("**%s**\n" % blk.get("conclusion", blk.get("effect on the 2015 total N1", "")))

    open(OUT, "w").write("\n".join(L) + "\n")
    print("written:", os.path.relpath(OUT, ROOT), "(%d lines)" % (len(L) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
