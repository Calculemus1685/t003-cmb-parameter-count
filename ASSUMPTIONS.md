# Assumptions

Format per constitution: question / assumption made / reason / consequence if wrong.
Appended to, never rewritten. Phase 1 entries below.

---

## A1 — Which Planck 2018 chain package counts as "the baseline run"

**Question.** The Planck Legacy Archive offers `COM_CosmoParams_fullGrid_R3.01.zip`
(the whole model grid) and `COM_CosmoParams_base-plikHM_R3.01.zip` (base ΛCDM with the
plikHM data combinations). Which is the source for the baseline TT,TE,EE+lowE+lensing
run?

**Assumption.** `COM_CosmoParams_base-plikHM_R3.01.zip`, directory
`base/plikHM_TTTEEE_lowl_lowE_lensing`.

**Reason.** The task needs one run, not a grid. This package contains that run complete
— four chains, `.paramnames`, `.ranges`, `.inputparams`, `.minimum`, and the `dist/`
products — and it is 494 MB against the full grid's several GB. The run's own
`.likelihoods` file confirms the intended combination: `lensing`, `simall` EE,
`commander`, `plik_rd12_HM_v22b_TTTEEE`.

**Consequence if wrong.** None for the parameter list, which is a property of the run
and not of the package it ships in. If a later phase needs an extension model
(+r, +Σmν, +N_eff) for contrast, the full grid must be fetched separately; the base
package does not contain one.

---

## A2 — The `_post_` chains are not the baseline

**Question.** The baseline directory holds `base_plikHM_TTTEEE_lowl_lowE_lensing_*.txt`
and also `..._post_BAO_*.txt`, `..._post_Pantheon18_*.txt`, `..._post_Riess18_*.txt` and
combinations, each with its own `.paramnames` and `.ranges`.

**Assumption.** Only the files with no `_post_` infix are the baseline
TT,TE,EE+lowE+lensing run. The `_post_` files are importance-reweighted variants that
add external datasets.

**Reason.** The naming is CosmoMC's own convention for importance sampling, and the
`_post_` `.paramnames` files are longer than the baseline's — they carry the extra
datasets' parameters. `base_..._lensing.paramnames` is 2245 bytes;
`base_..._lensing_post_BAO.paramnames` is 2361.

**Consequence if wrong.** Severe and silent: counting a `_post_` file would inflate P
with BAO or supernova nuisance parameters that the CMB baseline never varied, which is
precisely the error brief §7 warns about. Every later phase must select the file by exact
name, never by glob.

---

## A3 — Which file is the authoritative prior specification

**Question.** Three shipped files state priors: `plik_recommended_priors.txt` (prose
table), `batch3/plik_v22_priors.ini` (CosmoMC `prior[...]` lines) and the run's own
`base_plikHM_TTTEEE_lowl_lowE_lensing.inputparams`.

**Assumption.** The run's `.inputparams` is authoritative. The other two are context.

**Reason.** The `.ini` files are an unresolved include tree — `plik_v22_priors.ini`
contains `INCLUDE(planck_calibration.ini)`, and that file is *not shipped in the PLA
package at all*. The `.inputparams` file is CosmoMC's flattened dump of the configuration
the run actually used, with every include already resolved: it carries the `param[...]`
and `prior[...]` lines together in one file. Checked directly — the two lines of
`planck_calibration.ini` retrieved from the CosmoMC source appear verbatim as lines 102
and 150 of `.inputparams`.

**Consequence if wrong.** If `.inputparams` were a template rather than a record, the
priors counted would not be the priors sampled. The check above makes this unlikely, and
Phase 3's validation against the published table would expose it.

---

## A4 — Reading CosmoMC `param[...]` lines: fixed versus varied

**Question.** `plik_rd12_HM_v22b_TTTEEE.ini` writes both `param[calEE0]=1.021` and
`param[galfTE100]=0.13 0 10 0.1 0.1`. Which of these is a sampled parameter?

**Assumption.** One value on the right-hand side means the parameter is held fixed at
that value. Five values mean centre, lower bound, upper bound, and two proposal widths —
the parameter is sampled.

**Reason.** It is CosmoMC's documented `param[x]= centre min max start_width
propose_width` form, and the shipped files are internally consistent with it: every name
that appears with five values also appears in the run's `.paramnames`, and the
single-value ones do not.

**Consequence if wrong.** It would invert the count directly. Phase 5 must confirm the
rule against `.paramnames` for every single name rather than assuming it, and must not
take this entry on trust.

---

## A5 — Retrieving an unshipped include from a later source tree

**Question.** `planck_calibration.ini` is referenced by the shipped prior file but absent
from the archive. The copy on GitHub is CosmoMC `master`, i.e. a later vintage than the
2018 run.

**Assumption.** The GitHub copy may be stored as provenance but is not used as evidence
of what the 2018 run did. The run's `.inputparams` is used for that.

**Reason.** A file from a moving branch has no vintage. The `.inputparams` does, and it
agrees with the GitHub copy here, so nothing is lost by preferring it.

**Consequence if wrong.** None, given that the authoritative statement is used. Had they
disagreed, the disagreement would itself have been the finding.

---

## A6 — Overwriting duplicate entries when extracting the chains archive

**Question.** `COM_CosmoParams_base-plikHM_R3.01.zip` holds 1003 entries under 967
distinct names: 36 paths occur twice, all in `base/plikHM_TT_lowl/` and
`base/plikHM_TTTEEE_lowl/`. `unzip` stops and asks which copy to keep.

**Assumption.** Extract with `-o`. Nothing is lost.

**Reason.** Not assumed — checked. Every one of the 36 duplicated pairs is identical in
both CRC-32 and uncompressed size, so the two copies are the same bytes. The baseline
directory `plikHM_TTTEEE_lowl_lowE_lensing` is not among the affected ones.

**Consequence if wrong.** If the pairs had differed, the extracted `plikHM_TT_lowl` and
`plikHM_TTTEEE_lowl` trees would hold whichever copy came last with no record of the
choice. They do not differ, and the check is in `code/` to be rerun.

---

## A7 — No paper request was made in Phase 1

**Question.** Brief §4 requires that anything a phase cannot retrieve be requested in
that same phase.

**Assumption.** Phase 1 has nothing to request.

**Reason.** Everything the phase needed was obtained: the PR3 likelihood package and the
PR3 base chains from the PLA, Planck 2018 V (arXiv:1907.12875v2) and VI
(arXiv:1807.06209v4) from arXiv, and the one unshipped include from the CosmoMC source.
`tools/papers.py request` was therefore not called, deliberately and not by omission.

**Consequence if wrong.** The earlier vintages (Planck 2015, 2013, WMAP) and their papers
are Phase 4's retrieval task and Phase 4's request call. If a Phase 1 product later turns
out incomplete, the request belongs to the phase that discovers it.

---

Phase 2 entries. Each records a fork where two defensible conventions existed and
`METHOD.md` had to pick one. `METHOD.md` is frozen; these entries say why.

---

## A8 — Extension parameters fixed at their null values are not counted in P_full

**Question.** The baseline run's `.ranges` holds rows with identical bounds for
`omegak 0`, `w -1`, `wa 0`, `nrun 0`, `nrunrun 0`, `r 0`, `nt 0`, `ntrun 0`,
`meffsterile 0`, `alpha1 0`, `fdm 0`, `Alens 1`, `Alensf -1`, `Aphiphi 1`. These are
numbers somebody chose. Does RUBRIC §1.2 count them?

**Assumption.** No. They are counted separately as `P_boundary` and reported in their own
column, never summed into `P_full`.

**Reason.** Setting them is the act of stating the framework boundary that RUBRIC §1.1
demands before any count is meaningful — "ΛCDM" *is* the statement that curvature is
zero and the equation of state is −1. If they were counted inside P, any model's
parameter count could be inflated without limit by listing extensions it does not have,
which would make P depend on the sampler's menu rather than on the model. Reporting the
column separately lets a reader who disagrees add the two numbers.

**Consequence if wrong.** P_full for Planck 2018 is understated by the size of that
column, and the same for every vintage. The correction is additive and available in the
paper, because P_boundary is printed. The series comparison is unaffected as long as the
same convention is applied to every release, which §3.5 of `METHOD.md` requires.

---

## A9 — σ_prior for a flat prior is the uniform standard deviation

**Question.** Brief §5 says "for a flat prior, the range". A ratio σ_post/(b − a) is not
on the same scale as σ_post/σ_Gaussian, so the two prior types would not be comparable
under one threshold.

**Assumption.** σ_prior = (b − a)/√12, the standard deviation of the uniform
distribution on [a, b]. The full range is printed alongside in the table.

**Reason.** The classification of brief §5 compares one number against Gaussian priors
and another against flat ones under a single rule. Only a common scale makes that rule
mean the same thing in both cases, and the standard deviation is the natural common
scale. A reader preferring the raw range multiplies by √12 ≈ 3.464.

**Consequence if wrong.** Every flat-prior parameter's r is larger by 3.464 than it would
be under the raw-range convention, so the raw-range convention would classify more of
them as `determined`. Since the flat-prior class boundary decides `floating` versus
`determined`, this is the single choice with the most leverage on the headline count, and
the alternative is one rescaling away for any reader who wants it.

---

## A10 — The classification boundaries are r = 1/3 and r = 1/√2

**Question.** Brief §5 requires the boundary values to be fixed before looking, but does
not supply them.

**Assumption.** `determined` for r ≤ 1/3, `supplied`/`floating` for r ≥ 1/√2 = 0.7071,
`partial` between.

**Reason.** Both boundaries have a meaning independent of the data. Under Gaussian
prior and Gaussian likelihood, 1/σ_post² = 1/σ_prior² + 1/σ_data², so r = 1/√2 is exactly
where the data and the prior contribute equal information, and r = 1/3 is exactly where
the data carry eight times the prior's information. Neither number was chosen by looking
at a distribution of r values, because no r value had been computed when they were fixed.

**Consequence if wrong.** Nothing is "wrong" here — the boundaries are a convention — but
if they are badly placed, the class counts will be unstable. That is precisely what rule
R3 (boundaries 0.5 and 0.9) measures and reports, and instability would be a stated
result rather than a hidden one.

---

## A11 — The preferred N convention is the length of the data vector

**Question.** RUBRIC §1.3 and brief §6.4 require N under at least two conventions and a
statement of which the field would prefer.

**Assumption.** N1, the number of numbers the likelihood actually compares against
theory after the ℓ cuts, is the field's preferred convention. N2 (deduplicated over
frequency cross-spectra), N3 (independent sky modes) and N4 (covariance-aware effective
dimension) are reported alongside. External templates are counted as templates, not as
their number of elements.

**Reason.** N1 is what "number of data points" means when the field quotes a χ² per
degree of freedom, and the paper's series table has to use a convention the field would
recognise. Counting a several-thousand-element dust template as several thousand
parameters, the alternative on the P side of the same question, would swamp every other
number in the table and could not be defended.

**Consequence if wrong.** If the field's own usage is in fact N2 — plausible for someone
who regards the frequency cross-spectra as one measurement — the total N falls by a
factor of a few. Both are printed, so the reader can take either. N/P remains three to
four orders of magnitude either way, and no argument in the paper turns on which is
chosen.

---

## A12 — The chain-versus-published-table tolerance is rounding-aware

**Question.** Brief §4 requires an agreement threshold fixed before looking. Published
values are rounded to two or three significant figures, and a fixed fractional tolerance
would fail a correct chain on a coarsely printed number.

**Assumption.** Mean: |μ_chain − μ_pub| ≤ 0.1 σ_pub + u_μ/2. Standard deviation:
|σ_chain − σ_pub| ≤ 0.05 σ_pub + u_σ/2, with u the unit of the last printed digit.

**Reason.** The two terms separate the two error sources that exist here: Monte-Carlo
error, which scales with σ_pub, and the rounding of the printed table, which does not.
Adding half the last-digit unit is the exact allowance for the latter.

**Consequence if wrong.** Too tight, and a correct chain is declared `no match`, which
would cost the task its headline claims — the three-state verdict of `METHOD.md` §6.3
exists so that a single marginal failure does not do that. Too loose, and a wrong chain
passes; the structural preconditions of §6.5, which identify the run from its own files,
guard that side independently.

---

## A13 — A fourth class, `partial`, is admitted

**Question.** Brief §5 names three classes. The statistic r is continuous, so a
three-label scheme has to put a boundary somewhere in the middle where both the data and
the prior contributed materially.

**Assumption.** A fourth label `partial` covers 1/3 < r < 1/√2. Class counts are also
reported with `partial` merged into `supplied` and, separately, merged into `determined`.

**Reason.** Forcing the middle band into one of the two ends would manufacture a result
in whichever direction the boundary was placed, and constitution §6.2 requires grey
outcomes to be reported as such. Reporting the merged counts as well means no reader is
denied the three-class table they came for.

**Consequence if wrong.** If `partial` turns out empty, the fourth class costs one line
of the paper and nothing else. If it turns out large, that is itself the finding, and it
would have been concealed by a three-way rule.

---

## A14 — `aksz` and `asz143` are not given an invented individual prior width

**Question.** D3: the run puts a Gaussian prior of 9.5 ± 3 on the linear combination
`SZComb = a_kSZ + 1.6 a^tSZ_143`, not on either parameter. The classification of brief §5
divides by an individual σ_prior, which neither has.

**Assumption.** Each is classified under the primary rule using its flat sampling range
as σ_prior, and the table carries one extra row for the combination itself, with
σ_prior = 3 and σ_post computed from the chain as the weighted standard deviation of
`aksz + 1.6 × asz143`. The extra row is marked as a combination and is not added to any
parameter count.

**Reason.** Splitting the joint prior between the two parameters would require a choice
with no basis in any shipped file, and the resulting σ_prior would be a number nobody
measured. The flat range is a real property of each parameter; the Gaussian width is a
real property of the combination. Both are reported, and neither is fabricated.

**Consequence if wrong.** The two parameters may be classified as `floating` when the
joint prior in fact constrains their sum tightly. The combination row is in the table
precisely so that a reader sees this: if `SZComb` comes out `supplied` while its two
components come out `floating`, that is the correct description of the situation and the
paper says it in those words.

---

## A15 — The 68% credible interval of METHOD §6.4 is the equal-tailed one

**Question.** METHOD §6.4 requires the chain's "half-width of the 68% credible interval"
as the substitute statistic where it differs from the weighted standard deviation by more
than 5%, but does not say which 68% interval. Two conventions are in use: the equal-tailed
interval between the weighted 16th and 84th percentiles, and the narrowest interval
carrying 68% of the weight (the highest-density interval, which is what GetDist reports
and therefore probably what produced the published numbers).

**Assumption.** The equal-tailed interval is the one used for the METHOD §6.4
substitution test and for any substituted comparison. The minimal-width interval is
computed for every parameter as well and both appear in
`results/chain_validation_2018_baseline.json`, so a reader who prefers the other
convention reads it off the same file.

**Reason.** The equal-tailed interval is fixed by the weighted sample alone. The
minimal-width interval is not: its endpoints depend on a density estimate, and GetDist
applies kernel smoothing with a bandwidth this project has no reason to reproduce.
Choosing the estimator that needs no free smoothing parameter keeps the validation
reproducible from the chain files and nothing else. The choice was made in Phase 3
because METHOD.md is frozen and left the point open; it is a gap filled, not a rule
changed.

**Consequence if wrong.** None for the Phase 3 verdict, which did not use it: the two
half-widths differ from the weighted standard deviation by at most 2.15% for any of the
nine parameters compared (τ, the parameter METHOD §6.4 named as the likely skew case, is
the largest at −2.00% equal-tailed and −2.15% minimal), so no substitution was triggered
under either convention and the verdict is identical either way.

---

## A16 — Which PLA products the earlier vintages are taken from, and which are skipped

**Question.** The Planck Legacy Archive holds 457 cosmology products. For PR2 and PR1
several would serve, and two of them are multi-gigabyte. Which are retrieved?

**Assumption.** The catalogue was fetched in full
(`data/pla_cosmology_catalogue_2026-09-08.csv`, from the PLA `metadata-action`
endpoint) and the choice made from it rather than by guessing file names. Retrieved:

- PR2 — `COM_Likelihood_Data-baseline_R2.00.tar.gz` (314 138 564 B) and
  `COM_CosmoParams_base-plikHM_R2.00.tar.gz` (435 513 954 B). These are the exact
  analogues of the two products Phase 1 took for PR3.
- PR2 — `COM_Likelihood_Code-v2.0_R2.00.tar.bz2`, for the container-format
  documentation only. It is not built and not run, as `clik` is not installed.
- PR1 — the four single-combination chain tarballs
  `base_planck_lowl_lowLike`, `base_planck_lowl_lowLike_highL`, `base_planck_lowl`,
  and `base_planck_lowl_lowLike_post_lensing` (about 49 MB together).
- PR1 — the likelihood data for CAMspec, Commander, lowlike and lensing, and the
  `clik` v1.0 code.

Skipped, deliberately: `COM_CosmoParams_FullGrid_R1.10.tar.gz` (2.87 GB) and
`COM_CosmoParams_fullGrid_R2.00.tar.gz` (3.91 GB), because the baseline ΛCDM
combinations this task counts are in the small products; and
`COM_Data_Likelihood-actspt_R1.10.tar` (261 MB), which holds the ACT and SPT data
entering only the `highL` combination, which is not the PR1 baseline.

**Reason.** The baseline of each release is what the series table compares, and the
grid products are an order of magnitude larger for parameter sets this task does not
count. The machine has 31 GB free and the PLA serves at roughly 0.6 MB/s, so a
gratuitous 4 GB product costs two hours as well as the disk.

**Consequence if wrong.** A Phase 7 N count for the PR1 `highL` combination would need
the actspt package, and an extension-model parameter count would need a full grid.
Both are single `fetch.py` calls with the file id from the stored catalogue; nothing
downstream is built on their absence.

---

## A17 — WMAP: the likelihood *code* tarballs, and only one of the four data tarballs

**Question.** LAMBDA offers each WMAP likelihood in two forms: software only (26–47 kB)
and software with data (356 MB to 1.11 GB). Four vintages, so up to 3.5 GB.

**Assumption.** The software-only tarball is retrieved for DR2 (3-year), DR3 (5-year)
and DR4 (7-year); for DR5 (9-year) both the software-only and the full package are
retrieved. The 1-year code at `/data/map/software/likelihood.tar.gz` is a single
3.3 MB tarball that carries its data with it and is taken whole.

**Reason.** What this task needs from the WMAP likelihood is what it varies and over
what multipole range, and that is in `WMAP_<n>yr_options.F90` and
`WMAP_<n>yr_tt_beam_ptsrc_chisq.f90`, both of which are in the software-only tarball.
The full packages add masks, pixel-space inverse-noise matrices and Gibbs sigma files —
map-level products, and brief §2 says in as many words that this task does not
reanalyse maps. DR5 is taken in full anyway so that the last WMAP vintage, the one the
series hands over to Planck, has its data files on disk if an N count needs to be read
from a file rather than from an ℓ range.

**Consequence if wrong.** If Phase 7 decides N must be counted from the data files for
every WMAP vintage rather than from the ℓ ranges in the options file, three more
downloads are needed (1.11 + 1.04 + 0.36 GB). They are minutes of work and the URLs are
in the download log's notes.

---

## A18 — The WMAP baseline chain is the WMAP-data-alone ΛCDM chain of each release

**Question.** LAMBDA publishes chains for dozens of model and dataset combinations per
release. Which one is "the" WMAP vintage in the series table?

**Assumption.** The ΛCDM model fitted to WMAP data alone: DR2 `lcdm_wmap`, DR3
`lcdm_sz_lens_wmap5`, DR4 `lcdm_sz_lens_wmap7`, DR5 `lcdm_wmap9`. Not `+bao`, not
`+h0`, not `+sn`, not `+cmb` (which means ACT and SPT).

**Reason.** The series compares the CMB likelihood of each release against itself over
time. Adding an external dataset changes N as well as P, and does so differently in
different releases, which would make the columns of the series table incomparable while
looking as though they were. The Planck side is treated the same way: the PR3 baseline
already chosen in Phase 1 is a CMB-only combination.

**Consequence if wrong.** If a release's WMAP-alone chain turns out not to be what the
file contains — and the DR3 file name is a live worry, see D10 — Phase 5 records the
vintage as `not reproducible` rather than substituting a combined-dataset chain for it.

---

## A19 — Two small changes to Phase 1's code, and a re-collection of the PR3 store

**Question.** Phase 4 ran two download streams at once and met an archive with no
`.paramnames` in it. Both broke an assumption built into Phase 1's scripts.

**Assumption.** `code/fetch.py` now takes an exclusive `flock` on
`data/.download_log.lock` around the read-modify-write of `download_log.json`, and the
`clik` profile of `code/extract_paramfiles.py` now also collects `names`,
`rename_from`, `rename_to`, `dnames`, `keys` and `default`. The PR3 store was
re-collected under the widened profile so that the two vintages are on identical
footing.

**Reason.** The log is rewritten whole on every fetch, so two concurrent writers lose
each other's entries silently — the failure would show up as a missing provenance row,
which is exactly the kind of gap this project cannot afford to discover later. As for
the profile: the PR2 package ships no `cosmomc/` directory and therefore no
`.paramnames` file at all. The only statement inside it of what the likelihood varies
is the null-separated `names` / `rename_from` / `rename_to` files inside each
foreground component of the `cldf` container. Without them PR2 would have had no
primary parameter record and the vintage would have rested on the paper alone, which
brief §4 forbids.

**Consequence.** `data/paramfiles/planck2018_likelihood_PR3/` now holds 133 files where
the Phase 1 and Phase 3 records say 90. Every one of the original 90 is byte-identical —
the script copies verbatim and re-computes the SHA-256 — and the 43 new ones are the
component name files that were previously skipped. `MANIFEST.json` carries a fresh
`collected_utc`. Nothing that Phase 3 validated depends on this.

---

## A20 — For every Planck vintage, the prior of record is the run's own `.inputparams`

**Question.** A3 fixed this for PR3. Does it hold for PR1 and PR2, where the papers
give explicit prior tables that would be easier to read?

**Assumption.** Yes, and without exception. The papers' prior tables are recorded in
`results/vintage_sources_2026-09-08.json` as the release's own declaration, and they are
quoted in the draft as such, but every σ_prior that enters the Phase 6 classification
comes from the chain directory of the run being classified.

**Reason.** The two Planck 2013 papers do not agree, and for a good reason that would
still have produced a wrong answer. Planck 2013 XV Table 5 gives τ a Gaussian prior
(0.088 ± 0.015); Planck 2013 XVI Table 1 gives τ a uniform prior [0.01, 0.8]. Both are
correct for the run each paper describes — XV explores Planck alone, where nothing in
the data constrains τ, and XVI's baseline is Planck+WP, where the WMAP polarisation
likelihood does. Taking the likelihood paper's table would have made τ come out
`supplied` in Phase 6 for a reason with nothing to do with the baseline run. The same
two papers also give A^CIB_143, A^tSZ and A^kSZ different flat ranges, which under A9
(σ_prior = (b−a)/√12 for a flat prior) feeds straight into the classification.

**Consequence if wrong.** If a vintage's chain directory does not ship an
`.inputparams` — PR1 predates that convention and this has to be checked, not assumed —
that vintage's prior widths are taken from its `.ranges` alone, the paper's table is
recorded beside them, and any parameter where the two disagree is named in the draft.

---

## A21 — The `plik_lite` question is answered from the published parameter tables, not
by downloading the full grid

**Question.** Brief §5's second measurement wants the six parameters' uncertainties with
the nuisances held fixed. The strongest form of that is a published `plik_lite` chain.
Phase 3 established there is none in `COM_CosmoParams_base-plikHM_R3.01.zip` and asked
Phase 4 to fetch one. The only PR3 product that could contain one is
`COM_CosmoParams_fullGrid_R3.01.zip`, 11 805 855 817 B.

**Assumption.** `COM_CosmoParams_parameter-tables_R3.01.zip` (131 400 769 B) is fetched
instead. It holds the published `.margestats` and `.likestats` for the whole grid, so it
settles whether a nuisance-fixed baseline run exists in the release at all, and if one
does it carries that run's marginalised σ for the six — which is the number the second
measurement needs.

**Reason.** 11.8 GB does not fit the remaining 31 GB of disk once unpacked, and at the
PLA's observed 0.6 MB/s it is about five hours of transfer. The parameter-tables product
is 1% of the size and answers the question that decides whether the large download is
worth making.

**Consequence if wrong.** If the tables show a `plik_lite` run exists and its margestats
are not enough — for instance because Phase 6 wants the full posterior rather than the
published width — the full grid has to be fetched, and Phase 6 must budget for it rather
than fall back to METHOD §5.6.3 by default. Phase 4 states which of the two it is.

---

## A22 — No paper request was made in Phase 4 either, and this is the reason

**Question.** Brief §4 requires one `tools/papers.py request` call per phase listing
everything the phase could not obtain, and §10 says an unretrieved source that was never
asked for is an error rather than a limitation. Phase 4 is the phase that reads six
releases' likelihood papers. Was anything unobtainable?

**Assumption.** No request call was made, because every paper the phase needed came down
from arXiv and was verified. Sixteen PDFs are in `data/papers/`, each checked by reading
its own first page for the title and its own margin stamp for the arXiv version:

Planck 2015 XI (1507.02704v3), Planck 2015 XIII (1502.01589v3), Planck 2013 XV
(1303.5075v2), Planck 2013 XVI (1303.5076v3), Spergel 2003 (astro-ph/0302209v3),
Hinshaw 2003 (astro-ph/0302217v1), Verde 2003 (astro-ph/0302218v3), Spergel 2007
(astro-ph/0603449v2), Page 2007 (astro-ph/0603450v2), Hinshaw 2007 (astro-ph/0603451v2),
Dunkley 2009 (0803.0586v2), Komatsu 2009 (0803.0547v2), Larson 2011 (1001.4635v2),
Komatsu 2011 (1001.4538v3), Bennett 2013 (1212.5225v3), Hinshaw 2013 (1212.5226v3),
alongside the two Phase 1 retrieved.

Three of these — Hinshaw 2003, Hinshaw 2007 and Page 2007 — are not named in brief §4
and were fetched because the brief's §10 rule is to read *each release's own likelihood
paper*, and for WMAP1 and WMAP3 the likelihood and power-spectrum description is in those
rather than in the parameter papers.

**Reason.** A request is for a source that could not be obtained. There is none. The one
thing this phase could not retrieve is not a paper at all: the WMAP 1-year MCMC chains do
not exist as a public product (D8), and `papers.py` is the literature channel — its
register is a list of papers, and putting a data product into it would make that register
mean two different things. The WMAP1 chain gap is recorded in `DISCREPANCIES.md` and in
the state file instead, with the statements it makes `not reproducible` named there.

**Consequence if wrong.** If a later phase finds it needs a paper this one should have
seen — most plausibly a WMAP3 or WMAP5 supporting paper for a detail of the beam
covariance — that phase makes the request, and the affected statement is labelled
`not reproducible` until it arrives. Nothing in Phases 5 to 7 is planned around a paper
that is not already on disk.

---

## A23 — The PR1 `lowlike` package was abandoned mid-transfer, and why that is safe

**Question.** The PLA throttled hard partway through this phase — from roughly 750 kB/s
at the start to about 30 kB/s per connection with several streams open, and it was
truncating large transfers repeatedly (D15). Five products still had to come down.
`COM_Data_Likelihood-lowlike_R1.10.tar.gz` is 486 426 096 B, the largest of them, and at
the observed rate it would have taken several hours while competing with the products the
phase actually turns on.

**Assumption.** It was stopped, its partial file deleted, and it is not retrieved. The
four kept are, in order of value per byte: the PR2 baseline chains
(`COM_CosmoParams_base-plikHM-TT-lowTEB_R2.00.tar.gz`, 49 MB, the combination Planck 2015
XIII headlines), the full PR2 chain grid (`COM_CosmoParams_base-plikHM_R2.00.tar.gz`,
435 MB, which adds the TT,TE,EE combinations), the PR3 parameter tables (131 MB, which
answers A21), and the PR1 high-ℓ CAMspec likelihood (389 MB).

**Reason.** Everything this task needs from `lowlike` is already on disk and stated twice
over. The release's own README, retrieved and stored verbatim as
`data/paramfiles/planck2013_likelihood_PR1/README`, says of `lowlike_v222.clik`: "TE, EE,
BB / lmax = 32 / no extra parameters". A component with no extra parameters contributes
nothing to P, and its ℓ range — the only thing it contributes to N — is stated there and
again in Planck 2013 XV. Downloading half a gigabyte to confirm a zero was the worst of
the four trades available.

**Consequence if wrong.** If Phase 7 decides N for the PR1 low-ℓ polarisation must be a
pixel count rather than a multipole count, that number is inside the package and the
package is not on disk. The N convention would then be stated as `not reproducible` for
that one component of that one vintage, or the product fetched — it is one `fetch.py`
call with the file id in `data/pla_cosmology_catalogue_2026-09-08.csv`. Note also that
`lowlike` is the WMAP9 polarisation likelihood wearing a Planck name (README, and the
same fact appears in `results/vintage_sources_2026-09-08.json`), so the WMAP9 full data
package that *is* on disk holds the same polarisation data under its own name.

---

## A24 — What in a `param[...]` line says the parameter was varied

**Question.** A4 fixed the rule from the Planck 2018 files: one value on the right-hand
side means fixed, five mean sampled, and A4 instructed this phase to confirm it name by
name rather than take it on trust. The Planck 2013 run writes
`param[omegak] = 0 0 0 0 0` — five values for a parameter it holds at zero.

**Assumption made.** A name is varied if and only if its `param[...]` line carries a
lower and an upper bound that differ. The count of values on the line decides nothing.
Implemented as `paramfiles.param_line_is_sampled`.

**Reason.** It is the rule that reads both distributions correctly, and it agrees with
the independent record in each: under it the 2018 run has 27 varied names and its
`.paramnames` has exactly 27 unstarred lines, and the 2013 run has 20 varied names
against 20 unstarred lines. The 2013 file additionally sets the two proposal widths to
zero on every fixed line, which is the same statement made twice.

**Consequence if wrong.** Under A4's rule as literally written, Planck 2013 would have
55 sampled parameters instead of 20 — curvature, `w`, the neutrino sector, the helium
fraction, the reference calibration and 19 beam eigenmodes all counted as fitted. That
is the single largest error available in this task and it would have gone into the
series table as parameter proliferation. Recorded as D18.

---

## A25 — Beam eigenmodes held at zero go to column B, not to F1

**Question.** METHOD §3.3 says a beam eigenmode counts in P_full if the run sampled it
*or fixed it at a chosen value*, and says in the next bullet that eigenmodes marginalised
analytically into the covariance count nothing and are reported in column B. Planck 2013
holds 19 of its 20 eigenmode amplitudes at zero. Both bullets appear to apply.

**Assumption made.** They go to column B. P_full(PR1) counts the one sampled mode
`bm_1_1` and not the other 19.

**Reason.** The second bullet is about this exact case and the release says so: Planck
2013 XV footnote 7 p. 12 states that one eigenmode is sampled, "all other eigenmodes
being internally marginalised over". Their zero in `.inputparams` is not a value chosen
for a quantity in the model; it is the switch that hands the quantity to the covariance
matrix. Counting them as fixed parameters would make Planck 2013 look like it had
19 more numbers than Planck 2015, which handles the same uncertainty the same way and
does not list the modes at all — the migration artefact METHOD §3.3 was written to stop.

**Consequence if wrong.** P_full(PR1) rises from 24 to 43 and the 2013→2015 step in the
series becomes a fall of 22 rather than a rise, entirely from bookkeeping. Column B
carries the 19 either way, so a reader who disagrees can add them.

---

## A26 — Class H is enumerated under a stated convention and reported in its own column

**Question.** METHOD §3.2 requires hard-coded pipeline numbers to be counted in P_full
"where a shipped file documents them", and does not say where the line falls. Almost any
number in a configuration file could be argued in.

**Assumption made.** Class H is: the two ℓ-range endpoints of each likelihood component
the run used, the pivot scale at which n_s and the amplitude are defined, any stated
binning or mode count, and the hard bounds the run imposes on a derived parameter
(`H0_min`, `H0_max`). Applied identically to every vintage. Each entry is listed by name
and value with the file it came from. P_full is reported twice, with and without H.

**Reason.** These are choices that change the answer and that no parameter file exposes,
which is what class H is for; excluded are the Boltzmann solver's accuracy settings,
which METHOD §2 puts outside the boundary, and the data themselves. Reporting P_full
both ways lets a reader who rejects the convention read the number they want without
recomputing anything.

**Consequence if wrong.** The H column moves by a few units per vintage: 4 to 16 across
the series as counted here. Nothing else in the audit depends on it, because H is
additive and separately displayed. The set is a floor in any case — numbers inside the
FITS payload of a `clik` package, a fiducial spectrum entering a covariance or a
point-source flux cut, are not enumerable from the shipped files and are not estimated.

---

## A27 — Each vintage is audited at its own release's headline baseline

**Question.** Planck 2013 and 2015 headline temperature-only combinations; Planck 2018
headlines TT,TE,EE+lowE+lensing. Should the series be equalised — all TT, or all
TT,TE,EE — so that the P column compares like with like?

**Assumption made.** No. Each vintage is audited at the combination its own release
presents as the baseline, and the series table carries the data combination in a column
of its own. The Planck 2015 TT,TE,EE likelihood is audited alongside its baseline so
that the constant-data-content comparison is available too.

**Reason.** METHOD §2 says the boundary is stated per vintage and not moved between
vintages to make the series smoother, and §3.5 forbids harmonisation. Equalising would
also mean auditing runs that the releases themselves do not treat as their result.

**Consequence if wrong.** Part of the rise from 20 varied parameters in 2013 to 27 in
2018 is polarisation and lensing data being added, not parameters multiplying at fixed
data. That has to be said wherever the series appears, and it is said in
`results/PARAMETER_TABLES.md` §1 and must be said in the draft. If it is not said, the
table is misleading, which is a worse failure than the alternative convention would have
been.

---

## A28 — Where the F-subdivision has no cell, F2 is the residual and the case is named

**Question.** METHOD §3.2 divides fixed parameters into F1 (from an external measurement
or estimate), F2 (from theory within the model) and F3 (the value that states the
boundary). `deltazrei = 0.5`, the width of the tanh reionisation transition, is none of
the three: it follows from no calculation, no measurement, and switches nothing off.

**Assumption made.** F2 is the residual cell, and every parameter placed there by
residue is named with its actual provenance in the "source" column. Three cases:
`deltazrei` (a modelling convention, CosmoMC's default, no stated source), `nnu = 3.046`
(a neutrino-decoupling calculation, genuinely F2), `mnu = 0.06` (a chosen minimal mass
under an assumed normal hierarchy, informed by oscillation measurements — arguably F1).

**Reason.** The alternative is a fourth class invented after the fact, which METHOD is
frozen against. Placing them in F2 keeps them inside P_full, which is the substantive
question; the label is cosmetic and the source column carries the truth.

**Consequence if wrong.** Between F1 and F2 nothing moves: both count in P_full and the
totals are unchanged. Only the split 26/3 at Planck 2018 and 1/3 at Planck 2013 would
be redrawn. `mnu` is the one that could reasonably be argued into F3 instead, since
Σm_ν is an extension parameter in Planck's own grid; that would move one unit from
P_full into P_boundary at both Planck vintages. It is not argued there here because F3
is for a parameter switched *off*, and 0.06 eV is not off.

---

## A29 — No `papers.py request` was made in Phase 5 either

**Question.** Brief §4 requires anything that could not be obtained to be requested in
the phase that needed it. Phase 5 needed the Planck 2015 baseline chain and did not have
it.

**Assumption made.** No request was filed. The gap is recorded in the state file and in
D19 with the exact PLA file id and byte count, so that one `fetch.py` call retrieves it.

**Reason.** `tools/papers.py request` takes `title|DOI`, and the missing item is a data
product with a PLA file id, not a paper. Filing it would mean inventing an identifier for
the literature register, which is the one thing that register exists to prevent. Every
paper Phase 5 needed was already on disk from Phase 4, and no paper substitutes for the
missing file: A20 fixes the prior of record as the run's own `.inputparams` and forbids
reading a paper's prior table in its place, so a paper request would not close the gap
even if it succeeded.

**Consequence if wrong.** The principal does not see the outstanding item in the
literature register. It is stated instead in `shared/state/T003.md` under open items and
in D19, where a phase that needs it will meet it.

---

## A30 — For Planck 2013 the prior of record includes the Gaussians CAMspec applies
## internally, which narrows A20 rather than reversing it

**Question.** A20 fixed the prior of record for every Planck vintage as the run's own
`.inputparams`, with a good reason: the two Planck 2013 papers give τ different priors
because they describe different data combinations, and taking a paper's table would have
made τ come out `supplied` for a reason having nothing to do with the baseline run. But
Planck 2013 XV Table 6 (PDF p. 13 of arXiv:1303.5075) documents Gaussian priors for
`cal0` (1.0006 ± 0.0004), `cal2` (0.9966 ± 0.0015) and the beam eigenmode amplitudes
`bm_1_*` (0 ± 1) that the run's `.inputparams` does not carry at all. Under A20 read
literally, all three are flat-prior parameters and `cal0` comes out `determined` with
r = 0.034.

**Assumption made.** For these three names the prior of record is the paper's Gaussian,
bound against the sampling range under METHOD §5.1's `min` rule. A20 continues to govern
everywhere else and is not reversed: it forbids importing a prior from a paper describing
a *different run*, and Table 6 describes the CamSpec likelihood used by *this* run. The
`.inputparams`-only reading is computed for all three and reported beside the record
reading, in `results/classification_2026-09-08.json` under `config_only_*` and in the
notes column of `results/CLASSIFICATION_TABLES.md`, so the count is available both ways.

**Reason.** The chain settles it and the paper alone would not have. `cal0`'s posterior
is 1.000585 ± 0.000397 against a prior of 1.0006 ± 0.0004: the width is 99.4 % of the
prior width and the mean sits 0.04 prior-σ from the prior centre — which is *not* the
run's own starting value of 1.0, so nothing in the configuration could have put it there.
`cal2` is 0.996431 ± 0.001373 against 0.9966 ± 0.0015, 0.11 prior-σ from centre. The
prior was applied; CosmoMC simply is not where it was applied, because CAMspec is a
native module that adds its own prior terms rather than a `clik` file driven by the
`.ini`. The general lesson is the one D24 records: a CosmoMC `.inputparams` is a complete
prior specification only for likelihoods that do not apply priors of their own, and
whether a given one does has to be checked rather than assumed.

**Consequence if wrong.** If Table 6 does not describe the released run, three of Planck
2013's fourteen nuisance parameters move: `cal0` and `cal2` from `supplied` back to
`determined`, `bm_1_1` from `partial` to `determined`. The R1 counts would read
determined 7, partial 2, floating 5, supplied 0 instead of determined 4, partial 3,
floating 5, supplied 2. Both are printed. Nothing else in the task depends on it: the
parameter *count* is unaffected, and the second measurement uses no prior at all.

---

## A31 — METHOD §5.6's item 3 is unusable at 21 nuisance dimensions, and the Gaussian
## conditional is added as item 4

**Question.** METHOD §5.6 fixed an order of preference for the second measurement.
Item 1 (a published chain with the nuisances not varied) is not held: the `plik_lite`
baseline chain lives in a PLA product this project could not retrieve. Item 2
(importance reweighting) requires evaluating `clik`. Item 3 is the sample slice: the
weighted sd of each cosmological parameter over the chain samples whose nuisances all
lie within a fixed distance of their best fit. What happens when item 3 is run?

**Assumption made.** Item 3 was run, at three slab rules and seven thresholds each, and
the retained weight is printed for every one. It has no usable window: thin enough to
mean *fixed* retains 0–22 samples, and thick enough to have samples returns a width
within 0.2 % of the marginal one. An item 4 is therefore added and used — the Gaussian
conditional, C_cond = C_cc − C_cn C_nn⁻¹ C_nc, on the chain's own weighted covariance.

**Reason.** The two estimate the same quantity. The target of item 3 is
p(θ | ν = ν̂, d), and for a joint posterior the conditional at ν = ν̂ is proportional to
L(θ, ν̂)·π(θ) — exactly the posterior of a run with the nuisances fixed there. Item 3
estimates that conditional with a slab of finite thickness; item 4 estimates it with a
Gaussian fit and no slab. The approximation moved from *slab thickness* to *Gaussianity*,
and Gaussianity is the one that can be checked: the chain's weighted covariance
reproduces the covariance matrix the release ships with the chain to 7.8 × 10⁻⁵ on the
diagonal and 1.2 × 10⁻⁴ on the correlations at Planck 2018, and to 4.0 × 10⁻⁵ and
1.0 × 10⁻⁴ at Planck 2013. The result keeps METHOD §5.6's `indicated` label and the
sentence reporting it says what the estimator is, not a footnote.

**Consequence if wrong.** If the posterior is materially non-Gaussian in the
cosmological–nuisance block, the ratios σ_fixed/σ_marginal are biased by an amount not
estimated here. The direction is not predictable from the chain alone. What would settle
it is item 1 — a `plik_lite` baseline chain — which is one `fetch.py` call away whenever
the PLA serves the product, and which would turn an `indicated` result into a direct
comparison of two published runs.

---

## A32 — The WMAP A_SZ prior range is inferred from the chain's support, and everything
## drawn from it carries the label

**Question.** WMAP 3/5/7/9-year each sample exactly one non-cosmological parameter,
A_SZ. Their chains give a posterior width. No WMAP release distributes the sampler
configuration — the chains' `logfile.txt` line 1 names `../../Inifile/Params/lcdm.ini`,
which LAMBDA does not ship, and a search of all four likelihood-code distributions for a
prior on A_SZ returns nothing. So σ_prior cannot be read from a file.

**Assumption made.** The prior is taken to be flat on [0, 2] and every number that
follows is labelled `indicated`, never `read`. The evidence is the chain's own support,
which at the four vintages runs [0.00003, 1.99995], [0.00026, 1.99997], [0.00022,
1.99985] and [0.00000, 2.00000] — both ends approached to within 3 × 10⁻⁴ of 0 and 2.

**Reason.** The alternative is to report no ratio for any WMAP vintage, and that would
throw away a real and checkable measurement: the posterior mean sits at 0.97–1.04, the
midpoint of the inferred range, and the width at 0.573–0.577 against 2/√12 = 0.5774. A
posterior that fills its box, centres on the box's midpoint and reproduces the uniform
standard deviation to three digits is a parameter the data said nothing about, and that
statement survives any plausible error in the box's edges. What it does *not* survive is
being presented as read from a file, which is why it is not.

**Consequence if wrong.** If the range were, say, [0, 5], r would fall from 0.99 to 0.40
and A_SZ would read `partial` rather than `floating` at every WMAP vintage. The chain
support rules that out — no sample exceeds 2.00000 in 1.3 million draws at the 9-year
vintage — but the reader is given the support and the inference so as to be able to check
it, and no WMAP row enters any count that is presented as complete.

---

## A33 — The counting unit of N1 for a per-multipole or pixel-based likelihood

**Question.** METHOD §4 defines N1 as "the number of numbers the likelihood compares
against theory", and says that for a per-multipole likelihood it is "the number of
multipoles covered". Three components in this series are not bandpower likelihoods and
constrain more than one spectrum at once: Planck 2015's `lowl_SMW_70_dx11d...`
(`bflike_smw`, a pixel-based T, Q, U likelihood at ℓ ≤ 29), Planck 2013's `lowlike_v22`
(TE, EE, BB to ℓ = 32), and the WMAP low-ℓ polarisation likelihood (TE, EE, BB for
ℓ < 24). "The number of multipoles covered" is ambiguous for these: 28 or 4 × 28.

**Assumption made.** The unit is the **(spectrum type, multipole) pair**. Planck 2015's
low-ℓ likelihood therefore contributes 4 × 28 = 112, Planck 2013's `lowlike_v22`
contributes 3 × 31 = 93, and each WMAP vintage from 3-year on contributes 22 for EE and
22 for BB beyond its TT and TE ranges.

**Reason.** It is the reading that makes the low-ℓ components commensurable with the
high-ℓ ones, where a bandpower is unambiguously one (spectrum, bin) pair, and a series
counted under two different units in its two halves is not a series. The alternative —
counting a joint T, Q, U likelihood as 28 because it spans 28 multipoles — would make a
likelihood that constrains four spectra count the same as one that constrains one.

**Consequence if wrong.** Small and bounded, and printed: dropping the BB terms removes 44
of 2042 at WMAP 9-year (2.2 %), 28 of 877 at Planck 2015 (3.2 %) and 31 of 7245 at Planck
2013 (0.4 %). It changes no ordering in the series and no statement in the paper. The
per-spectrum breakdown is in `results/n_counts_2026-09-09.json` so a reader can subtract
whichever terms they reject.

---

## A34 — A11's closing sentence about N/P is wrong, and this is the correction

**Question.** A11 fixed N1 as the field's preferred convention and closed with:
"N/P remains three to four orders of magnitude either way, and no argument in the paper
turns on which is chosen." METHOD §1's pre-registered expected outcome says the same:
"N exceeds P by three or four orders of magnitude on any defensible convention." Phase 7
computed the ratios. Both sentences are false.

**What the numbers are.** At Planck 2018, against P_full = 56: N2/P = 12.1,
N1/P = 42.0, N1 at multipole resolution / P = 409, N3/P = 2.6 × 10⁵. Against
P_field = 6: N1/P = 392. The span across the reported conventions is 4.3 orders of
magnitude, and under N1 — the convention A11 itself designated as the field's — the ratio
is about 42, between one and two orders, not three or four.

**Assumption made.** A11's *choice* stands: N1 remains the preferred convention and the
four conventions are still reported side by side. Only its closing factual claim is
withdrawn, here, in writing, rather than quietly. The paper reports the ratio under every
convention and states its span.

**Reason.** The clause was an expectation recorded before the computation, which is what
METHOD §1 is for; an expectation that turns out wrong is reported as wrong. The second
half of A11's sentence — that no argument turns on which convention is chosen — does
still hold, because nothing in this work infers anything from N/P beyond arithmetic.

**Consequence if wrong.** None downstream: no result depends on the withdrawn clause. What
it costs is the pre-registration's own credibility on this point, which is the price of
having made a prediction, and the finding is more useful for having been predicted wrongly
than it would have been unpredicted.

---

## A35 — Planck 2013's N is read from the release's papers, not from its likelihood file

**Question.** METHOD §4 requires the multipole ranges to come from the run's own
configuration and the likelihood files, with the file winning over the prose.
`COM_Data_Likelihood-CAMspec_R1.10.tar.gz` could not be retrieved from the PLA (D19), and
neither could the PR1 `commander` and `lowlike` data products, so for this one vintage
there is no file to read.

**Assumption made.** The Planck 2013 multipole ranges are taken from Planck 2013 XV
Table 4 (100 × 100: 50–1200, 143 × 143: 50–2000, 143 × 217 and 217 × 217: 500–2500) and
from the README of `COM_Code_Likelihood-v1.0_R1.10.tar.gz` (`commander_v4.1_lm49`: TT to
ℓ = 49; `lowlike_v22`: TE, EE, BB to ℓ = 32). Every N for the vintage is labelled
`indicated`, and the label is attached for this reason and no other.

**Reason.** The alternative is to leave the 2013 column empty, and 2013 is the vintage
that joins WMAP to Planck in the series. The ranges are stated by the release's own
likelihood paper in a table whose purpose is to state them, and the chain's
`.inputparams` independently confirms the identity of all three components
(`likefile = %DATASETDIR%camspec/like_v6.2TNdust`, `clik_data_commander =
commander_v4.1_lm49.cldf.clik`, `clik_data_lowlike = lowlike_v22.cldf.clik`), so what is
missing is the ranges, not the identification.

**Consequence if wrong.** If Table 4's ranges are not the ranges the distributed
`like_v6.2TNdust` applies, N1 for 2013 is wrong by however much they differ, and the 2013
row of the series moves. Nothing else in the paper depends on it. The check that would
settle it is one `fetch.py` call whenever the PLA serves the product.

---

## A36 — Planck 2015's baseline low-ℓ likelihood is taken to be lowTEB

**Question.** The PR2 chains were not retrievable, so no `.likelihoods` file says which
low-ℓ object the `plikHM_TT_lowTEB` baseline used. The retrieved `plc_2.0` package ships
two candidates: `commander_rc2_v1.1_l2_29_B.clik` (TT only, ℓ = 2–29) and
`lowl_SMW_70_dx11d_2014_10_03_v5c_Ap.clik` (`bflike_smw`, ℓ = 2–29).

**Assumption made.** The baseline's low-ℓ component is the `bflike_smw` object, counted as
TT, TE, EE and BB over ℓ = 2–29 under A33. The Commander-only reading is computed and
printed beside it.

**Reason.** Planck 2015 XI states it: lowTEB is "a standard joint pixel-based likelihood
including both temperature and polarization for multipoles ℓ ≤ 29", and its table of
dataset names gives "lowTEB — Low-ℓ temperature-plus-polarization likelihood". A
temperature-only Commander object is what the release calls `lowT`, not `lowTEB`.

**Consequence if wrong.** The 2015 total N1 falls from 877 to 793, an 11 % change in one
row, and the high-ℓ part of that row — 765 of the 877 — is unaffected either way. Both
numbers are in `results/n_counts_2026-09-09.json`.

---

## A37 — A fifth N column, at multipole resolution, is added beside METHOD's four

**Question.** METHOD §4 defines N1 on "the data vector actually used", which for
Planck 2015 and 2018 is binned into bandpowers and for every earlier release is not. Read
literally down the series, N1 falls from 7245 in 2013 to 877 in 2015 — an artefact of
Planck's decision to bin, not a change in the sky or in the measurement.

**Assumption made.** A fifth column is reported: N1 at multipole resolution, computed for
the Planck bandpower likelihoods by summing the multipole span of every cross-spectrum
that survives the cuts, and equal to N1 for every other release because they were never
binned. METHOD's four conventions are unchanged and are all still reported; this is an
addition, not a substitution, and the primary N1 column stays exactly as METHOD defines
it.

**Reason.** A series computed under conventions that differ between its rows is not a
series. The added column is also the one that can be checked against a published number:
its coadded form for Planck 2018 is 2479 + 1967 + 1967 = 6413, which is the Ndof of the
"TTTEEE, coadded, unbinned" row of Planck 2018 V Table 20.

**Consequence if wrong.** The two columns disagree about the direction of the trend in N
across the series, so a reader who rejects the added column reads the growth of N from
2003 to 2018 as ×1.7 rather than ×17.0, against ×9.3 for P_full. Both are printed and the
reason they differ is stated in the caption of the table where they appear. This is the
one place in the paper where a convention changes a qualitative statement, and it is
labelled there.

---

## A38 — No `papers.py request` was made in Phase 7 either

**Question.** Brief §4 requires anything a phase cannot obtain to be requested in that
phase, once, listing everything.

**Assumption made.** No request was filed. Phase 7 needed five sources and had all five on
disk: Planck 2018 V (arXiv:1907.12875) for Tables 13, 16 and 20 and the Plik lite data
vector; Planck 2018 VI (arXiv:1807.06209) for its low-ℓ TT data-point count; Planck 2015
XI (arXiv:1507.02704) for Table 16 and the definition of lowTEB; Planck 2013 XV
(arXiv:1303.5075) for Table 4; and Spergel et al. 2003 (arXiv:astro-ph/0302209) for the
1-year degrees-of-freedom cross-check.

**Reason.** A request is for a source that could not be obtained. The one thing Phase 7
could not obtain is a *data product*, not a paper —
`COM_Data_Likelihood-CAMspec_R1.10.tar.gz` and the PR2 baseline chains — and those are
recorded in D19 and A35 and are already on the standing list of PLA products the archive
would not serve. Filing a paper request for them would misdirect the principal's effort.

**Consequence if wrong.** If a paper existed that would settle A35's multipole ranges more
directly than Planck 2013 XV Table 4 does, not asking for it leaves the 2013 row
`indicated` when it could have been `demonstrated`. No other statement is affected.
