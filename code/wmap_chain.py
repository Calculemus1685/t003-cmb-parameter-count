#!/usr/bin/env python3
"""Read a LAMBDA WMAP Markov chain and say which dataset it came from.

WMAP chains are not in CosmoMC format and nothing that reads a Planck chain will
read one. From the 5-year release on, a chain is a *directory per chain*, holding
one small text file per parameter, each with two columns: a 1-based sample index
and the value. `weight` is one of those files. There is no `.paramnames`, no
`.ranges` and no `.inputparams`; the file names are the parameter names.

Two things in that format will bite whoever writes the next script:

  * `H0` is comma-separated and written in a different float format from every
    other file in the same directory (`  1,  73.210276860893913` against
    ` 1 2.308278e-02 `). A whitespace split works for 35 files out of 36 and
    fails on the 36th. This reader replaces commas before splitting.
  * `logfile.txt` is the only record of which likelihood the chain used, and its
    line 2 names the CosmoMC `Likes/*.ini` include. That line, not the file name
    and not the page that links it, is what says whether a chain is WMAP-alone.
    LAMBDA's own WMAP5 page links a WMAP5+supernova chain (DISCREPANCIES D10).

The 3-year (DR2) release uses an older, entirely different layout: five
whitespace-separated `lcdm.<dataset>_<n>.txt` files with fixed columns described
in the README that travels with them. This reader does not handle those; it
reports them as such.

Usage:
    wmap_chain.py <chain-directory> [<parameter> ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

# The WMAP-alone baseline of each release, for the identity check.
DEFAULT_PARAMS = ["omegabh2", "omegach2", "omegal", "tau", "ns002", "asz",
                  "H0", "sigma8"]


def read_column(path: Path) -> np.ndarray:
    """Second column of a WMAP chain file, comma or whitespace separated."""
    vals = []
    with path.open() as fh:
        for line in fh:
            parts = line.replace(",", " ").split()
            if len(parts) >= 2:
                vals.append(float(parts[1]))
    return np.asarray(vals)


def likelihood_include(chain_dir: Path) -> str | None:
    """Line 2 of logfile.txt: the CosmoMC likelihood include this run used."""
    log = chain_dir / "logfile.txt"
    if not log.exists():
        return None
    lines = log.read_text().splitlines()
    if len(lines) < 2:
        return None
    return lines[1].strip()


def summarise(chain_dir: Path, params: list[str]) -> dict:
    weight = read_column(chain_dir / "weight")
    out = {
        "chain_dir": str(chain_dir),
        "likelihood_include": likelihood_include(chain_dir),
        "rows": int(len(weight)),
        "sum_weight": float(weight.sum()),
        "parameters_present": sorted(p.name for p in chain_dir.iterdir()
                                     if p.is_file() and p.suffix == ""),
        "statistics": {},
    }
    for name in params:
        path = chain_dir / name
        if not path.exists():
            out["statistics"][name] = None
            continue
        x = read_column(path)
        if len(x) != len(weight):
            raise SystemExit(f"{name}: {len(x)} rows against {len(weight)} weights")
        mean = float(np.average(x, weights=weight))
        sd = float(np.sqrt(np.average((x - mean) ** 2, weights=weight)))
        out["statistics"][name] = {
            "weighted_mean": mean, "weighted_sd": sd,
            "min": float(x.min()), "max": float(x.max()),
        }
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    d = Path(sys.argv[1])
    if not (d / "weight").exists():
        raise SystemExit(f"{d} has no 'weight' file. A 3-year (DR2) chain has the "
                         f"older single-file layout and this reader does not read it.")
    print(json.dumps(summarise(d, sys.argv[2:] or DEFAULT_PARAMS), indent=2))
