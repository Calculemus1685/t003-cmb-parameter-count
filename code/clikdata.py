#!/usr/bin/env python
"""Readers for the numeric payload of a clik `cldf` tree. Phase 7.

`paramfiles.py` (Phase 5) reads the *metadata* of a cldf tree -- the `_mdb` key/type/value
lines and the null-padded string vectors. It does not read the arrays, because Phase 5 did
not need them. Counting N does.

The one thing worth writing down about the format: a cldf leaf that holds an array is a
**FITS file**, header and all, not a raw binary dump. `numpy.fromfile` on
`clik/lkl_0/bin_lmin` returns 720 nonsense int64s where the answer is 645 integers,
because it reads the 2880-byte ASCII header as data. Every array here goes through
`astropy.io.fits`.

Shapes are not stored: `criterion_gauss_mask` arrives as a flat vector of 7740 and has to
be reshaped to (nq, m, m) using `nbins` and `m_channel_T + m_channel_P` from the `_mdb`.
"""

import hashlib
import os

import numpy as np
from astropy.io import fits


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_array(path):
    """Read one cldf array leaf. It is a FITS primary HDU."""
    return np.asarray(fits.getdata(path))


class SmicaLkl:
    """The `smica` likelihood object of a plik cldf tree.

    Attributes set from the files, nothing assumed:
      nq        number of quadratic (multipole) bins, from `wq`
      m         number of channels, m_channel_T + m_channel_P
      dnames    channel names, e.g. ['100T', '143T', '217T', '100P', '143P', '217P']
      mask      (nq, m, m) 0/1: which entries of the bin's channel-covariance are fitted
      ordering  (npair, 2) the channel pairs, in the order clik lays the data vector out
      ell_lo, ell_hi   (nq,) the first and last multipole of each bin
      sig_inv   (p, p) the Gaussian criterion matrix, p = number of selected entries
    """

    def __init__(self, root):
        self.root = root
        self.files = {}
        mdb = {}
        blob = open(os.path.join(root, "_mdb"), "rb").read().replace(b"\0", b"\n")
        for line in blob.decode("ascii", errors="replace").splitlines():
            parts = line.split()
            if len(parts) >= 3:
                key, typ, val = parts[0], parts[1], " ".join(parts[2:])
                mdb[key] = int(val) if typ == "int" else (
                    float(val) if typ == "float" else val)
        self.mdb = mdb
        self.m = mdb["m_channel_T"] + mdb["m_channel_P"]
        self.n_T = mdb["m_channel_T"]
        self.lmin, self.lmax = mdb["lmin"], mdb["lmax"]

        def g(name):
            p = os.path.join(root, name)
            self.files[name] = sha256(p)
            return read_array(p)

        self.wq = g("wq")
        self.nq = len(self.wq)
        self.mask = g("criterion_gauss_mask").reshape(self.nq, self.m, self.m)
        self.ordering = g("criterion_gauss_ordering").reshape(-1, 2)
        bl_lo, bl_hi = g("bin_lmin"), g("bin_lmax")
        # bin_lmin/bin_lmax are offsets from lmin, running consecutively over the
        # spectra present in has_cl: block k is offset by k * (lmax - lmin + 1).
        span = self.lmax - self.lmin + 1
        self.ell_lo = self.lmin + bl_lo[:self.nq]
        self.ell_hi = self.lmin + bl_hi[:self.nq]
        nblock = len(bl_lo) // self.nq
        for k in range(1, nblock):
            same = (np.array_equal(bl_lo[k * self.nq:(k + 1) * self.nq] - k * span,
                                   bl_lo[:self.nq])
                    and np.array_equal(bl_hi[k * self.nq:(k + 1) * self.nq] - k * span,
                                       bl_hi[:self.nq]))
            if not same:
                raise ValueError("%s: binning differs between spectrum blocks; the "
                                 "single ell_lo/ell_hi used here is then wrong" % root)
        self.nblock = nblock
        self.Rq_hat = g("Rq_hat").reshape(self.nq, self.m, self.m)
        names = open(os.path.join(root, "dnames"), "rb").read()
        self.files["dnames"] = sha256(os.path.join(root, "dnames"))
        self.dnames = [c.decode("ascii", "replace").strip()
                       for c in names.split(b"\0") if c.strip()]
        self._sig_inv_path = os.path.join(root, "criterion_gauss_mat")

    def selected(self):
        """The data vector as clik lays it out: list of (bin, channel_i, channel_j).

        The layout is bin-major: for each bin, the channel pairs in `ordering` order,
        keeping those the mask selects. The count this produces is checked against the
        side length of `criterion_gauss_mat`, which is the only independent handle on
        whether the layout is right.
        """
        out = []
        for q in range(self.nq):
            for i, j in self.ordering:
                if self.mask[q, int(i), int(j)]:
                    out.append((q, int(i), int(j)))
        return out

    def sig_inv(self):
        self.files["criterion_gauss_mat"] = sha256(self._sig_inv_path)
        flat = read_array(self._sig_inv_path)
        p = int(round(flat.size ** 0.5))
        if p * p != flat.size:
            raise ValueError("criterion_gauss_mat is not square")
        return flat.reshape(p, p)

    def spectrum_of(self, i, j):
        """TT / TE / EE from a channel pair, using m_channel_T as the T/P split."""
        ti, tj = i < self.n_T, j < self.n_T
        if ti and tj:
            return "TT"
        if (not ti) and (not tj):
            return "EE"
        return "TE"

    def freq_pair(self, i, j):
        a, b = self.dnames[i], self.dnames[j]
        return "%sx%s" % (a, b)
