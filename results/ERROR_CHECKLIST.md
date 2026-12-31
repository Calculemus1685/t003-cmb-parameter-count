# T003 — the error checklist, worked

Brief §7 names the standard failures of this kind of counting and METHOD §7 fixes the
list. Phase 7 works it in writing, as METHOD §7 requires, and each item is answered with
the file that settles it rather than with an assurance. METHOD §1 also requires Phase 7
to state which of its seven pre-registered outcomes occurred; that is §2 below.

---

## 1. METHOD §7, item by item

### 1. Reading a parameter list from the wrong likelihood variant

**Settled by** `base_plikHM_TTTEEE_lowl_lowE_lensing.likelihoods`, the file the run
itself writes, which names its four likelihood objects:
`smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8`,
`simall_100x143_offlike5_EE_Aplanck_B`, `commander_dx12_v3_2_29`, and
`plik_rd12_HM_v22b_TTTEEE`. Phase 7 opened exactly those four directories and no others.
The distribution ships variants that would have been wrong to open: `plik_rd12_HM_v22_TT`
(temperature only), `plik_lite` (nuisance-marginalised),
`simall_100x143_offlike5_EEBB_Aplanck_B` and `..._BB_...` (the wrong spectra), and
`..._CMBmarged.clik_lensing` (the CMB-marginalised lensing likelihood). Opening the
lensing variant with `_CMBmarged` would have changed nothing in N here — it also carries
nine bandpowers — but opening `plik_rd12_HM_v22_TT` would have given N1 = 765 instead of
2289, a factor of three. D4 stands: the shipped TTTEEE object is `v22b` while its
parameter-name file is called `v22`.

**Where this is not settled:** Planck 2015. Its chains were not retrievable, so there is
no `.likelihoods` file, and which low-ℓ likelihood the baseline used is read from
Planck 2015 XI's own text ("lowTEB" is a single joint pixel-based likelihood in
temperature and polarization for ℓ ≤ 29). The alternative reading — Commander alone —
is computed and printed beside it: 877 against 793 for the 2015 total N1, an 11 %
difference. The row is labelled `indicated` for this reason.

### 2. Confusing the baseline run with an extension run

**Settled by** the file stem. `base_plikHM_TTTEEE_lowl_lowE_lensing` with no `_post_`
suffix and no extension token (A2). Phase 7 adds an independent confirmation that did not
exist before: the sixteen multipole cuts recovered from `criterion_gauss_mask` reproduce
Planck 2018 V Table 13 exactly, and N1 = 2289 reproduces the Ndof of Planck 2018 V
Table 20's row "TTTEEE, full, binned". Those are the baseline's published numbers. An
extension likelihood would not match them.

### 3. Counting a derived parameter as a sampled one

H₀, σ₈ and Ω_m are derived in the baseline chains, and counting one of them as free would
invert the paper's central number. Checked three times, by three independent means:

- Phase 5's two-signature check (`results/derived_check_PR3_2026-09-08.csv`), which
  compares the trailing `*` in the `.paramnames` against the sampler's own configuration
  rather than trusting the file convention;
- Phase 6's pre-registered sanity check (METHOD §5.5): all six sampled cosmological
  parameters came out `determined` under a rule fixed before looking. A derived quantity
  mistakenly treated as sampled would have had no prior to compare against;
- Phase 7, directly: in `results/parameter_table_PR3_2026-09-08.csv` and its PR1
  counterpart, `H0`, `sigma8`, `omegam`, `omegal`, `age`, `zrei` and `rdrag` all carry
  class `D`, status `derived`, at both vintages. None of them enters P.

### 4. Missing that a parameter is fixed in one release and varied in the next

This is a real migration in this series and it is documented at both ends:

- **Beam eigenmodes.** Planck 2013 samples exactly one (`bm_1_1`), which Planck 2013 XV
  footnote 7 states in prose and the run's `camspec_beam_mcmc_num = 1` confirms; Planck
  2015 samples none, all being internally marginalised (Planck 2015 XI Table 10
  footnote a); Planck 2018 samples none. WMAP marginalises nine beam modes plus one
  point-source mode analytically at every vintage from 3-year on.
- **Beam leakage.** Sixty `bleak` parameters exist in the 2015 likelihood and none in the
  2018 one (D20).
- **Within a single release, Phase 7 adds one more.** At Planck 2018 the six TE dust
  amplitudes are *varied* under Gaussian priors while the six EE dust amplitudes are
  *fixed*, at 0.055, 0.040, 0.094, 0.086, 0.21 and 0.70. The shipped
  `plik_v22_priors.ini` and Planck 2018 V Table 16 agree on all six values to the printed
  digit. Planck 2018 V says why in its Sect. 3.3.2 summary: opening them up pushes the
  100 × 143 dust contribution to values in disagreement with the estimates from the
  353-GHz maps.

### 5. Chain burn-in not removed

Settled in Phase 6 and not revisited: PR1's `.inputparams` says `burn_in = 0` and ships no
`.properties.ini`, but the pooled weighted standard deviations reproduce the release's own
`.margestats` to better than 10⁻⁴ with no re-cut and to only 10⁻³ if the first 30 % of each
chain is dropped. The chains are distributed with the transient already removed. Phase 7
reads no chain, so the item cannot bite here.

### 6. A `prior[...]` line in a shipped `.ini` mistaken for evidence that a parameter was
### varied

D2 and its mirror D24. Phase 7 reads no prior. The one place the question resurfaces is
item 4 above, where six parameters carry a Gaussian *specification* in
`plik_v22_priors.ini` and are nonetheless held fixed; Phase 5's `.ranges` test settled
that, and Phase 7 took the fixed values from the same source Phase 5 did.

### 7. Beam or calibration uncertainty migrating between the parameter vector and the
### covariance

Phase 5 opened column B for the parameter side of this. **Phase 7 supplies the other
side, and it belongs to N rather than to P.** At every WMAP vintage from 3-year on, the
beam and point-source uncertainty is folded into the likelihood through
`compute_tt_beam_and_ptsrc_chisq`, i.e. into the *covariance* of the data vector, not into
the parameter vector. It therefore does not raise P and it does not lower N1 either,
because N1 counts entries in the data vector. It lowers the covariance-aware count N4,
which is exactly why N4 is reported. That the WMAP MASTER Fisher matrix is rebuilt from
the model spectrum at every likelihood call — and so exists in no shipped file — is the
reason N4 is `not reproducible` for every WMAP vintage, and the reason is structural
rather than an omission by the archive.

### Two file traps found in Phase 7 that this list did not name

- **`nbins` in a clik `_mdb` header is not the length of the data vector.** For
  `plik_rd12_HM_v22b_TTTEEE` the header says 645 and the answer is 2289. The 645 is the
  binning operator applied to each of three spectra (215 multipole bins × 3); the data
  vector is longer because each bin is measured by several frequency cross-spectra, and
  shorter than 215 × 21 pairs because `criterion_gauss_mask` drops most pairs in most
  bins. METHOD §4 anticipated the direction of this trap and named the wrong size of it.
- **A cldf array leaf is a FITS file, not a raw dump.** `numpy.fromfile` on `bin_lmin`
  returns 720 nonsense int64s where the answer is 645 integers, because it reads the
  2880-byte ASCII FITS header as data. Nothing warns you: the read succeeds.

---

## 2. Which of METHOD §1's pre-registered outcomes occurred

METHOD §1 records these before any number was computed and requires Phase 7 to say which
of them happened. Items 1, 2, 5, 6 rest on Phase 6; items 3, 4 and the expected outcome
rest on Phase 7.

| # | outcome | verdict |
|---|---|---|
| 1 | the nuisance parameters are in the main pinned by *external* priors | **partly, and only at 2018.** At Planck 2018, 10 of 21 are `supplied` and 4 more `partial`; at Planck 2013, 2 of 14 are `supplied`. |
| 2 | they are pinned by the *data* while the six stay sharp — measurable as the change in the six uncertainties between marginalising and fixing | **occurred.** The six inflate by ×1.006 to ×1.231 at Planck 2018 and ×1.012 to ×1.174 at Planck 2013, and all six are `determined` at both. |
| 3 | N grew at least as fast as P across the series | **convention-dependent, and this is the honest answer.** At multipole resolution, which is what every release before 2015 used, N1 grew ×17.0 from 2003 to 2018 against ×9.3 for P_full: it occurred. Counted as each release distributes its own data vector, N1 grew ×1.7 against ×9.3: it did not. The difference is entirely that Planck began binning its spectra in 2015. |
| 4 | the counts are stable under reasonable alternative conventions | **did not occur, for N.** The same Planck 2018 high-ℓ data give 613, 2289, 6413 or 22865 under four defensible readings of "number of data points", a factor of 37. P is steadier: P_field 6, P_varied 27, P_full 56, and the classification counts move by at most 5 of 21 across the three rules. |
| 5 | a substantial number of parameters float, and their number grew faster than N | **did not occur.** Floating: 1 of 1 at WMAP, 5 of 14 at Planck 2013, 2 of 21 at Planck 2018. The number did not grow. |
| 6 | the six depend strongly on the nuisance treatment | **did not occur.** The largest movement in any of the six is ×1.231, on n_s at Planck 2018. |
| 7 | parameters held fixed at values themselves fitted to the same data elsewhere | **occurred in a weak and fully documented form.** The six EE dust amplitudes at Planck 2018 are fixed at values determined from Planck's own 353-GHz maps, and the correlated-noise, sub-pixel and beam-leakage template amplitudes are fixed from the collaboration's own end-to-end simulations. The 353-GHz maps are not the data in the likelihood — which is the 100, 143 and 217 GHz half-mission cross-spectra — but they are the same instrument observing the same sky. Planck 2018 V states both the fixing and the reason for it, so this is a disclosed dependency and not undisclosed circularity. It is recorded as such and not as a finding against the release. |

### The expected outcome, and where it was wrong

METHOD §1 records: "The honest total under RUBRIC §1.2 for Planck 2018 lands between
twenty and forty; a clear majority of the non-cosmological parameters turn out
prior-dominated or data-dominated rather than floating; N exceeds P by three or four
orders of magnitude on any defensible convention."

- **First clause: wrong.** P_full at Planck 2018 is 56, above the predicted band, and 68
  with the enumerable hard-coded numbers. What lands inside the band is P_varied = 27,
  the number the sampler actually varied. The prediction was made about the wrong one of
  the two counts.
- **Second clause: occurred.** 15 of 21 non-cosmological parameters at Planck 2018 are
  `supplied` or `determined`, against 2 `floating`.
- **Third clause: wrong, and by more than a rounding.** At Planck 2018, N/P_full is 12
  under N2, 42 under N1, 409 under N1 at multipole resolution, and 2.6 × 10⁵ under N3.
  That is a span of 4.3 orders of magnitude, and under the convention this project
  designated in advance as the field's own (N1, A11) the ratio is about 42, i.e. between
  one and two orders — not three or four. A11's closing sentence, "N/P remains three to
  four orders of magnitude either way", is false as written and is corrected in A34.

The pre-registration did its job: two of its three clauses are wrong, and they are wrong
in the direction that *reduces* the apparent margin, which is the direction an author has
no incentive to report. They are reported.
