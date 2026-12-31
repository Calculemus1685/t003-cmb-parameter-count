"""Readers for the parameter-carrying files of the CosmoMC and clik distributions.

Phase 5. Three formats are handled, and none of them can be read with the same rule:

  * CosmoMC `.inputparams` / `.ini` -- `param[name] = ...` lines. The number of values
    on the right-hand side is NOT a reliable indicator of whether the parameter was
    sampled; see `param_line_is_sampled` for what is.
  * CosmoMC `.ranges` -- name, lower, upper. Written by GetDist and containing rows for
    derived parameters as well, so distinct bounds do not imply sampling.
  * clik `cldf` directory trees -- a directory per key, each holding a small text file.
    Strings are null-padded to a fixed width.
"""

import os
import re

PARAM_RE = re.compile(r"^\s*param\[([^\]]+)\]\s*=\s*(.*?)\s*$")
PRIOR_RE = re.compile(r"^\s*prior\[([^\]]+)\]\s*=\s*(.*?)\s*$")
LINCOMB_RE = re.compile(r"^\s*linear_combination\[([^\]]+)\]\s*=\s*(.*?)\s*$")
LINCOMBW_RE = re.compile(r"^\s*linear_combination_weights\[([^\]]+)\]\s*=\s*(.*?)\s*$")
SETTING_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")


def param_line_is_sampled(values):
    """Decide from a `param[x] = ...` right-hand side whether x was varied.

    CosmoMC's form is `centre min max start_width propose_width`. Two distributions in
    this task write fixed parameters differently:

      PR3 (Sept2017):  `param[omegak] = 0`             -- one value
      PR1 (Mar 2013):  `param[omegak] = 0 0 0 0 0`     -- five values, min == max

    So "five values means sampled" (ASSUMPTIONS A4, written from the PR3 files alone) is
    false for PR1 and would report every fixed parameter of that release as varied. The
    signature that holds for both is: sampled if and only if a lower and an upper bound
    are present and differ.
    """
    if len(values) < 3:
        return False
    return values[1] < values[2]


def _floats(text):
    out = []
    for tok in text.replace(",", " ").split():
        try:
            out.append(float(tok))
        except ValueError:
            return None
    return out


def read_inputparams(path):
    """Parse a CosmoMC `.inputparams` or `.ini`. Returns params, priors, settings."""
    params, priors, lincomb, lincomb_w, settings = {}, {}, {}, {}, {}
    with open(path, "r", errors="replace") as fh:
        for raw in fh:
            line = raw.split("#")[0].rstrip("\n")
            if not line.strip():
                continue
            m = PARAM_RE.match(line)
            if m:
                vals = _floats(m.group(2))
                params[m.group(1)] = {
                    "raw": m.group(2),
                    "values": vals,
                    "sampled": param_line_is_sampled(vals) if vals else False,
                }
                continue
            m = PRIOR_RE.match(line)
            if m:
                vals = _floats(m.group(2))
                priors[m.group(1)] = {"raw": m.group(2), "values": vals}
                continue
            m = LINCOMB_RE.match(line)
            if m:
                lincomb[m.group(1)] = m.group(2).split()
                continue
            m = LINCOMBW_RE.match(line)
            if m:
                lincomb_w[m.group(1)] = _floats(m.group(2))
                continue
            m = SETTING_RE.match(line)
            if m:
                settings[m.group(1)] = m.group(2)
    for name, terms in lincomb.items():
        priors.setdefault(name, {}).update(
            {"linear_combination": terms, "weights": lincomb_w.get(name)}
        )
    return {
        "params": params,
        "priors": priors,
        "settings": settings,
        "linear_combinations": {k: {"terms": v, "weights": lincomb_w.get(k)}
                                for k, v in lincomb.items()},
    }


def read_ranges(path):
    """Parse a CosmoMC `.ranges`. `N` in a bound field means unbounded."""
    out = {}
    with open(path, "r", errors="replace") as fh:
        for raw in fh:
            parts = raw.split()
            if len(parts) < 3:
                continue
            name = parts[0]

            def num(tok):
                if tok.upper() == "N":
                    return None
                try:
                    return float(tok)
                except ValueError:
                    return None
            lo, hi = num(parts[1]), num(parts[2])
            out[name] = {
                "lower": lo,
                "upper": hi,
                "distinct_bounds": not (lo is not None and hi is not None and lo == hi),
            }
    return out


def read_paramnames(path):
    """Parse a `.paramnames`. Trailing `*` on the name marks a derived parameter."""
    out = []
    with open(path, "r", errors="replace") as fh:
        for raw in fh:
            line = raw.split("#")[0].strip()
            if not line:
                continue
            parts = line.split(None, 1)
            name = parts[0]
            derived = name.endswith("*")
            out.append({
                "name": name.rstrip("*"),
                "label": parts[1].strip() if len(parts) > 1 else "",
                "starred_derived": derived,
            })
    return out


def read_cldf_strings(path):
    """Read a clik cldf string vector: entries null-padded to a fixed width."""
    with open(path, "rb") as fh:
        blob = fh.read()
    out = []
    for chunk in blob.split(b"\0"):
        s = chunk.decode("ascii", errors="replace").strip()
        if s:
            out.append(s)
    return out


def read_cldf_mdb(path):
    """Read a clik cldf `_mdb`: lines of `key type value`."""
    out = {}
    with open(path, "rb") as fh:
        blob = fh.read()
    text = blob.replace(b"\0", b"\n").decode("ascii", errors="replace")
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        key, typ, val = parts[0], parts[1], " ".join(parts[2:])
        if typ == "int":
            try:
                val = int(val)
            except ValueError:
                pass
        elif typ == "float":
            try:
                val = float(val)
            except ValueError:
                pass
        out[key] = val
    return out


def walk_cldf(root):
    """Summarise a clik/cldf likelihood tree: top-level keys and per-component keys."""
    summary = {"root": root, "mdb": {}, "components": {}}
    for base, dirs, files in os.walk(root):
        if "_mdb" not in files:
            continue
        rel = os.path.relpath(base, root)
        mdb = read_cldf_mdb(os.path.join(base, "_mdb"))
        entry = {"mdb": mdb}
        for extra in ("names", "keys", "dnames", "rename_from", "rename_to"):
            p = os.path.join(base, extra)
            if os.path.isfile(p):
                entry[extra] = read_cldf_strings(p)
        if rel in (".", ""):
            summary["mdb"] = entry
        else:
            summary["components"][rel] = entry
    return summary
