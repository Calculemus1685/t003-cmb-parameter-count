#!/usr/bin/env python3
"""Store, verbatim, the parameter and prior files shipped inside the archives.

Nothing here is parsed, counted, filtered or reformatted. The point is only that
the files the later phases will count from are on disk under their own names, with
a SHA-256 each, so that a rerun can prove it read the same bytes the archive held.

Two kinds of file are collected:

  *.paramnames, *.ranges   the sampler's own statement of what it varied and over
                           what interval;
  *.ini, *priors*.txt      the shipped prior specification (CosmoMC include files
                           and the plik recommended-prior table);
  _mdb                     clik's own metadata index. A `.clik` file is not a file
                           but a directory in clik's `cldf` format, and `_mdb` is
                           the key/value header inside it. It carries lmin, lmax,
                           the number of spectrum components and the name of the
                           calibration parameter, i.e. facts a later phase needs
                           and that no .paramnames file states.

Usage:
    extract_paramfiles.py <source-root> <label> <profile>   # profile: clik | chains
"""
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
STORE = PROJ / "data" / "paramfiles"

# Two profiles, because the two archives hold different things and one pattern
# set would do the wrong thing in the other tree. In particular `*.txt` is a
# prior table inside the clik package and a 10 MB Markov chain inside the chains
# package; it is collected in the first and must not be in the second.
PROFILES = {
    # Phase 4 widened the clik profile. The PR2 package ships no `cosmomc/`
    # directory and therefore no `.paramnames` at all: the only statement inside
    # it of what the likelihood varies is the null-separated `names`,
    # `rename_from`, `rename_to` and `dnames` files of each foreground component.
    # Without them the PR2 vintage would have no primary parameter record.
    "clik": ("*.paramnames", "*.ranges", "*.ini", "*.txt", "*.md", "_mdb",
             "check_param", "lmax", "has_cl", "hascl",
             "names", "rename_from", "rename_to", "dnames", "keys", "default"),
    "chains": ("*.paramnames", "*.ranges", "*.inputparams", "*.properties.ini",
               "*.likelihoods", "*.converge_stat", "*.minimum", "*.margestats",
               "*.likestats", "*.converge", "*.covmat"),
    # Phase 4. WMAP ships neither .paramnames nor .ranges. What states the multipole
    # ranges and the marginalisation switches is the Fortran: WMAP_<n>yr_options.F90
    # for the cuts, the beam/point-source module for the mode count and the hard-coded
    # point-source error. What states which dataset a chain used is logfile.txt (5-year
    # and 7-year) or description.txt (9-year); the 3-year chains carry their column map
    # in a README.txt instead. None of those match any pattern above.
    "wmap": ("*options.F90", "*beam_ptsrc*.f90", "*beam_and_ptsrc*.f90",
             "compute_likelihood.F", "compute_likelihood.fh",
             "README.txt", "readme.txt", "README", "CHANGES",
             "logfile.txt", "description.txt"),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(root: Path, label: str, profile: str) -> list:
    out = STORE / label
    # Created up front rather than as a side effect of the first match: a profile that
    # matches nothing is a legitimate answer about an archive, and the manifest saying
    # so is worth more than a traceback. The PR1 likelihood tree has neither a
    # .paramnames nor an _mdb anywhere in it.
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for pat in PROFILES[profile]:
        for src in sorted(root.rglob(pat)):
            if not src.is_file() or src.name.startswith("._"):
                continue  # AppleDouble resource forks travelled with the tarball
            rel = src.relative_to(root)
            dst = out / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            manifest.append({
                "stored_as": str(dst.relative_to(PROJ)),
                "source_path_in_archive": str(rel),
                "bytes": src.stat().st_size,
                "sha256": sha256(src),
            })
    (out / "MANIFEST.json").write_text(json.dumps({
        "label": label,
        "source_root": str(root),
        "collected_utc": datetime.now(timezone.utc).isoformat(),
        "profile": profile,
        "patterns": list(PROFILES[profile]),
        "n_files": len(manifest),
        "files": manifest,
    }, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    m = collect(Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3])
    print(f"{len(m)} files stored under {STORE / sys.argv[2]}")
    for e in m:
        print(f"  {e['bytes']:>9}  {e['sha256'][:12]}  {e['source_path_in_archive']}")
