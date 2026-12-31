# T003 — N, the number of independent observations

Rendered by `code/write_n_tables.py` from `results/n_counts_2026-09-09.json`. Every number here comes from that file.

## The four conventions

- **N1** — length of the data vector actually used after all ell cuts, summed over spectra and frequency cross-spectra; the field's preferred convention
- **N2** — N1 deduplicated over frequency cross-spectra: (spectrum type, bin)
- **N3** — sum (2l+1) f_sky per spectrum over the range used; upper bound; primary value at f_sky = 1 because METHOD 4 forbids guessing f_sky
- **N4** — p^2 / tr(R^2) of the bandpower covariance, where a shipped file carries it

## Per component, with the multipole ranges actually used

| release | component | multipole ranges used | N1 | N2 | N3 (f_sky=1) | N4 |
|---|---|---|---|---|---|---|
| Planck 2018 (PR3) | `plik_rd12_HM_v22b_TTTEEE` | TT 30-2508; TE 30-1996; EE 30-1996 | 2289 | 613 | 14268399 | 1058.4 |
| Planck 2018 (PR3) | `commander_dx12_v3_2_29` | TT 2-29 | 28 | 28 | 896 | — |
| Planck 2018 (PR3) | `simall_100x143_offlike5_EE_Aplanck_B` | EE 2-29 | 28 | 28 | 896 | — |
| Planck 2018 (PR3) | `lensing_smicadx12_consext8` | phiphi 8-400 | 9 | 9 | 160737 | 8.8 |
| **Planck 2018 (PR3)** | **total** | | **2354** | **678** | **14430928** | 1067.2 (covers N1 = 2298) |
| Planck 2018 (PR3) high-ell TT only, for comparison | `plik_rd12_HM_v22_TT` | TT 30-2508 | 765 | 215 | 6294181 | 269.8 |
| **Planck 2018 (PR3) high-ell TT only, for comparison** | **total** | | **765** | **215** | **6294181** | 269.8 (covers N1 = 765) |
| Planck 2015 (PR2) | `plik_dx11dr2_HM_v18_TT` | TT 30-2508 | 765 | 215 | 6294181 | 268.1 |
| Planck 2015 (PR2) | `lowl_SMW_70_dx11d_2014_10_03_v5c_Ap` | TT 2-29; TE 2-29; EE 2-29; BB 2-29 | 112 | 112 | 3584 | — |
| **Planck 2015 (PR2)** | **total** | | **877** | **327** | **6297765** | 268.1 (covers N1 = 765) |
| Planck 2015 (PR2) high-ell TT,TE,EE, for comparison | `plik_dx11dr2_HM_v18_TTTEEE` | TT 30-2508; TE 30-1996; EE 30-1996 | 2289 | 613 | 14268399 | 1059.7 |
| **Planck 2015 (PR2) high-ell TT,TE,EE, for comparison** | **total** | | **2289** | **613** | **14268399** | 1059.7 (covers N1 = 2289) |
| Planck 2015 (PR2) alternative low-ell reading | `commander_rc2_v1.1_l2_29_B` | TT 2-29 | 28 | 28 | 896 | — |
| **Planck 2015 (PR2) alternative low-ell reading** | **total** | | **28** | **28** | **896** | — |
| Planck 2013 (PR1) | `CAMspec_v6.2TN` | TT 50-2500 | 7104 | 2451 | 6252501 | — |
| Planck 2013 (PR1) | `commander_v4.1_lm49` | TT 2-49 | 48 | 48 | 2496 | — |
| Planck 2013 (PR1) | `lowlike_v22` | TE 2-32; EE 2-32; BB 2-32 | 93 | 93 | 3255 | — |
| **Planck 2013 (PR1)** | **total** | | **7245** | **2592** | **6258252** | — |
| WMAP 1-year (2003) | one coadded likelihood | TT 2-900; TE 2-450 | 1348 | 1348 | 1015194 | — |
| WMAP 3-year (2006) | one coadded likelihood | TT 2-1000; TE 2-450; EE 2-23; BB 2-23 | 1492 | 1492 | 1206538 | — |
| WMAP 5-year (2008) | one coadded likelihood | TT 2-1000; TE 2-450; EE 2-23; BB 2-23 | 1492 | 1492 | 1206538 | — |
| WMAP 7-year (2011) | one coadded likelihood | TT 2-1200; TE 2-800; EE 2-23; BB 2-23 | 2042 | 2042 | 2085138 | — |
| WMAP 9-year (2013) | one coadded likelihood | TT 2-1200; TE 2-800; EE 2-23; BB 2-23 | 2042 | 2042 | 2085138 | — |

N4 is blank where no shipped file carries a bandpower covariance. For WMAP that is structural rather than an omission: the MASTER Fisher matrix is rebuilt from the model spectrum at every likelihood call, so there is no covariance on disk to reduce.

## Planck 2018 high-ell: the multipole cut of every cross-spectrum

Read out of `criterion_gauss_mask` and `bin_lmin`/`bin_lmax` in the likelihood file itself, not from the paper.

| spectrum and channel pair | l_min | l_max | bandpowers |
|---|---|---|---|
| EE 100Px100P | 30 | 999 | 114 |
| EE 100Px143P | 30 | 999 | 114 |
| EE 100Px217P | 505 | 999 | 55 |
| EE 143Px143P | 30 | 1996 | 199 |
| EE 143Px217P | 505 | 1996 | 140 |
| EE 217Px217P | 505 | 1996 | 140 |
| TE 100Tx100P | 30 | 999 | 114 |
| TE 100Tx143P | 30 | 999 | 114 |
| TE 100Tx217P | 505 | 999 | 55 |
| TE 143Tx143P | 30 | 1996 | 199 |
| TE 143Tx217P | 505 | 1996 | 140 |
| TE 217Tx217P | 505 | 1996 | 140 |
| TT 100Tx100T | 30 | 1197 | 136 |
| TT 143Tx143T | 30 | 1996 | 199 |
| TT 143Tx217T | 30 | 2508 | 215 |
| TT 217Tx217T | 30 | 2508 | 215 |
| **total** | | | **2289** |

The channel names are the likelihood's own: `100T`, `143T`, `217T`, `100P`, `143P`, `217P`. `nbins` in the file's header is 645, which is the binning operator applied to each of the three spectra and not the length of the data vector; the data vector is 2289 long because the mask keeps only some channel pairs in some bins.

## Checks against numbers the releases published

**N1 for the Planck 2018 high-ell TT,TE,EE likelihood is 2289**

- computed here: `2289`
- published: `2289`
- source: Planck 2018 V (arXiv:1907.12875) Table 20, row 'TTTEEE, full, binned', column Ndof; multipole range 30-2508
- verdict: **match**

**the same, split by spectrum: TT 765, TE 762, EE 762**

- computed here: `{"TT": 765, "EE": 762, "TE": 762}`
- published: `{"TT": 765, "TE": 762, "EE": 762}`
- source: Planck 2018 V Table 20, rows 'TT/TE/EE, full, binned'
- verdict: **match**

**N2, the count deduplicated over frequency cross-spectra, is 613, made of TT 215, EE 199 and TE 199**

- computed here: `{"TT": 215, "EE": 199, "TE": 199}`
- published: `{"TT": 215, "EE": 199, "TE": 199, "total": 613}`
- source: Planck 2018 V, Sect. 3.6 on the Plik lite CMB-only likelihood: 'this vector is composed of Nb = 613 CMB bandpowers, consisting of 215 data points describing TT, followed by 199 elements for the EE spectrum, and 199 for TE'
- verdict: **match, and it settles what N2 is. The deduplicated count is not a construction of this analysis: it is the length of the collaboration's own CMB-only compressed data vector, which is shipped in the same package as plik_lite_v22_TTTEEE.clik**

**the unbinned coadded count is 2479 + 1967 + 1967 = 6413**

- computed here: `{"TT": 2479, "EE": 1967, "TE": 1967}`
- published: `{"TT": 2479, "TE": 1967, "EE": 1967, "TTTEEE": 6413}`
- source: Planck 2018 V Table 20, rows 'coadded, unbinned'
- verdict: **match**

**the multipole cuts recovered from criterion_gauss_mask reproduce the release's own table of cuts**

- computed here: `{"EE 100Px100P": {"lmin": 30, "lmax": 999, "bandpowers": 114}, "EE 100Px143P": {"lmin": 30, "lmax": 999, "bandpowers": 114}, "EE 100Px217P": {"lmin": 505, "lmax": 999, "bandpowers": 55}, "EE 143Px143P": {"lmin": 30, "lmax": 1996, "bandpowers": 199}, "EE 143Px217P": {"lmin": 505, "lmax": 1996, "bandpowers": 140}, "EE 217Px217P": {"lmin": 505, "lmax": 1996, "bandpowers": 140}, "TE 100Tx100P": {"lmin`
- published: `"Planck 2018 V Table 13: TT 100x100 30-1197, 143x143 30-1996, 143x217 30-2508, 217x217 30-2508; TE and EE 100x100 30-999, 100x143 30-999, 100x217 505-999, 143x143 30-1996, 143x217 505-1996, 217x217 505-1996"`
- source: Planck 2018 V Table 13
- verdict: **match on all sixteen cross-spectra**

**N1 for the WMAP 1-year likelihood is 1348**

- computed here: `1348`
- published: `"chi2_eff/nu = 1431/1342, and 1348 - 6 = 1342"`
- source: Spergel et al. 2003 (arXiv:astro-ph/0302209) Table 1, PDF p. 6
- verdict: **match**

**N1 for the Planck 2018 low-ell TT likelihood is 28 (l = 2-29)**

- computed here: `28`
- published: `"28 in Planck 2018 VI, 27 in Planck 2018 V Table 20"`
- source: Planck 2018 VI (arXiv:1807.06209): 'temperature multipoles at l < 30 (chi2_eff = 23 for 28 data points)'; Planck 2018 V Table 20 gives Ndof = 27 for the same likelihood under a caption saying Ndof is the number of multipoles
- verdict: **the shipped file gives lmin = 2 and lmax = 29, i.e. 28; the two papers of the release disagree with each other by one. See DISCREPANCIES D27**

## Robustness under the alternative conventions

### binning

- Planck 2018 high-ell, binned per cross-spectrum: 2289
- Planck 2018 high-ell, unbinned per cross-spectrum: 22865
- Planck 2018 high-ell, binned coadded: 613
- Planck 2018 high-ell, unbinned coadded: 6413
- Planck 2013 high-ell, unbinned per cross-spectrum: 7104

plik is binned and CAMspec (2013) is not, so N1 for a Planck vintage depends on a choice the release made and not on the sky.

**the four readings of the same 2018 high-ell data span a factor of 37. The comparison that is like for like against 2013 is unbinned per cross-spectrum against unbinned per cross-spectrum: 22865 in 2018 against 7104 in 2013, both temperature-and-polarization versus temperature only.**

### BB_terms

- WMAP 9-year with BB: 2042
- WMAP 9-year TT and TE only: 1998
- Planck 2015 lowTEB with BB: 112
- Planck 2015 lowTEB without BB: 84

the WMAP low-ell pixel likelihood and the Planck 2015 lowTEB and Planck 2013 lowlike likelihoods each constrain BB, which carries no signal in base LambdaCDM. Counting it or not is a convention.

**at most 44 of 2042 at WMAP 9-year and 28 of 877 at Planck 2015; below 4 % in every case and it changes no ordering in the series**

### Planck 2015 low-ell reading

- lowTEB (used here): 112
- lowT / commander alone: 28
- effect on the 2015 total N1: 877 against 793, i.e. 11 %

the PR2 chains were not retrievable, so which low-ell likelihood the baseline used is read from the release's paper rather than from a run configuration

**877 against 793, i.e. 11 %**

### N4 against N1

- Planck 2018 high-ell TT,TE,EE: {"N1": 2289, "N4": 1058.3882001525487, "ratio": 0.4623801660780029}
- Planck 2018 high-ell TT only: {"N1": 765, "N4": 269.78399726093295, "ratio": 0.35265881994893195}
- Planck 2018 lensing: {"N1": 9, "N4": 8.804753719103562, "ratio": 0.9783059687892847}

how far the bandpower correlations reduce the effective count

**the correlations cost about a factor of two in the temperature-and-polarization case and about a factor of three in temperature alone; they do not change the order of magnitude of N**

### f_sky in N3

- WMAP 1-year TT, f_sky = 1: 811797.0
- WMAP 1-year TT, f_sky from tt_diag.dat: 619658.0318866
- WMAP 9-year TT, f_sky = 1: 1442397.0
- WMAP 9-year TT, f_sky from the shipped input file: 1031914.8887571276

METHOD 4 forbids guessing f_sky, so N3 is quoted at f_sky = 1 and is an upper bound everywhere

**the shipped f_sky reduces N3 by 24 % at the 1-year vintage and by 32 % at the 9-year one. The upper bound overstates by less than a factor of 1.5, so no statement about the order of magnitude of N3 turns on it. For Planck the per-cross-spectrum f_sky is tabulated in Planck 2015 XI Table 16 (66/57/49/47 % in TT, 41-70 % in TE and EE) and Planck 2018 V states that the 2018 masks are the 2015 masks, so the same reduction applies there; it is not folded into the reported N3, which stays the stated upper bound.**

