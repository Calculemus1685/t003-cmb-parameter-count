# Discrepancies

Every deviation between sources, its search protocol, and its status. Phase 1 entries
are observations about the retrieved files, recorded where they were found. None of them
is resolved here — resolving them is Phase 5's and Phase 6's work — but each is written
down now so that a later phase does not meet it as a surprise and quietly pick a side.

Status vocabulary: `open` / `resolved` / `not reproducible` / `benign`.

---

## D1 — The shipped prior file is headed with the wrong likelihood version

**Observed.** `plc_3.0/hi_l/plik/plik_recommended_priors.txt` line 1 reads
`# Priors recommended for plik v21`. The likelihood shipped alongside it in the same
package is `plik_rd12_HM_v22_TT.clik` and `plik_rd12_HM_v22b_TTTEEE.clik`, and the
CosmoMC include is named `plik_v22_priors.ini`.

**Search protocol.** Read the file verbatim; compared its dust and calibration central
values against `batch3/plik_v22_priors.ini` in the same package.

**Assessment.** The numbers themselves agree between the v21-headed prose file and the
v22 `.ini` (e.g. `gal545_A_100 = 8.6 ± 2` against `prior[kgal100]=8.6 2`). The header
appears to be a stale line rather than a substantive mismatch.

**Status:** `benign`, but not used as a source. Phase 5 and Phase 6 take prior values
from the run's `.inputparams`, which carries no version ambiguity.

---

## D2 — The prose prior file and the CosmoMC include disagree about the polarisation
calibrations

**Observed.** `plik_recommended_priors.txt` states, of `calib_100P`, `calib_143P`,
`calib_217P`: "the P calib factor should always be set to the central values of the
prior", and lists them with no uncertainty. `plik_v22_priors.ini` nevertheless contains
`prior[calEE0]=1.021 0.01`, `prior[calEE1]=0.966 0.01`, `prior[calEE2]=1.040 0.01`,
which reads as a Gaussian prior of width 0.01 on each — i.e. as though they were varied.

**Search protocol.** Read both files; then read `plik_rd12_HM_v22b_TTTEEE.ini`, which
sets `param[calEE0]=1.021`, `param[calEE1]=0.966`, `param[calEE2]=1.04` — single values,
which under the CosmoMC convention (ASSUMPTIONS A4) means held fixed.

**Assessment.** Settled from the baseline run's own `.ranges` file, which gives all three
an identical lower and upper bound:

    calEE0    0.1021000E+01   0.1021000E+01
    calEE1    0.9660000E+00   0.9660000E+00
    calEE2    0.1040000E+01   0.1040000E+01

A row whose two bounds coincide is a parameter held fixed. The three polarisation
calibrations are therefore fixed at 1.021, 0.966 and 1.040, the prose file is right, and
the `prior[calEE0..2]` lines in `plik_v22_priors.ini` never bind. The `.ini` file is
misleading read on its own; the run's own files are not.

**Status:** `resolved`. The three are fixed-but-chosen numbers of the kind RUBRIC §1.2
counts, and Phase 5 places them in the table on that basis rather than as sampled
parameters with a 0.01 prior.

---

## D3 — Two parameters share a single prior on their linear combination

**Observed.** The baseline run's `.inputparams` lines 163–165 read

    linear_combination[SZComb] = aksz asz143
    linear_combination_weights[SZComb] = 1 1.6
    prior[SZComb] = 9.5 3

`SZComb` appears in neither `.paramnames` nor `.ranges`.

**Search protocol.** Grepped `.inputparams`, `.paramnames` and `.ranges` for the name.

**Assessment.** `SZComb` is not a sampled parameter; it is a derived combination
`a_kSZ + 1.6 a^{tSZ}_{143}` carrying a Gaussian prior of 9.5 ± 3. Two sampled parameters
are therefore constrained jointly and neither has an individual σ_prior.

**Status:** `open`, assigned to Phase 6. The σ_post/σ_prior classification of brief §5
has no well-defined per-parameter σ_prior for `aksz` and `asz143`, and the method must
say what it does about them rather than silently assigning one.

---

## D4 — The TTTEEE likelihood shipped is `v22b`, not `v22`

**Observed.** The task brief names `plik_rd12_HM_v22_TTTEEE`. The archive ships
`hi_l/plik/plik_rd12_HM_v22b_TTTEEE.clik`, while the TT-only likelihood beside it is
`plik_rd12_HM_v22_TT.clik` with no `b`. The parameter-name file for the joint likelihood
is nevertheless called `plik_rd12_HM_v22_TTTEEE.paramnames`, without the `b`.

**Search protocol.** Listed the archive; read the baseline run's `.likelihoods` file,
which names `plik_rd12_HM_v22b_TTTEEE` as the high-ℓ component actually used; read
`batch3/plik_rd12_HM_v22b_TTTEEE.ini`, which points `clik_data_plik` at the `v22b` clik
file and `clik_params_plik` at the `v22`-named `.paramnames`.

**Assessment.** The `b` distinguishes the data file, not the parameter set; one
`.paramnames` serves both. The run used `v22b`. No inconsistency, but the naming is a
trap for anyone matching files by version string.

**Status:** `benign`, recorded so that no later phase reports a missing `v22_TTTEEE.clik`.

---

## D5 — An `.ini` path points into a directory that does not exist in the package

**Observed.** `batch3/plik_rd12_HM_v22b_TTTEEE.ini` sets
`clik_data_plik=%DATASETDIR%clik_14.0/hi_l/plik/plik_rd12_HM_v22b_TTTEEE.clik`. The
package ships that file under `plc_3.0/hi_l/plik/`, not under `clik_14.0/`.

**Search protocol.** Listed the archive tree for any `clik_14.0` directory; none exists.

**Assessment.** A path from the collaboration's internal layout, left in the released
`.ini`. It affects only someone rerunning CosmoMC, which this task does not do.

**Status:** `benign`.

---

## D6 — An `INCLUDE` target is absent from the release

**Observed.** `batch3/plik_v22_priors.ini` contains `INCLUDE(planck_calibration.ini)`.
No file of that name is anywhere in `COM_Likelihood_Data-baseline_R3.00.tar.gz`.

**Search protocol.** `find` over the whole extracted tree for the name; then retrieved
the file from the CosmoMC source tree
(`raw.githubusercontent.com/cmbant/CosmoMC/master/batch3/planck_calibration.ini`, 66
bytes, logged in `data/download_log.json`); then compared it against the baseline run's
own `.inputparams`.

**Assessment.** The file holds exactly two lines, `param[calPlanck]=1 0.9 1.1 0.002
0.0005` and `prior[calPlanck]=1 0.0025`. Both appear verbatim in the baseline run's
`.inputparams` at lines 102 and 150. The gap in the archive is therefore closed by the
run's own record, and the GitHub copy is provenance rather than evidence
(ASSUMPTIONS A5).

**Status:** `resolved`. The absolute calibration parameter `A_planck` / `calPlanck` is
sampled over [0.9, 1.1] under a Gaussian prior of 1 ± 0.0025.

---

## D7 — The chain-versus-published-table validation: verdict `match`

Brief §4 makes this comparison mandatory before any counting, and METHOD §6.3 requires
the verdict to be recorded here whether it passes or fails. It passed.

**What was compared.** The marginalised mean and standard deviation of the six sampled
cosmological parameters of `base_plikHM_TTTEEE_lowl_lowE_lensing`, from the four chains
concatenated (25 225 rows, total weight 57 848; no burn-in re-cut, because
`.properties.ini` records `burn_removed=T`; no thinning), against Planck 2018 VI
(arXiv:1807.06209v4) **Table 1, page 15, column `Plik [1]`** — the marginalised mean and
68% error, not the `Plik best fit` column beside it. The published values were
transcribed by hand into `results/published_table_2018VI.json` and checked against the
rendered page, not taken from memory. Table 2's TT,TE,EE+lowE+lensing column carries the
same numbers for all nine parameters and served as a cross-check.

**Structural preconditions (METHOD §6.5), all re-read from the run's own files.**
`.likelihoods` names the four intended components in order; `.properties.ini` gives
`burn_removed=T`; `.converge_stat` gives R − 1 = 0.01134525; `.paramnames` has 94 lines
and each of the four chains has 96 columns, i.e. 96 = 2 + 94. All four pass.

**Result.** Code: `code/validate_chain.py`. Full output with per-chain figures and input
SHA-256s: `results/chain_validation_2018_baseline.json`.

| Parameter | Published (2018 VI Table 1) | Chain, mean ± weighted sd | \|Δμ\|/tol_μ | \|Δσ\|/tol_σ |
|---|---|---|---|---|
| Ω_b h²      | 0.02237 ± 0.00015 | 0.0223732 ± 0.00014575 | 0.16 | 0.34 |
| Ω_c h²      | 0.1200 ± 0.0012   | 0.119994 ± 0.0011782   | 0.04 | 0.20 |
| 100θ_MC     | 1.04092 ± 0.00031 | 1.040920 ± 0.00031168  | 0.11 | 0.08 |
| τ           | 0.0544 ± 0.0073   | 0.054369 ± 0.0073035   | 0.04 | 0.01 |
| ln(10¹⁰A_s) | 3.044 ± 0.014     | 3.044424 ± 0.014146    | 0.22 | 0.12 |
| n_s         | 0.9649 ± 0.0042   | 0.964889 ± 0.0041538   | 0.02 | 0.18 |
| H₀          | 67.36 ± 0.54      | 67.3599 ± 0.53541      | 0.00 | 0.14 |
| Ω_m         | 0.3153 ± 0.0073   | 0.315284 ± 0.0073293   | 0.02 | 0.07 |
| σ₈          | 0.8111 ± 0.0060   | 0.811142 ± 0.0059880   | 0.06 | 0.03 |

The last two columns are the deviation as a fraction of the METHOD §6.2 tolerance
(mean: 0.1 σ_pub + u_μ/2; width: 0.05 σ_pub + u_σ/2). A value below 1 is inside
tolerance. H₀, Ω_m and σ₈ are reported but do not gate.

**Verdict: `match`.** All twelve gating comparisons are inside tolerance, and the worst
of the twelve uses a third of it. The largest mean deviation is +0.030 σ_pub, on
ln(10¹⁰A_s); every other mean is within 0.021 σ_pub. The chain is the published baseline
and is used without reservation.

**METHOD §6.4 did not trigger.** The rule was to compare the 68% credible half-width
instead of the weighted standard deviation wherever the two differ by more than 5%, with
τ named in advance as the likely case. The two agree to 2.00% for τ (and to 1.4% or
better for the other eight), so the weighted standard deviation is the statistic compared
throughout and no substitution is recorded in the table. Which 68% interval was meant was
left open by METHOD and is fixed by A15; both conventions are in the results file and
neither triggers the substitution.

**Monte-Carlo scale, for context.** The largest deviation of an individual chain's
weighted mean from the pooled mean is 0.10 σ_pub for Ω_b h², 0.07 for Ω_c h², 0.06 for
100θ_MC, 0.08 for τ, 0.06 for ln(10¹⁰A_s) and 0.07 for n_s — i.e. the chain-to-chain
scatter is of the same order as the tolerance on the mean, which is why the tolerance was
set where it was and not tighter.

**Status:** `resolved`. Recorded as the pass required by brief §4.

---

## D8 — The WMAP 1-year MCMC chains are not distributed

**Observed.** LAMBDA's DR1 area has no chain product and no parameters page. Its product
menu `/product/wmap/dr1/m_products.html` contains no occurrence of the word "Markov" and
no link matching `chains`, where the same page for DR3 and DR4 does; DR1's only ΛCDM
product, `/product/wmap/dr1/lcdm.html`, is titled "WMAP DR1 LCDM Theoretical Power
Spectra" and offers six files, all of them best-fit model spectra
(`wmap_lcdm_{bf,pl,ri}_model_yr1_v1.{fits,txt}`).

**Search protocol.** `https://lambda.gsfc.nasa.gov/product/wmap/dr1/parameters.html`,
`parameters_info.html` and `params.html` all return HTTP 404, while the same page exists
for DR2 through DR5. Four plausible chain paths were requested directly and all returned
404: `/data/map/dr1/dcp/chains/wmap_lcdm_wmap1_chains_v1.tar.gz`,
`/data/map/dr1/dcp/chains/`, `/data/map/dr1/dcp/wmap_lcdm_chains.tar.gz`, and
`/data/map/dr1/dcp/params/chains/wmap_lcdm_wmap_chains_v1.tar.gz`. The DR2 pattern that
does work — `/data/map/dr2/dcp/chains/wmap_lcdm_wmap_v2p2.tar.gz`, linked from
`dr2/params/lcdm_wmap.html` — has no DR1 counterpart because DR1 has no `params/` pages.
The product menus of all five releases were compared directly for the strings "Markov",
"Chains" and "parameters.html": DR1 scores zero on all three.

**Assessment.** WMAP1 is the one vintage in the series for which no posterior sample is
public. It is not a retrieval failure and there is nothing to request: the 1-year
release predates LAMBDA's practice of publishing chains, which begins with DR2.

**Consequence, stated now so no later phase has to decide it alone.** WMAP1 still enters
the series table, because both counts it needs can be made without a chain. P comes from
Spergel et al. 2003 p. 4, which names the six sampled parameters and their priors and
states that no nuisance parameter was sampled, and from the likelihood code, which is
retrieved in full. N comes from the ℓ ranges compiled into that code. What cannot be done
for WMAP1 is brief §5 — there is no posterior width, so no σ_post, so no
supplied/determined/floating classification. Every WMAP1 entry in a classification table
is `not reproducible`, and the draft says why in the sentence that reports it.

**Status:** `not reproducible`, for the classification only. P and N are unaffected.

---

## D9 — The WMAP1 TE data file carries 62 multipoles the likelihood does not use, and
one routine in the same file disagrees with the other two about the cut

**Observed.** In `likelihood/compute_likelihood.F` of the 1-year package, three
subroutines declare an ℓ range for the TE data. `common_te_likelihood` (the reader, line
132) has `parameter (d_mapte_ltot=512)`. `compute_mapte_likelihood` (line 481) and
`compute_mapte_fisher` (line 587) both have `parameter (d_mapte_ltot=450)`. The data file
`te_diag.dat` has 511 rows, running from ℓ=2 to ℓ=512.

**Search protocol.** Grepped every occurrence of `d_mapte_ltot` and `tearrsiz` in the
file and mapped each to its enclosing subroutine by line number; counted the rows of
`te_diag.dat` and read its first and last lines to confirm the ℓ column runs 2 to 512.
The equivalent TT constants agree with each other: `tarrsiz=900` in all three places, and
`tt_diag.dat` has 899 rows running ℓ=2 to 900.

**Assessment.** The file is read to ℓ=512 and used to ℓ=450. Verde et al. 2003 (PDF p. 8)
says the TE analysis uses "multipoles 2 ≤ ℓ ≤ 450", so 450 is the intended cut and the
512 is the size of the array the reader fills. Counting the rows of `te_diag.dat` would
give N_TE = 511 where the likelihood uses 449, an error of 14%.

**Independent confirmation that 449 is right.** Spergel et al. 2003 Table 1 (PDF p. 6)
reports χ²_eff/ν = 1431/1342 for the WMAP-only fit. 899 TT multipoles plus 449 TE
multipoles is 1348, and 1348 − 6 = 1342. The published number of degrees of freedom is
exactly N − P with N counted at the used cut and P = 6.

**Status:** `resolved`. N_TE(WMAP1) = 449, ℓ = 2…450. Phase 7 does not count rows in
`te_diag.dat`.

---

## D10 — LAMBDA's WMAP5 baseline model page links a chain file whose name says `snall`

**Observed.** `https://lambda.gsfc.nasa.gov/product/wmap/dr3/params/lcdm_sz_lens_wmap5.html`
— the page for ΛCDM+SZ+lensing fitted to WMAP5 alone — links its Markov chains as
`/data/map/dr3/dcp/params/chains/wmap_lcdm_sz_lens_wmap5_snall_chains_v3p1.tar.gz`.
`snall` in LAMBDA's naming denotes a supernova compilation, which would make it a
combined-dataset chain and not the WMAP-alone one A18 selects.

**Search protocol.** The natural WMAP-alone name
`wmap_lcdm_sz_lens_wmap5_chains_v3p1.tar.gz` was requested at the same path and returns
HTTP 404, so the `snall` file is not one of a pair. The file was retrieved (6 617 480 B)
and its contents are to be read.

**Assessment.** Three possibilities, and the file itself decides between them: the page
links the wrong file; the file name is a mistake; or `snall` here is a build-label that
does not mean what it means elsewhere on the site. Nothing on the page or in the name
settles it, and the page is not evidence about the file.

**Resolution, in this phase.** The file was unpacked and read. Its `chain1/logfile.txt`
line 2 is `../../Inifile/Likes/wmap5+snunion.ini`, its proposal covariance is
`q32_lcdm_wmap5+snall`, and its output path is `.../lcdm+lz/wmap5+snunion/chain1/`. It is
the WMAP5 + Union supernova chain. The page that links it is the WMAP5-alone page, and a
separate page `dr3/params/lcdm_sz_lens_wmap5_snall.html` exists and links the same file,
which is where it belongs. LAMBDA's WMAP5-alone page links the wrong product.

**The right file was found and retrieved.**
`/data/map/dr3/dcp/params/chains/wmap_lcdm_sz_lens_wmap5_chains_v3.tar.gz` (6 470 677 B,
version `v3`, not `v3p1`) returns HTTP 200, is not linked from any DR3 page found, and
its `logfile.txt` line 2 is `../../Inifile/Likes/wmap5.ini`. Its weighted means reproduce
every value Dunkley et al. 2009 quotes in its abstract (PDF p. 1) to the digits printed
there:

| | Dunkley 2009 abstract | chain `v3` |
|---|---|---|
| Ω_b h² | 0.02273 ± 0.00062 | 0.02273 ± 0.00061 |
| Ω_c h² | 0.1099 ± 0.0062 | 0.10989 ± 0.00627 |
| Ω_Λ | 0.742 ± 0.030 | 0.74191 ± 0.03004 |
| n_s | 0.963 +0.014 −0.015 | 0.96349 ± 0.01444 |
| τ | 0.087 ± 0.017 | 0.08741 ± 0.01710 |
| σ₈ | 0.796 ± 0.036 | 0.79635 ± 0.03576 |
| h | 0.719 +0.026 −0.027 | H₀ = 71.93 ± 2.66 |

The `snall` file's Ω_Λ = 0.7265, H₀ = 70.56 and σ₈ = 0.8114 are outside those errors, in
the direction supernovae push them. Both files are kept: the `v3` one is the WMAP5
vintage, the `v3p1` one is the evidence for this entry.

**How the search was widened.** The chain link was read off five DR3 model pages, not
one. Every "WMAP5-alone" page links a file whose name carries `_snall` or `_bao_snall`,
so this is systematic across DR3 and not a single stale link. That was the reason to
probe for a plain-named file rather than to conclude the WMAP5-alone chain does not
exist. Recorded in full because the same reasoning is what a rerun needs, and because the
same trap could sit in DR4: the DR4 chain's own `logfile.txt` says `Likes/wmap.ini` and
its numbers sit at WMAP7's published position rather than WMAP5's, so it passes, but its
output path reads `.../lcdm+lz/wmap5/chain1/` and would have looked alarming to anyone
who trusted paths.

Full output: `results/wmap_chain_identity_2026-09-08.json`. Reader: `code/wmap_chain.py`.

**Status:** `resolved`. The WMAP5 vintage uses
`wmap_lcdm_sz_lens_wmap5_chains_v3.tar.gz`. A page on a data archive is not evidence
about the file it links, and this is the second time in this task that a name has been
wrong about its contents (compare D4, the `v22`/`v22b` mismatch).

---

## D11 — Planck 2013 XV and XVI give τ different priors

**Observed.** Planck 2013 XV Table 5 (PDF p. 13) lists τ with the entry
`( 0.088 ± 0.015 )`, and the caption says parentheses denote a Gaussian prior. Planck
2013 XVI Table 1 (PDF p. 6) lists τ with `[0.01, 0.8]` in a block the caption describes
as "parameters with uniform priors that are varied in the MCMC chains".

**Search protocol.** Both tables read in the retrieved PDFs; both captions read in full
to establish the bracket convention; the surrounding text of each read for the data
combination being described.

**Assessment.** Not an error in either paper. XV explores the Planck high-ℓ likelihood
alone, where no low-ℓ polarisation is present and τ is unconstrained by the data, so a
prior stands in for the missing information. XVI's baseline is Planck+WP, where the WMAP
polarisation likelihood supplies that information as data and τ is sampled flat. The two
papers describe two different runs.

**Why it is recorded anyway.** Taking the likelihood paper's table as "the PR1 prior"
would make τ come out `supplied` in Phase 6 — σ_post ≈ σ_prior by construction — for a
reason having nothing to do with the run being classified. It is the cleanest available
example of why A20 takes prior widths from the chain and not from the paper.

**Status:** `benign`, and it fixes A20.

---

## D12 — The same two papers give three foreground amplitudes different flat ranges

**Observed.** For A^CIB_143, A^tSZ and A^kSZ, Planck 2013 XV Table 6 gives [0, 50] in
each case; Planck 2013 XVI Table 4 gives [0, 20], [0, 10] and [0, 10].

**Search protocol.** Both tables read; the text around XV Table 4 read for an
explanation.

**Assessment.** XV states the difference itself, on p. 12: "Note that on the parameters
A^tSZ, A^kSZ and A^CIB_143 we are using larger prior ranges as compared to Planck
Collaboration XVI (2013)." Documented by the collaboration; not a contradiction.

**Why it is recorded anyway.** Under A9, σ_prior for a flat prior is (b−a)/√12. Between
[0, 50] and [0, 10] that is a factor of five, which moves r = σ_post/σ_prior across a
classification boundary without anything about the data changing. The range used must be
the run's own.

**Status:** `benign`, consequence folded into A20.

---

## D13 — The PR2 likelihood package ships no `.paramnames` at all

**Observed.** `COM_Likelihood_Data-baseline_R3.00.tar.gz` (PR3) contains a `plc_3.0/cosmomc/`
directory with `.paramnames` files and CosmoMC prior `.ini` files. Its PR2 counterpart
`COM_Likelihood_Data-baseline_R2.00.tar.gz` contains `plc_2.0/hi_l`, `plc_2.0/low_l` and
`plc_2.0/lensing` and nothing else: no `cosmomc/` directory, no `.paramnames`, and one
`.ini` file in the whole 871 MB of unpacked tree
(`.../lowl_SMW_70_dx11d_2014_10_03_v5c_Ap.clik/clik/lkl_0/_external/params_bflike.ini`,
186 B, which configures bflike and names no sampled parameter).

**Search protocol.** `find` over the unpacked tree for `*.paramnames`, `*.ranges`,
`*.ini` and `*.txt`; the `cldf` container of `plik_dx11dr2_HM_v18_TTTEEE.clik` walked
directory by directory.

**Assessment.** PR2's own record of what its likelihood varies is inside the `cldf`
containers: each foreground component directory carries null-separated `names`,
`rename_from` and `rename_to` files. These are now collected verbatim (A19). The
practical consequence is that the PR2 parameter list has to be assembled from the chain
directory's `.paramnames`/`.ranges` and cross-checked against those component files,
where PR3 offered a single shipped list.

**Status:** `resolved` as far as retrieval goes; the assembly is Phase 5's.

---

## D14 — Planck 2015 XI says its prior table is unchanged from 2013, and two ranges changed

**Observed.** Planck 2015 XI Table 17 (PDF p. 41) footnote a ends "These parameters are
the same as for the previous release." The table gives n_s ∈ [0.8, 1.2] and
ln(10¹⁰A_s) ∈ [2, 4.0]. Planck 2013 XVI Table 1 (PDF p. 6) gives n_s ∈ [0.9, 1.1] and
ln(10¹⁰A_s) ∈ [2.7, 4.0].

**Search protocol.** Both tables read in the retrieved PDFs; both footnotes read in full.

**Assessment.** The natural reading of the footnote is that the parameter *set* is
unchanged, and on that reading it is correct — the same symbols appear in both tables.
The ranges are not the same, and the footnote does not say they are. This is recorded not
as an error but as a reason never to carry a prior range across releases on the strength
of a sentence like that one. A20 covers it.

**Status:** `benign`.

---

## D15 — The archive truncates transfers, sends no length, ignores Range, and the
retrieval script logged a truncated file as a success

**Observed.** Of the thirteen products requested from the Planck Legacy Archive in this
phase, five arrived incomplete. Four of them ended with `curl: (18) transfer closed with
outstanding read data remaining` and `fetch.py` reported the failure. The fifth,
`COM_CosmoParams_base-plikHM_R2.00.tar.gz` — the PR2 chains, the largest single input
this phase needed — exited 0. `fetch.py` hashed it, wrote it into
`data/download_log.json` with an SHA-256, and printed a normal success record. It was
432 904 358 bytes against the catalogue's 435 513 954, short by 2 609 596 B, and
`gzip -t` on it says `unexpected end of file`.

| product | arrived | catalogue | |
|---|---|---|---|
| `COM_CosmoParams_base-plikHM_R2.00.tar.gz` | 432 904 358 | 435 513 954 | 99.4%, **exit 0** |
| `COM_CosmoParams_parameter-tables_R3.01.zip` | 20 896 953 | 131 400 769 | 15.9% |
| `COM_Data_Likelihood-commander_R1.10.tar.gz` | 24 173 010 | 37 979 357 | 63.6% |
| `COM_Data_Likelihood-CAMspec_R1.10.tar.gz` | 21 659 737 | 388 620 967 | 5.6% |
| `COM_Data_Likelihood-lowlike_R1.10.tar.gz` | 28 593 430 | 486 426 096 | 5.9% |

**Search protocol.** Every retrieved `COM_*` file was compared against the size column of
the product catalogue fetched from the PLA's `metadata-action` endpoint at the start of
the phase and stored as `data/pla_cosmology_catalogue_2026-09-08.csv`. That comparison is
the only completeness check available, because the PLA sends no `Content-Length` — it
serves `Transfer-Encoding: chunked` — which is why Phase 1 wrote `fetch.py` to take the
byte count from disk in the first place. Taking it from disk is right; the mistake was
having nothing to compare it with.

**And resuming would have been worse than starting again.** A request carrying
`Range: bytes=100-199` for `COM_Data_Likelihood-lensing_R1.10.tar.gz` is answered
`HTTP/1.1 200` with all 134 074 bytes of the file, not `206` with 100. The PLA ignores
Range entirely. `fetch.py` was invoking `curl -C -`, which on a second attempt would have
appended a complete second copy of the product onto the partial first one, yielding a
corrupt archive *larger* than the real file. That failure would have survived any check
that tests only for shortness, and `gzip -t` would have passed it, because a valid gzip
stream followed by trailing bytes decompresses.

**Fix, in this phase.** `code/fetch.py` now takes an optional expected byte count, checks
the file against it before hashing or logging, retries up to four times, and deletes the
file and raises if it still does not match. `-C -` is gone; every attempt truncates the
destination and starts from zero. The log entry carries a `bytes_expected` field so that
a reader can see which retrievals were checked and which predate the check. The five
short files were deleted and re-fetched under the check.

**What is not affected.** The Phase 1 PR3 downloads and the LAMBDA downloads of this
phase were all verified against an independent size after the fact and are complete:
every `COM_*` product other than the five above matches the catalogue exactly, and every
LAMBDA product matches the `Content-Length` LAMBDA does send. In particular
`COM_CosmoParams_base-plikHM_R3.01.zip` and `COM_Likelihood_Data-baseline_R3.00.tar.gz`,
on which the Phase 3 validation rests, are byte-exact.

**Status:** `resolved`. The lesson is the general one and it is why this is written at
length: a download that exits 0 is not a download that finished, and a script that reads
its own byte count off the disk is measuring the wrong thing unless it has something
external to measure against.

---

## D16 — The PR1 release README states the CAMspec nuisance count twice, as 14 and as 15,
and lists 14

**Observed.** `README` inside `COM_Code_Likelihood-v1.0_R1.10.tar.gz`, in the section
headed `CAMspec_v6.2TN_2013_02_26_dist.clik`:

```
TT
lmax 2500
14 extra parameters

This computes the Planck TT likelihood for the multipoles between
50 and 2500. It uses data from the 100Ghz, 143Ghz and 217Ghz HFI
channels. It needs 15 extra parameters describing the foregrounds and
instrumental model
  * A_ps_100  : ...
```

The header line says 14, the sentence three lines below says 15, and the bulleted list
that follows has fourteen entries: `A_ps_100`, `A_ps_143`, `A_ps_217`, `A_cib_143`,
`A_cib_217`, `A_sz`, `r_ps`, `r_cib`, `n_Dl_cib`, `cal_100`, `cal_217`, `xi_sz_cib`,
`A_ksz`, `Bm_1_1`.

**Search protocol.** The list was counted twice by hand and once with `grep -c '^  \*'`.
It was then compared against two independent records of the same run: lines 7–20 of
`base_planck_lowl_lowLike.paramnames` in the retrieved PR1 chain directory, which are
`aps100 aps143 aps217 acib143 acib217 asz143 psr cibr ncib cal0 cal2 xi aksz bm_1_1` —
the same fourteen quantities in the same order — and Planck 2013 XV p. 12, which says
"a set of 14 nuisance parameters (11 foreground parameters, two relative calibration
parameters, and one beam error parameter)".

**Assessment.** Fourteen. The "15" is a slip in one sentence of the README, contradicted
by the header line immediately above it, by its own list, by the sampler's
`.paramnames`, and by the release's likelihood paper. Nothing rests on it and no
computation is affected.

**Why it is recorded.** This task's subject is what parameter counts are stated and by
whom, so a release stating its own nuisance count two different ways in adjacent lines is
material of the paper rather than an obstacle to it. It is also the reason brief §4's
rule — the shipped file wins over prose — needs a tie-breaker of its own: here the prose
*is* shipped, and it is the parameter list rather than the sentence about it that counts.

**Status:** `resolved`. P_nuisance(CAMspec, PR1) = 14, from the parameter list.

---

## D17 — METHOD's second signature for a derived parameter contradicts the first, and the `*` is the one that is right

**Observed.** METHOD §3.2 establishes class D from two signatures that must agree: the
trailing `*` in `.paramnames`, and the absence from the sampler's varied set, defined as
"no `param[name] = <five values>` line in `.inputparams` **and no `.ranges` row with
distinct bounds**". In the Planck 2018 baseline run the second half of that conjunction
fails for eleven names, all of them starred and all of them genuinely derived:

    H0 40 100 | omegal 0 N | omegam 0 N | omeganuh2 0 N | zrei 0 N
    chi2_lensing, chi2_simall, chi2_lowl, chi2_plik, chi2_prior, chi2_CMB   all 0 N

**Search protocol.** `code/param_audit.py` runs the check name by name over all 94 names
of the 2018 run and all 46 of the 2013 run and writes the result to
`results/derived_check_PR3_2026-09-08.csv` and `..._PR1_...csv`. The `.ranges` file of the
2013 run contains no rows for derived parameters at all, so the contradiction is specific
to the later GetDist version, which writes bounds for derived quantities as well.
`H0 40 100` traces to `H0_min = 40` and `H0_max = 100` in the run's own `.inputparams`:
a hard cut applied to the derived H₀, rejecting samples outside it, not a sampling range.
`N` in the upper-bound field means unbounded.

**Assessment.** (a) demonstrable error, in this project's own method rather than in the
data. The `.ranges` file is a GetDist product describing plot and density limits, and it
lists derived parameters; only the `param[...]` line in `.inputparams` states what the
sampler varied. The check was rerun using the `param[...]` line alone as the sampler
signature: **all 94 names of the 2018 run and all 46 of the 2013 run agree with the `*`,
with no exceptions.**

**Why it matters.** Applying METHOD's conjunction literally would have declared H₀, Ω_Λ,
Ω_m, Ω_ν h², z_re and five χ² bookkeeping columns to be sampled parameters. H₀ and Ω_m
are precisely the two the brief §7 checklist names as the ones that must not be counted
as free. Of the eleven, five are physical quantities (H₀, Ω_Λ, Ω_m, Ω_ν h², z_re) and six
are χ² bookkeeping columns; counting the five would put P_full(2018) at 61 instead of 56,
and counting all eleven at 67. Either way the paper's central number would have been
wrong in the direction that flatters the paper's own thesis, which is the direction that
most needed guarding against.

**Status:** `resolved`. The `*` convention is confirmed against the sampler configuration
for every name in both Planck vintages where a sampler configuration exists. METHOD's
second signature is recorded here as unreliable for releases whose `.ranges` is written
by a GetDist that emits derived-parameter limits; the `param[...]` line is decisive and
was used.

---

## D18 — A fixed parameter written with five values, and the rule from A4 that it breaks

**Observed.** `ASSUMPTIONS.md` A4 fixed the reading of a CosmoMC `param[...]` line from
the Planck 2018 files: one value means fixed, five mean sampled. The Planck 2013 run
writes every parameter with five values, fixed ones as `param[omegak] = 0 0 0 0 0`.

**Search protocol.** Both files were parsed under both rules. Under A4's literal rule the
2013 run has 55 sampled parameters; under "the bounds differ" it has 20, and the run's
own `.paramnames` has exactly 20 unstarred lines. The 35 names A4's rule would have
added are `omegak mnu meffsterile w wa nnu yhe alpha1 deltazrei Alens fdm nt nrun r
Aphiphi cal1` and the 19 beam eigenmodes `bm_1_2` … `bm_4_5`.

**Assessment.** (a) demonstrable error, caught by A4's own instruction that Phase 5
confirm the rule against `.paramnames` for every name rather than assume it. The
signature that reads both distributions is that the lower and upper bounds differ; the
2013 file says the same thing a second way by setting both proposal widths to zero on
every fixed line.

**Status:** `resolved`, rule replaced in `ASSUMPTIONS.md` A24 and implemented in
`code/paramfiles.py`. Nothing computed before Phase 5 used the old rule.

---

## D19 — The Planck 2015 baseline chain cannot be retrieved, so that vintage cannot be counted the way the others are

**Observed.** `COM_CosmoParams_base-plikHM-TT-lowTEB_R2.00.tar.gz` (49 013 489 B, PLA
file id as given) is the run configuration for the combination Planck 2015 XIII headlines.
The retry loop left running at the end of Phase 4 attempted it six times over two hours
and every attempt was truncated by the archive (`curl` exit 18, between 16.6 and 31.1 MB across all 72 attempts in the log). The same
happened to the three other outstanding products. Nothing arrived.

**Search protocol.** `/tmp/fetch_patient.log` records six rounds for this product, four
for the parameter tables, three for the full 2015 grid and two for the 2013 CAMspec data;
all four ended `GAVE UP`. The size check added to `fetch.py` in Phase 4 (D15) deleted
each short file rather than hashing it as a success, which is the fix working.

**Assessment.** (c) not reproducible from public information *as the archive currently
serves it*. Planck 2015 therefore has no `.inputparams`, no `.ranges` and no
`.paramnames` (it also ships none inside the likelihood package, D13). Its fixed
parameters cannot be split into classes, its derived list cannot be verified against a
sampler configuration, and its priors of record cannot be read.

**What is countable anyway, and how.** The shipped likelihood states the full set of
parameters each component requires, and the release states how many of them it varied.
The union of the component key lists inside `plik_dx11dr2_HM_v18_TT.clik` is 16 names and
inside `plik_dx11dr2_HM_v18_TTTEEE.clik` it is 94; Planck 2015 XI p. 63 states 15 varied
for TT and 27 for TT,TE,EE. The difference is a floor on the fixed count that needs no
chain: at least 1 fixed for TT and at least 67 for TT,TE,EE. The same subtraction is
exact where it can be checked — at Planck 2018, 47 required minus 21 varied is 26, and
26 is what the run's `.inputparams` holds fixed.

**Status:** `not reproducible`, with a stated lower bound in its place. One `fetch.py`
call retrieves it if the archive recovers; the file id and byte count are in
`data/pla_cosmology_catalogue_2026-09-08.csv`. Phase 6 needs it for the 2015 half of the
supplied/determined/floating measurement and should try again before concluding.

---

## D20 — Sixty beam-leakage parameters in the 2015 likelihood and none in the 2018 one

**Observed.** `plik_dx11dr2_HM_v18_TTTEEE.clik` carries a component of
`component_type = bleak` with `ndim = 60`: five polynomial coefficients
(`bleak_np = 5`, from the component's own defaults) for each of twelve TE and EE spectrum
pairs, named `bleak_epsilon_0_0T_0E` … `bleak_epsilon_4_2E_2E`. The 2018 likelihood
`plik_rd12_HM_v22b_TTTEEE.clik` has no such component; where it stood there are now
three correlated-noise and ten subpixel amplitudes, all held at unity.

**Search protocol.** Read from the `cldf` component trees by `code/paramfiles.walk_cldf`.
The union of required names is 94 for the 2015 TT,TE,EE likelihood against 47 for the
2018 one — the 47 verified against the release's own shipped
`plik_rd12_HM_v22_TTTEEE.paramnames`, which has exactly 47 lines.

**Assessment.** (b) an unstated bookkeeping change. Whether the 2015 baseline run varied
the 60 cannot be read from the shipped package and the chain that would settle it is not
retrievable (D19). The release's own count of 27 nuisance parameters, itemised as
15 + 12, leaves no room for them, so they were not varied. The value at which they were
held is not stated in any file on disk and is not guessed here. The point for the series
table is that a likelihood exposing 94 parameters and one exposing 47 are not the same
kind of object, and a P column that reads 21 and 27 conceals that entirely.

**Status:** `open`, pending D19. The 60 are reported as a property of the likelihood, not
as parameters of the fit.

---

## D21 — The 3-year WMAP chain stores zeros in the columns its run did not fill

**Observed.** The README shipped with the 3-year chains maps 25 fixed columns. Six of
them are constant at zero across all 25 052 rows: `omegak`, `f_nu or N_rel`, `w`, `nt`,
`dn_s/dlnk`, `r`. So are `age`, `ZERO`, `beta_SDSS`, `b_SDSS`, `z_bg`.

**Search protocol.** Every column of the five concatenated chain files was scanned for
distinct values by `code/param_audit.py:audit_wmap3`.

**Assessment.** (a) for anyone who reads the column map as values. Column 9 is `w` and
stands at 0, which is not ΛCDM; column 17 is the age of the universe and stands at 0 Gyr,
which is impossible. The `lcdm` run left the columns it did not use unfilled, and zero is
the filler. The chain therefore demonstrates *which* columns are fixed — the seven that
vary are exactly the six ΛCDM parameters and A_SZ, which settles the count — and does not
state the values at which the others were held.

**Status:** `resolved` for the count, `not reproducible` for the fixed values. It is the
third time in this task that a file has been wrong about its own contents (D4, D10).

---

## D22 — Two releases give the name `ncib` to differently defined quantities

**Observed.** Planck 2013 samples `ncib` with the label `\gamma^{CIB}`, starting value
0.6, flat range [−2, 2], under the only Gaussian prior in that entire run, 0.7 ± 0.2.
Planck 2018 holds `ncib` fixed at −1.3 with the label `n^{CIB}`.

**Search protocol.** Read from `base_planck_lowl_lowLike.inputparams` and
`base_plikHM_TTTEEE_lowl_lowE_lensing.inputparams`, and from the labels in the two
`.paramnames` files.

**Assessment.** (b) an unstated change. The two are not the same quantity under the same
convention — a spectral index quoted as γ ≈ 0.7 and as n = −1.3 cannot be the same number
— and no shipped file states the relation between them. The series table must not show
"ncib: varied in 2013, fixed in 2018" as if one quantity had been frozen, without saying
that the CIB model was also rewritten between the two.

**Status:** `open`. Nothing in the counts depends on it: 2013 counts it as varied and
2018 as fixed, which is what each run did. The relation between the two definitions is
not asserted, because no file on disk states it.

---

## D23 — The 2013 run names a different `lowlike` version from its release README

**Observed.** `base_planck_lowl_lowLike.inputparams` reads
`clik_data_lowlike = %DATASETDIR%clik/lowlike_v22.cldf.clik`. The release README, stored
verbatim in `data/paramfiles/planck2013_likelihood_PR1/`, names `lowlike_v222.clik`.

**Assessment.** (b), minor. Both agree that the component contributes zero extra
parameters and covers TE/EE/BB to ℓ = 32, which is all this task takes from it.

**Status:** `benign`. Recorded so that a later phase meeting the two names does not spend
time on it.

---

## D24 — Three Gaussian priors that the 2013 run applied and its configuration file does not mention

**Category (b): unstated assumption.** Not an error in the release — an incompleteness in
the file this project had been treating as the complete prior specification.

**What was expected.** A3 and A20 fix the prior of record as the run's own
`.inputparams`, on the ground that it is what the sampler actually did. For Planck 2018
that holds and was verified: the thirteen Gaussian priors and every flat range in
`base_plikHM_TTTEEE_lowl_lowE_lensing.inputparams` reproduce Planck 2018 V Table 16
(PDF p. 54 of arXiv:1907.12875) exactly, ranges and Gaussians alike.

**What was found.** Planck 2013 XV Table 6 (PDF p. 13 of arXiv:1303.5075) states — the
caption fixes the notation, "square brackets denote hard priors, parentheses indicate
Gaussian priors" — that

    c100     [0.98, 1.02]   (1.0006 ± 0.0004)
    c217     [0.95, 1.05]   (0.9966 ± 0.0015)
    β_ij     (0 ± 1)

The run's `base_planck_lowl_lowLike.inputparams` carries `param[cal0] = 1 0.98 1.02 …`,
`param[cal2] = 1 0.95 1.05 …` and `param[bm_1_1] = 0.3 -20 20 …`, and a single
`prior[...]` line in the whole file, for `ncib`. The three Gaussians are absent from it.

**Why the file is not the whole story here.** CAMspec v6.2TN is a native CosmoMC module,
not a `clik` package driven by the `.ini`; it adds its own prior terms internally. The
`.inputparams` records what CosmoMC was told, and CosmoMC was not told about these.

**Resolved, by the chain.** `cal0`'s posterior is 1.000585 ± 0.000397. The prior centre
is 1.0006; the run's own starting value is 1.0. A flat prior on [0.98, 1.02] offers no
mechanism to centre the posterior on a number that appears nowhere in the configuration,
and the posterior width is 99.4 % of the stated prior width. `cal2`: 0.996431 ± 0.001373
against 0.9966 ± 0.0015, 0.11 prior-σ from centre. The priors were applied. `bm_1_1` is
weaker evidence taken alone — its support is [−2.20, 2.61], consistent with a unit
Gaussian but also reachable by data — and it is treated the same way because Table 6
states the prior and METHOD §5.1's `min` rule then binds on σ_G = 1 regardless.

**Effect.** Three of Planck 2013's fourteen nuisance parameters change R1 class:
`cal0` and `cal2` from `determined` to `supplied`, `bm_1_1` from `determined` to
`partial`. The vintage's R1 counts move from determined 7 / partial 2 / floating 5 /
supplied 0 to determined 4 / partial 3 / floating 5 / supplied 2. Both readings are in
`results/classification_2026-09-08.json` (`config_only_sigma_prior`, `config_only_r`,
`config_only_class_R1`) and both are printed in `results/CLASSIFICATION_TABLES.md`. A30
records the decision. No parameter *count* changes, and the second measurement uses no
prior at all, so nothing else in the task moves.

**The general form, which is what matters for the draft.** A CosmoMC `.inputparams` is a
complete prior specification only for likelihoods that apply no priors of their own.
Whether a given likelihood does is a property of the likelihood, not of the release, and
has to be checked. Note that this is the mirror of D2/Phase 5's `plik` finding, where a
prior *declared* in a shipped `.ini` was *not* applied because
`include_fixed_parameter_priors = F`. The two together: a prior in the file may not have
been applied, and a prior that was applied may not be in the file. Neither direction can
be assumed away.

---

## D25 — METHOD's own fallback estimator for the second measurement has no usable window

**Category (a): demonstrable error, in this project's method rather than in a source.**

**What METHOD said.** §5.6 fixes an order of preference for comparing the six
cosmological parameters' widths with the nuisances marginalised against fixed. Item 3,
the one designated for use when a nuisance-free chain and `clik` are both unavailable —
which is the case here — is "the standard deviation of each cosmological parameter in the
subset of chain samples whose nuisance parameters all lie within a fixed fraction of
their best-fit values".

**What happens when it is run.** At Planck 2018 there are 21 nuisance parameters and
25 225 stored samples. The slab retains, per rule and threshold:

| rule | ≤0.5 | ≤1 | ≤2 | ≤3 | ≤5 |
|---|---|---|---|---|---|
| max_j \|ν_j−ν̂_j\|/σ_j | 0 | 22 | 7 283 | 21 463 | 25 224 |
| max_j \|ν_j−ν̂_j\|/\|ν̂_j\| (METHOD's literal wording) | 7 | 23 | 35 | 43 | 65 |
| Mahalanobis radius | 0 | 0 | 0 | 165 | 15 744 |

At Planck 2013, METHOD's literal wording retains **zero** samples at every threshold up
to 8, for a blunter reason: `acib143`'s best fit is exactly 0.0, so "within a fixed
fraction of the best-fit value" is the condition |ν − 0| ≤ f·0 = 0, which no sample in
the chain satisfies. The rule is not merely inefficient there; it is undefined.

**Why it fails, and it is not the chain's fault.** The retained fraction of a product of
21 one-dimensional acceptance conditions falls off geometrically in the dimension. A
±0.5σ slab per dimension would retain of order 0.38²¹ ≈ 10⁻⁹ of the weight; the chain
would need a billion times more samples. Widening the slab until samples appear does not
recover the conditional: at ±2σ per dimension, 29 % of the weight survives and the
recovered width is within 0.2 % of the *marginal* width, i.e. the estimator has stopped
measuring a conditional. There is no thickness in between at which it does both. The
defect is in the estimator at 21 dimensions, not in the number of samples, and it would
not be cured by a longer chain of realistic length.

**The second half is a defect in METHOD's wording specifically.** "A fixed fraction of
their best-fit values" is not scale-free: it treats a parameter whose best fit is near
zero as requiring near-exact equality, and a parameter of order 250 (`aps100`) as free to
move by tens. Any future version of this rule should be written in units of the
parameter's own posterior width.

**What was done instead.** A31: the Gaussian conditional, which estimates the same
quantity — the conditional distribution of the posterior at ν = ν̂ *is* the posterior of
a nuisance-fixed run — without a slab. Item 3 is reported at every threshold beside it,
so the failure is on the page rather than asserted.

---

## D26 — A negative Kullback–Leibler divergence for six flat-prior parameters, and what it means

**Category (a): demonstrable error, in the arithmetic of the alternative rule as METHOD
wrote it.** Small, and it changes no classification.

**What METHOD said.** §5.3 gives R2 as D_KL of posterior from prior, with the flat-prior
form D_KL = ln((b−a)/(σ_po √(2πe))), derived for a *Gaussian* posterior contained in
[a, b].

**What was found.** Six rows return a negative D_KL, which no true divergence can be:
`xi` (−0.163) and `aksz` (−0.007) at Planck 2018, and `acib143` (−0.098), `asz143`
(−0.130), `xi` (−0.174) and `aksz` (−0.162) at Planck 2013.

**Why.** All six are parameters the data did not constrain, whose posteriors are close to
the flat prior itself. A uniform distribution on [a, b] has σ = (b−a)/√12 = 0.2887(b−a),
whereas the formula assumes the Gaussian relation σ = (b−a)/√(2πe) = 0.2420(b−a) at
D_KL = 0. Substituting the uniform width into the Gaussian expression gives
ln(√(2πe)/√12) = −0.1765, so a parameter whose posterior *is* its prior reads −0.177
rather than 0. The six values run from −0.007 to −0.174, i.e. they span the range from
"nearly unconstrained" to "indistinguishable from the prior".

**Effect on the classification: none.** R2's flat-prior branch classifies anything at or
below 0.10 nat as `floating`, and all six are below zero, so all six are `floating` under
R2 as they are under R1. The reported value is left as computed rather than clamped,
because −0.177 is a diagnostic: it is the signature of a posterior that has become the
prior, and clamping it to zero would hide that. The tables carry the note "D_KL<0:
Gaussian form inapplicable, posterior ≈ prior" on each affected row.

**Already anticipated in part.** METHOD §5.3 states that for flat priors the divergence
depends on the arbitrary width of the sampling range and that flat-prior parameters are
therefore classified primarily under R1, with R2 given for completeness and the caveat
printed with it. That instruction stands; this entry adds the second reason it is right.

---

## D27 — The two Planck 2018 papers disagree by one about the size of the low-ℓ data vector

**Category (a): demonstrable error, in one of the two papers.** It is one data point in
2354 and it changes nothing; it is recorded because METHOD §4 requires a disagreement
between a file and a paper to be written down, and this is a disagreement between two
papers of the same release with the file agreeing with one of them.

**What the file says.** `commander_dx12_v3_2_29.clik/clik/lkl_0/_mdb` reads `lmin int 2`
and `lmax int 29`, i.e. **28** multipoles. The low-ℓ EE likelihood
`simall_100x143_offlike5_EE_Aplanck_B.clik` reads the same, and its `_mdb` additionally
carries `nell int 28`, which states the count outright.

**What the papers say.** Planck 2018 VI (arXiv:1807.06209) writes "temperature multipoles
at ℓ < 30 (χ²_eff ≈ 23 for **28** data points)". Planck 2018 V (arXiv:1907.12875)
Table 20 gives **N_dof = 27** for the row "Low-ℓ TT (Commander)" and 27 again for
"Low-ℓ EE (SimAll)", both over the multipole range printed as 2–29, under a caption that
says in terms: "The number of degrees of freedom (N_dof) is set equal to the number of
multipoles."

**Search protocol.** The multipole range printed in Table 20 is 2–29, which is 28
multipoles, so the table contradicts its own caption by one and not merely the other
paper. Three readings were considered and none is supported by anything in the shipped
files: that the range is really 3–29 (the `_mdb` says `lmin int 2`); that one degree of
freedom is deducted for the calibration parameter `A_planck` (the caption forbids it, and
27 = 28 − 1 would then also have to appear in the high-ℓ rows, where 765 = 765 and
2289 = 765 + 762 + 762 exactly); that the SimAll likelihood covers 3–29 while Commander
covers 2–29 (both `_mdb` files read `lmin int 2`, and SimAll's `nell int 28` is explicit).

**Status: resolved in favour of the file and of Planck 2018 VI. The count used is 28.**
Planck 2018 V Table 20's `N_dof` column is taken to be off by one in its last two rows.
Every other number checked against that table matches exactly — 765, 762, 762, 2289 for
the binned high-ℓ rows and 2479, 1967, 1967, 6413 for the unbinned ones — so this is a
local slip in two rows and not a reason to distrust the table.

**Effect on anything reported here.** The Planck 2018 total N1 would be 2352 instead of
2354 under the other reading, and the Planck 2018 N2 total 676 instead of 678. No ratio,
no series entry and no conclusion changes at that resolution.
