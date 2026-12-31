#!/usr/bin/env python
"""Phase 7: the series over time -- P under both counts, N, and the multipole range, one
row per release by year. Brief section 6.5: "This table is the paper."

Reads and joins, computing nothing new:
  results/parameter_counts_2026-09-08.csv   Phase 5, P under both counts
  results/n_counts_2026-09-09.json          Phase 7, N under four conventions

Three columns sit beside P and N because without them the table misleads. The data
combination differs between releases and P and N are both properties of a combination,
not of a mission. The status of P_full says whether the release distributed enough to
count it or only enough to bound it below. And the multipole range says what the two
numbers are about.

Output: results/series_2026-09-09.csv, results/SERIES.md
Usage:  python code/build_series.py
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P_CSV = os.path.join(ROOT, "results", "parameter_counts_2026-09-08.csv")
N_JSON = os.path.join(ROOT, "results", "n_counts_2026-09-09.json")
OUT_CSV = os.path.join(ROOT, "results", "series_2026-09-09.csv")
OUT_MD = os.path.join(ROOT, "results", "SERIES.md")

# vintage in parameter_counts_2026-09-08.csv -> key in n_counts_2026-09-09.json
JOIN = [
    ("WMAP 1-year (2003)", 2003, "wmap", "WMAP 1-year (2003)",
     "WMAP TT+TE, 1-year"),
    ("WMAP 3-year (2006)", 2006, "wmap", "WMAP 3-year (2006)",
     "WMAP TT+TE+low-l pol, 3-year"),
    ("WMAP 5-year (2008)", 2008, "wmap", "WMAP 5-year (2008)",
     "WMAP TT+TE+low-l pol, 5-year"),
    ("WMAP 7-year (2011)", 2011, "wmap", "WMAP 7-year (2011)",
     "WMAP TT+TE+low-l pol, 7-year"),
    ("WMAP 9-year (2013)", 2013, "wmap", "WMAP 9-year (2013)",
     "WMAP TT+TE+low-l pol, 9-year"),
    ("Planck 2013 (PR1)", 2013, "planck", "Planck 2013 (PR1)",
     "Planck+WP (CAMspec + commander + lowlike)"),
    ("Planck 2015 (PR2)", 2015, "planck", "Planck 2015 (PR2)",
     "PlanckTT+lowTEB (plik TT + bflike)"),
    ("Planck 2018 (PR3)", 2018, "planck", "Planck 2018 (PR3)",
     "TT,TE,EE+lowE+lensing (plik TTTEEE + commander + simall + lensing)"),
]

ORDER = ["TT", "TE", "EE", "BB", "phiphi"]


def ell_string(entry):
    r = entry.get("ell_range_per_spectrum")
    if r is None:
        r = {}
        for c in entry["components"].values():
            for s, v in c.get("ell_range_per_spectrum", {}).items():
                if s in r:
                    r[s] = {"lmin": min(r[s]["lmin"], v["lmin"]),
                            "lmax": max(r[s]["lmax"], v["lmax"])}
                else:
                    r[s] = dict(v)
    return "; ".join("%s %d-%d" % (s, r[s]["lmin"], r[s]["lmax"])
                     for s in ORDER if s in r)


def main():
    pc = {row["vintage"]: row for row in csv.DictReader(open(P_CSV))}
    nc = json.load(open(N_JSON))

    rows = []
    for vintage, year, group, nkey, combo in JOIN:
        p = pc[vintage]
        n = nc[group][nkey]
        tot = n["totals"] if group == "planck" else n
        pf = int(p["P_field"])
        pvar = int(p["P_varied_total"])
        pfull = int(p["P_full_excluding_H"])
        pfullH = int(p["P_full_including_H_lower_bound"])
        rows.append({
            "year": year,
            "release": vintage,
            "data combination": combo,
            "P_field": pf,
            "P_varied (sampled)": pvar,
            "P_full (RUBRIC 1.2)": pfull,
            "P_full incl. hard-coded (lower bound)": pfullH,
            "P_full status": p["P_full_status"],
            "N1": tot["N1"],
            "N2": tot["N2"],
            "N1_unbinned": tot.get("N1_unbinned_per_cross_spectrum", tot["N1"]),
            "N3 (f_sky=1, upper bound)": "%.0f" % tot["N3_fsky1"],
            "N4 (covariance-aware)": (
                "%.0f" % tot["N4_partial"] if group == "planck"
                and tot.get("N1_of_components_with_N4") else "not reproducible"),
            "N4 covers N1 of": (tot.get("N1_of_components_with_N4", 0)
                                if group == "planck" else 0),
            "multipole ranges used": ell_string(n),
            "N1/P_field": "%.0f" % (tot["N1"] / pf),
            "N1/P_full": "%.0f" % (tot["N1"] / pfull),
            "N1_unbinned/P_full": "%.0f" % (
                tot.get("N1_unbinned_per_cross_spectrum", tot["N1"]) / pfull),
            "N2/P_full": "%.1f" % (tot["N2"] / pfull),
            "N3/P_full": "%.3g" % (tot["N3_fsky1"] / pfull),
            "orders of magnitude spanned by N/P_full": "%.1f" % (
                __import__("math").log10(tot["N3_fsky1"] / pfull)
                - __import__("math").log10(tot["N2"] / pfull)),
            "N label": n.get("label", ""),
        })

    fields = list(rows[0].keys())
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    with open(OUT_MD, "w") as fh:
        fh.write("# T003 — the series over time\n\n")
        fh.write("Generated by `code/build_series.py` from "
                 "`results/parameter_counts_2026-09-08.csv` (Phase 5) and "
                 "`results/n_counts_2026-09-09.json` (Phase 7). Nothing here is "
                 "computed in this file.\n\n")
        fh.write("P_field is what the release itself says it fits. P_varied is what its "
                 "sampler actually varied. P_full is the RUBRIC 1.2 count: everything "
                 "varied, plus everything held fixed at a value taken from elsewhere. "
                 "The last P column adds the hard-coded numbers that could be "
                 "enumerated, and is a lower bound because a number no shipped file "
                 "exposes cannot be counted.\n\n")
        fh.write("**Two rows are not comparable to the others without their status.** "
                 "WMAP distributes no sampler configuration and Planck 2015's chains "
                 "were not retrievable, so those P_full entries are floors, not "
                 "counts.\n\n")
        head = ["year", "release", "data combination", "P_field", "P_varied (sampled)",
                "P_full (RUBRIC 1.2)", "P_full status", "N1", "N2",
                "multipole ranges used", "N label"]
        fh.write("| " + " | ".join(head) + " |\n")
        fh.write("|" + "---|" * len(head) + "\n")
        for r in rows:
            fh.write("| " + " | ".join(str(r[h]) for h in head) + " |\n")
        fh.write("\n## N under the four conventions, and the ratios\n\n")
        head2 = ["year", "release", "N1", "N2", "N1_unbinned",
                 "N3 (f_sky=1, upper bound)", "N4 (covariance-aware)",
                 "N4 covers N1 of", "N1/P_field", "N1/P_full",
                 "N1_unbinned/P_full", "N2/P_full", "N3/P_full",
                 "orders of magnitude spanned by N/P_full"]
        fh.write("| " + " | ".join(head2) + " |\n")
        fh.write("|" + "---|" * len(head2) + "\n")
        for r in rows:
            fh.write("| " + " | ".join(str(r[h]) for h in head2) + " |\n")
        first, last = rows[0], rows[-1]
        fh.write("\n## Growth across the series, %d to %d\n\n"
                 % (first["year"], last["year"]))
        fh.write("| quantity | %s | %s | factor |\n|---|---|---|---|\n"
                 % (first["release"], last["release"]))
        for label, key in (("P_field", "P_field"),
                           ("P_varied (sampled)", "P_varied (sampled)"),
                           ("P_full (RUBRIC 1.2)", "P_full (RUBRIC 1.2)"),
                           ("N1 as each release distributes it", "N1"),
                           ("N1 at multipole resolution (like for like)",
                            "N1_unbinned"),
                           ("N3 (f_sky = 1)", "N3 (f_sky=1, upper bound)")):
            a, b = float(first[key]), float(last[key])
            fh.write("| %s | %g | %g | x%.1f |\n" % (label, a, b, b / a))
        fh.write("\nThe two N rows answer the same question differently and the "
                 "difference is the whole of the caution this table needs. WMAP counts "
                 "one number per multipole; Planck 2013 counts one number per multipole "
                 "per frequency cross-spectrum; Planck 2015 and 2018 bin theirs into "
                 "bandpowers before the likelihood sees them. Read down the N1 column as "
                 "each release distributes it and N appears to fall after 2013. Read "
                 "down the N1 column at multipole resolution, which is what every "
                 "release before 2015 used anyway, and it does not. The second is the "
                 "series; the first is a comparison of binning choices.\n")
        fh.write("\nN4 is computed only over the components whose bandpower covariance "
                 "is in a shipped file; the column beside it says how much of N1 that "
                 "is. For WMAP no such file exists, because the MASTER Fisher matrix is "
                 "rebuilt from the model spectrum at every likelihood call.\n")

    w = max(len(r["release"]) for r in rows)
    print("%-*s %5s %5s %6s %8s %8s %10s" % (w, "release", "P_fld", "P_var", "P_full",
                                             "N1", "N2", "N1/P_full"))
    for r in rows:
        print("%-*s %5d %5d %6d %8d %8d %10s"
              % (w, r["release"], r["P_field"], r["P_varied (sampled)"],
                 r["P_full (RUBRIC 1.2)"], r["N1"], r["N2"], r["N1/P_full"]))
    print("\nwritten: %s\n         %s" % (os.path.relpath(OUT_CSV, ROOT),
                                          os.path.relpath(OUT_MD, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
