---
title: How many numbers does the microwave background take? A parameter and data-point audit of the WMAP and Planck likelihoods, 2003–2018
field: gravitation
further_fields: [methodology]
abstract: >
  We audit the number of free parameters \(P\) and the number of data points \(N\) of
  the published cosmic microwave background likelihoods, for eight releases from WMAP
  1-year (2003) to Planck 2018 (PR3). Every number is read from a distributed
  likelihood file, sampler configuration or Markov chain rather than from a paper's
  prose. For Planck 2018 TT,TE,EE+lowE+lensing we find \(P=6\) under the field's own
  convention, \(27\) quantities varied by the sampler, and \(56\) under a convention
  that also counts every quantity held fixed at a value chosen elsewhere (\(68\)
  including enumerable hard-coded numbers, a lower bound). The high-multipole data
  vector has \(N=2289\) entries, which reproduces the degrees of freedom published by
  the collaboration; the four components together give \(N=2354\), falling to an
  effective \(1067\) once the bandpower covariance is accounted for. For the \(21\)
  nuisance parameters sampled at Planck 2018 we compute the ratio of marginalised
  posterior width to prior width and classify each: \(10\) are supplied by their prior,
  \(5\) are determined by the data, \(4\) are intermediate and \(2\) float.
  Marginalising over them rather than fixing them inflates the six cosmological
  uncertainties by factors between \(1.006\) and \(1.231\). Across the series the
  sampled count grew by \(4.5\) and the data-point count, at multipole resolution, by
  \(17.0\). We report which of our own pre-registered expectations failed: two of the
  three clauses of the expected outcome were wrong, both in the direction that reduces
  the apparent margin. Nothing here bears on whether the model is correct; the counts
  describe the length of the description, not its truth.
keywords: [cosmic microwave background, Planck, WMAP, parameter counting, nuisance parameters, likelihood]
licence: CC BY 4.0
language: en
provenance:
  model: Claude Opus 5.6 (this version); Claude Opus 5 (analysis)
  tool: Claude Code
  operator: Alexander Unzicker
  method: >
    The question and the counting conventions were fixed before any file was opened,
    including which of three conventions would be reported and what would count as a
    nuisance parameter supplied by its prior. The paper states which of its own
    pre-registered expectations failed: two of the three clauses were wrong, both in the
    direction that reduces the apparent margin. Automated review of earlier versions,
    verdict: reject. The paper was amended afterwards; this version has not been reviewed
    again.
  human_review: false
reproducibility:
  data:
    - url: https://pla.esac.esa.int/
      what: "the Planck Legacy Archive: likelihood files, parameter files and chains"
    - url: https://lambda.gsfc.nasa.gov/
      what: the WMAP releases and their chains at LAMBDA
  code:
    - url: https://github.com/Calculemus1685/t003-cmb-parameter-count
      what: the analysis code that produced every number and figure here
  environment: python 3.12, numpy, matplotlib; the clik likelihood files are read directly, no cosmology code is run
  recompute: >
    Clone the repository and run python code/fetch.py and then python
    code/param_audit.py. Every count in this paper is read out of a distributed
    likelihood file, sampler configuration or Markov chain; the scripts print each count
    together with the file and the key it came from, so a reader can check any single
    number without rerunning the whole audit.
ethics: true
---

# What this paper found, in plain words

The standard cosmological model is usually described as fitting the microwave sky with
six numbers. That description is accurate about the numbers that describe the universe,
and it is not the whole count. When the final Planck analysis was run in 2018, six
cosmological numbers were varied, twenty-one further numbers describing Galactic dust,
unresolved radio and infrared sources and the instrument's calibration were varied
alongside them, and twenty-nine more were held fixed at values decided elsewhere. Fifty-six
numbers in all had to be supplied before the model could be compared with the sky. Set
against that, the same analysis uses about two thousand three hundred and fifty measured
data points, of which roughly a thousand are independent once their correlations are taken
into account, and the extra numbers barely touch the cosmology: holding them fixed rather
than averaging over them changes the six cosmological uncertainties by at most
twenty-three per cent. A model that accounts for thousands of measurements with tens of
numbers has an excellent ratio, and that is what these counts show. What has not been
available in one place before is the count itself, release by release, from the first WMAP
results of 2003 to Planck's last of 2018. Over those fifteen years the number of quantities
the sampler varied grew by a factor of four and a half, and the number of measurements, at
the resolution the early releases used, grew by a factor of seventeen.

We audit the number of free parameters \(P\) and the number of data points \(N\) of the
published cosmic microwave background likelihoods, for eight releases from WMAP 1-year
(2003) to Planck 2018 (PR3). Every number is read from a distributed likelihood file,
sampler configuration or Markov chain rather than from a paper's prose. For Planck 2018
TT,TE,EE+lowE+lensing we find \(P=6\) under the field's own convention, \(27\) quantities
varied by the sampler, and \(56\) under a convention that also counts every quantity held
fixed at a value chosen elsewhere (\(68\) including enumerable hard-coded numbers, a lower
bound). The high-multipole data vector has \(N=2289\) entries, which reproduces the degrees
of freedom published by the collaboration; the four components together give \(N=2354\),
falling to an effective \(1067\) once the bandpower covariance is accounted for. For the
\(21\) nuisance parameters sampled at Planck 2018 we compute the ratio of marginalised
posterior width to prior width and classify each: \(10\) are supplied by their prior, \(5\) are
determined by the data, \(4\) are intermediate and \(2\) float. Marginalising over them rather
than fixing them inflates the six cosmological uncertainties by factors between \(1.006\) and
\(1.231\). Across the series the sampled count grew by \(4.5\) and the data-point count, at
multipole resolution, by \(17.0\). We report which of our own pre-registered expectations
failed: two of the three clauses of the expected outcome were wrong, both in the direction
that reduces the apparent margin. Nothing here bears on whether the model is correct; the
counts describe the length of the description, not its truth.

# 1. Introduction

## 1.1. The claim being counted

“Six parameters fit the whole cosmic microwave background” is among the most repeated statements about the
economy of modern cosmology, and the Planck Collaboration states it plainly: its baseline
model is one “which can be specified by six parameters” ([2], Section 1).
The six are the physical baryon density
\(\Omega_b h^2\), the physical cold dark matter density \(\Omega_c h^2\), the angular acoustic
scale \(100\theta_\mathrm{MC}\), the reionisation optical depth \(\tau\), the amplitude
\(\ln(10^{10}A_s)\) and the tilt \(n_s\) of the primordial scalar power spectrum.

The six are not, however, the only quantities varied when the likelihood is evaluated. The
high-multipole likelihood `plik` carries foreground, calibration and beam parameters
that are sampled alongside them; the low-multipole temperature likelihood carries its own
foreground model; the lensing likelihood carries a calibration. Some of these carry
informative priors taken from measurements outside the fit, some do not, and some are held
fixed altogether. Whether they count as parameters of the model is a question of convention,
which is exactly why both counts must be reported side by side and neither presented as a
correction of the other.

Three questions follow, and they are countable rather than arguable:

1. How many numbers must be supplied before a cosmic microwave background likelihood can be evaluated, under each of the conventions a reader might reasonably prefer?
2. How many independent data points does that likelihood use, under each of the conventions a reader might reasonably prefer?
3. Of the numbers that are neither the six nor fixed, how many did the cosmic microwave background data themselves actually determine?

## 1.2. What this paper is not

It is not an argument that \(\Lambda\)CDM is wrong, unlikely or unsound, and no sentence
below takes that step. A parameter count is an argument about the length of a description.
It is not evidence about the truth of the thing described, and a model that accounts for
thousands of independent measurements with tens of numbers has an excellent ratio.

It is not a reanalysis of any map or spectrum. No sky map was downloaded and no power
spectrum re-estimated. The subject is what the published likelihoods vary, and how tightly
the published chains pinned it.

It is not a claim that nuisance parameters are illegitimate. They model real instrumental
and astrophysical effects, they are documented at length by the collaborations that
introduced them, and nothing here alleges that any of them was concealed.

It is not an argument about the Hubble tension, which is not discussed.

## 1.3. What this paper establishes

The contribution is the assembled count. Every individual ingredient is public and most
are stated by the collaborations themselves; what has not been available is the audit in
one table, on one convention, across eight releases, with the data-point count beside the
parameter count and with a per-parameter measurement of which numbers the data actually
determined. Section 4 gives the counts, Section 5 what they
do not show, and Section 6 the strongest objection to the exercise, stated at
length before it is answered.

# 2. What was counted, and how

## 2.1. The rules, fixed before the first number

The counting rules below were written down and frozen before any parameter file was
opened, together with a list of results that would count as supporting the six-parameter
description and a list that would count against it. Section 4.5 reports which
of them occurred, including the ones that did not.

#### The framework boundary.

A count is meaningless without a stated boundary. Each
release is audited at its own headline baseline data combination — the combination that
release presents as its principal result — and the boundary is not moved between releases
to make the series smoother. One consequence must be carried through everything below:
Planck 2013 and 2015 headline temperature-only combinations while Planck 2018 headlines
temperature, polarisation and lensing, so part of the change in \(P\) across those releases
is a change in the data being fitted rather than parameter proliferation at fixed data.

#### Three counts of \(P\).

\(P_\mathrm{field}\) is the release's own count, quoted without
alteration. \(P_\mathrm{varied}\) is the number of quantities the sampler actually varied, read
from the run's own configuration. \(P_\mathrm{full}\) additionally counts every quantity held
fixed at a value chosen elsewhere, on the ground that a number fixed by decision is a number
somebody decided. Quantities fixed at the value that *states* the boundary — spatial
curvature at zero, the dark-energy equation of state at \(-1\), the tensor-to-scalar ratio at
zero — are reported separately and are not added into \(P_\mathrm{full}\); a reader who
disagrees adds the two columns. Derived quantities are counted in none of the three:
\(H_0\), \(\sigma_8\) and \(\Omega_m\) are outputs of the baseline chains, not inputs, and
counting one of them as free would invert the central number of this paper. That was
checked three separate ways (Appendix D).

#### Beam eigenmodes.

A beam eigenmode amplitude counts in \(P_\mathrm{full}\) if the run
sampled it or fixed it at a chosen value, and counts zero if it was marginalised
analytically into the covariance matrix. Planck 2013 samples one such amplitude and hands
nineteen others to the covariance; WMAP hands nine plus a point-source mode to the
covariance at every vintage from 3-year onwards. Counting the marginalised modes would make
Planck 2013 appear to carry nineteen numbers that Planck 2015 handles identically and does
not list, which is a bookkeeping artefact rather than a difference between the models.

#### Hard-coded numbers.

A separate class collects numbers that no parameter file
exposes as parameters but that a shipped file documents and that change the answer: the
multipole range endpoints of each likelihood component, the pivot scale at which the
amplitude and tilt are defined, the stated bin or mode counts, and the hard bounds the run
imposes on a derived quantity. Twelve such numbers are enumerable at Planck 2018. This
class is a floor by construction — a number inside the binary payload of a likelihood
package cannot be enumerated from the shipped files — so \(P_\mathrm{full}\) is reported both
with and without it and the version including it is labelled a lower bound.

#### Four conventions for \(N\), and a fifth column.

\(N\) is far more elastic than \(P\)
and the reader is entitled to see the elasticity rather than a selection from it.

- \(N_1\): the length of the data vector actually used after all multipole cuts, summed over spectra and over frequency cross-spectra. This is the convention the field itself uses when it quotes degrees of freedom.
- \(N_2\): \(N_1\) deduplicated over frequency cross-spectra, so that the counting unit is the pair (spectrum type, bandpower).
- \(N_3\): \(\sum(2\ell+1)f_\mathrm{sky}\) over the range used, the number of sky modes. The counting unit is the pair (spectrum type, multipole), so a mode seen by several frequency cross-spectra is counted once; counted per cross-spectrum the Planck 2018 value would be 3.2 times larger. It is quoted at \(f_\mathrm{sky}=1\), which makes it an upper bound everywhere; the shipped per-multipole sky fractions reduce it by a quarter to a third where they exist, and no sky fraction is assumed where a release does not ship one.
- \(N_4\): \(p^2/\mathrm{tr}(R^2)\) for the bandpower correlation matrix \(R\) of a \(p\)-dimensional data vector, an effective count that discounts correlated entries. It exists only where a shipped file carries the covariance.
- A fifth column, added during the analysis and never substituted for one of the four, reports \(N_1\) at multipole resolution rather than at the release's own binning. It is needed because Planck began binning its spectra in 2015 and the earlier releases did not, so the as-distributed column compares binning choices rather than data. This is the one place in this work where a convention changes a qualitative statement, and it is labelled wherever it appears.

For a per-multipole or pixel-based likelihood the counting unit of \(N_1\) is the pair
(spectrum type, multipole), so a likelihood constraining four spectra over 28 multipoles
contributes 112 and not 28. The alternative would let a likelihood constraining four
spectra count the same as one constraining a single spectrum.

#### Supplied, determined, floating.

For every sampled parameter we compute the
prior width \(\sigma_\mathrm{prior}\), the marginalised posterior width \(\sigma_\mathrm{post}\) from
the chain, and their ratio \(r=\sigma_\mathrm{post}/\sigma_\mathrm{prior}\). For a Gaussian prior
\(\sigma_\mathrm{prior}\) is its stated width; for a flat prior on \([a,b]\) it is the standard
deviation of the uniform distribution, \((b-a)/\sqrt{12}\); where a parameter carries both,
the binding one is used. The primary rule places \(r<1/3\) in *determined* (the data
pinned it), \(r>1/\sqrt{2}\) in *floating* where the prior is flat and *supplied*
where the prior is informative (the width came from outside), and the interval between them
in a fourth class, *partial*, admitted in advance so that no parameter near a boundary
is forced to one side of it. Two alternative rules are reported alongside: one on the
Kullback–Leibler divergence of posterior from prior with boundaries at \(0.10\) and
\(0.65\) nat, and one identical to the primary rule with the boundaries moved to \(0.5\) and
\(0.9\). A sanity check was registered in advance: all six sampled cosmological parameters
must come out *determined*, and had any not, the rule would have been reported as
suspect before anything else was said. All six did, at both Planck vintages, with \(r\)
between \(0.0001\) and \(0.13\).

## 2.2. Data

Everything used is public. The Planck likelihood packages and Markov chains come from the
Planck Legacy Archive, the WMAP likelihood codes and chains from NASA LAMBDA. The primary
source throughout is the shipped file, not the paper: a paper's prose says which nuisance
parameters were varied, while the run's own configuration file says which ones actually
were, and where the two disagree the file wins and the disagreement is recorded.

Four Planck Legacy Archive products could not be retrieved. The archive truncated
transfers repeatedly over several days, delivering short files that nonetheless exited
successfully, which is why every download in this work is verified against an expected byte
count. The four are the Planck 2015 baseline and TT,TE,EE parameter chains, the Planck 2013
CAMspec likelihood data product, and the Planck 2018 parameter-table archive. Their absence
is what makes the Planck 2015 parameter count a floor and the Planck 2013 data-point count
**[indicated]** rather than **[demonstrated]**; the consequences are stated at each
occurrence and in Section 5.

## 2.3. Chain validation

Before any count was made from a chain, the marginalised means and standard deviations of
the six cosmological parameters were recovered from the Planck 2018 baseline chain and
compared against the published table, under a rounding-aware tolerance fixed beforehand.
They matched. The posterior widths used throughout were additionally checked against the
summary statistics the collaborations ship with their own chains: the largest relative
deviation is \(7.8\times10^{-5}\) over 27 sampled names at Planck 2018 and
\(4.2\times10^{-5}\) over 20 at Planck 2013. Burn-in was not re-cut, because the pooled
weighted standard deviations reproduce the shipped summaries to better than \(10^{-4}\)
without a cut and only to \(10^{-3}\) with one, which is the signature of chains distributed
with the transient already removed.

# 3. The audit

## 3.1. The parameters

Table 1 gives the three counts of \(P\) for all eight releases.

| release | \(P_\mathrm{field}\) | varied | \(P_\mathrm{full}\) | \(P_\mathrm{full}\) incl. hard-coded | status of \(P_\mathrm{full}\) |
| --- | --- | --- | --- | --- | --- |
| WMAP 1-year (2003) | 6 | 6 | 6 | 10 | stated lower bound |
| WMAP 3-year (2006) | 6 | 7 | 7 | 14 | stated lower bound |
| WMAP 5-year (2008) | 6 | 7 | 7 | 14 | stated lower bound |
| WMAP 7-year (2011) | 6 | 7 | 7 | 15 | stated lower bound |
| WMAP 9-year (2013) | 6 | 7 | 7 | 15 | stated lower bound |
| Planck 2013 (PR1) | 6 | 20 | 24 | 40 | complete for the classes counted |
| Planck 2015 (PR2) | 6 | 21 | 21 | 30 | stated lower bound |
| Planck 2018 (PR3) | 6 | 27 | 56 | 68 | complete for the classes counted |

**Table 1.** *The parameter counts, release by release. \(P_\mathrm{field}\) is the release's own count. Varied is what the sampler varied, and is the only column comparable across all eight rows. \(P_\mathrm{full}\) adds everything held fixed at a value chosen elsewhere; the last column marks the two kinds of row, because WMAP distributes no sampler configuration and the Planck 2015 chains could not be retrieved, so those entries are floors and not counts. The difference between \(7\) and \(56\) is in large part the difference between what two archives published.*

Table 2 records where each release states its own count, which is the
\(P_\mathrm{field}\) column of Table 1. The sampled sets, priors and multipole ranges
were also checked against the companion papers of each release: [8, 9]
for WMAP 1-year, [11, 12] for 3-year, [14] for 5-year,
[16] for 7-year, [17] for 9-year, [6] for
Planck 2013 and [4] for Planck 2015.

| release | what the release says | source |
| --- | --- | --- |
| WMAP 1-year | six parameters: \(h\), \(\Omega_m h^2\), \(\Omega_b h^2\), \(\tau\), \(n_s\) and the amplitude, with no nuisance parameter | [7] |
| WMAP 3-year | six parameters plus the SZ template amplitude | [10] |
| WMAP 5-year | six cosmological parameters plus the SZ template amplitude | [13] |
| WMAP 7-year | six cosmological parameters plus the SZ template amplitude | [15] |
| WMAP 9-year | six cosmological parameters plus the SZ template amplitude | [18] |
| Planck 2013 | six cosmological parameters together with 14 nuisance parameters: 11 foreground, two relative calibration, one beam error | [5] |
| Planck 2015 | the temperature likelihood marginalises over 15 nuisance parameters, 12 foreground and 3 calibration; TE and EE add 12 more, giving 27 | [3] |
| Planck 2018 | a model “which can be specified by six parameters” | [2] |

**Table 2.** *Each release's own count, in its own words.*

At Planck 2018 the 56 decompose as 6 sampled cosmological parameters, 21 sampled nuisance
parameters, 26 quantities fixed at values determined outside the fit, and 3 fixed from
theory or convention. A further 14 are fixed at the values that state the boundary of the
model and are reported separately, 67 are derived, and one — the primordial helium
fraction — is fixed by a stated relation to the baryon density and counts zero. All 21
sampled nuisance parameters belong to the high-multipole likelihood; the low-multipole
temperature likelihood, the low-multipole polarisation likelihood and the lensing likelihood
introduce none of their own and share the single absolute calibration parameter, which is
counted once. The full lists are in Appendix A.

Two migrations across the series are worth naming, because they are the kind of thing that
makes a count look like a trend when it is not. Planck 2013 samples one beam eigenmode
amplitude and Planck 2015 and 2018 sample none, all being handled inside the covariance.
Sixty beam-leakage template amplitudes exist in the 2015 likelihood and none in the 2018
one, the effect having been absorbed into the data model differently.

## 3.2. The data points

Table 3 gives \(N\) per component for Planck 2018 and per release for the rest.

| release | component | \(N_1\) | \(N_2\) | \(N_3\) | \(N_4\) |
| --- | --- | --- | --- | --- | --- |
| Planck 2018 | `plik_rd12_HM_v22b_TTTEEE` | 2289 | 613 | \(1.427\times10^{7}\) | 1058.4 |
| Planck 2018 | `commander_dx12_v3_2_29` | 28 | 28 | 896 | — |
| Planck 2018 | `simall_100x143_offlike5_EE` | 28 | 28 | 896 | — |
| Planck 2018 | lensing, `smicadx12_consext8` | 9 | 9 | \(1.607\times10^{5}\) | 8.8 |
| **Planck 2018** | **total** | **2354** | **678** | \(\mathbf{1.443\times10^{7}}\) | 1067.2 |
| Planck 2015 | total (`plik` TT \(+\) `bflike`) | 877 | 327 | \(6.298\times10^{6}\) | 268.1 |
| Planck 2013 | total (CAMspec \(+\) commander \(+\) lowlike) | 7245 | 2592 | \(6.258\times10^{6}\) | — |
| WMAP 1-year | one coadded likelihood | 1348 | 1348 | \(1.015\times10^{6}\) | — |
| WMAP 3-year | one coadded likelihood | 1492 | 1492 | \(1.207\times10^{6}\) | — |
| WMAP 5-year | one coadded likelihood | 1492 | 1492 | \(1.207\times10^{6}\) | — |
| WMAP 7-year | one coadded likelihood | 2042 | 2042 | \(2.085\times10^{6}\) | — |
| WMAP 9-year | one coadded likelihood | 2042 | 2042 | \(2.085\times10^{6}\) | — |

**Table 3.** *Data-point counts. \(N_1\) is the length of the data vector used; \(N_2\) deduplicates frequency cross-spectra; \(N_3\) counts sky modes at \(f_\mathrm{sky}=1\) and is therefore an upper bound; \(N_4\) is the effective count after the bandpower correlations. A dash in the \(N_4\) column means no shipped file carries a bandpower covariance: for WMAP this is structural rather than an archive omission, because the Fisher matrix is rebuilt from the model spectrum at every likelihood call and so exists in no file. For WMAP, \(N_1=N_2\) because the released likelihood works on one coadded spectrum per type and there are no frequency cross-spectra to deduplicate.*

The \(N_4\) column at Planck 2018 covers the 2298 entries of the two components that ship a
covariance, not all 2354; at Planck 2015 it covers 765 of 877. The Planck 2013 dash has a
different cause from the WMAP dashes: the CAMspec data product could not be retrieved, so
that vintage's multipole ranges are read from the release's own likelihood paper
[5] rather than from a likelihood file and every count for it is labelled **[indicated]**.

Four published numbers check this arithmetic and none contradicts it.

- \(N_1=2289\) for the Planck 2018 high-multipole likelihood equals the degrees of freedom published by the collaboration for the same likelihood over the same range, and splits as TT 765, TE 762, EE 762 exactly as that table splits it [1].
- The sixteen per-cross-spectrum multipole cuts recovered from the likelihood's own selection mask reproduce the published table of cuts on all sixteen entries [1]. They are listed in Appendix B.
- The unbinned coadded form, \(2479+1967+1967=6413\), matches the collaboration's own unbinned row [1].
- \(N_2=613\), split TT 215, EE 199, TE 199, is the length of the collaboration's own foreground-marginalised compressed data vector, described in those words and with those three numbers [1]. The deduplicated count is therefore not an invention of this analysis.

A fifth check reaches back to the start of the series: \(N_1=1348\) for the WMAP 1-year
likelihood is consistent with the effective \(\chi^2\) per degree of freedom of \(1431/1342\)
reported for that fit, since \(1348-6=1342\) [7].

## 3.3. What the numbers are for

Figure 1 shows the largest of these data sets and what is fitted to it. The
six cosmological numbers fix the upper curve. The nuisance parameters describe the
foreground emission drawn below it, which differs from one frequency to another while the
microwave background does not. At 217 GHz it overtakes the signal at the smallest angular
scales.

![Figure 1. The Planck 2018 temperature spectrum. Points: the collaboration's 215 compressed TT bandpowers, foregrounds already removed, with \(1\sigma\) errors from the shipped covariance. Solid curve: the best-fit six-parameter model of the TT,TE,EE+lowE+lensing run. Dashed and dash-dotted curves: the foreground emission fitted in the same run at 143 and 217 GHz. Lower panel: points minus model. Against this curve the points give \(\chi^2=207.2\) for 215 correlated bandpowers.](figures/spectrum.png)

## 3.4. Which numbers the data determined

Figure 2 shows the measurement that the classification formalises, for three
named parameters of the Planck 2018 high-multipole likelihood drawn on one pair of axes.

![Figure 2. One supplied, one determined and one floating parameter of the Planck 2018 high-multipole likelihood, drawn on the same axes. Because the three carry priors of different kinds and values spanning five orders of magnitude, the abscissa is the deviation from the prior centre in units of the prior width, in which every prior becomes a fixed shape and the only thing that differs between the curves is what the data did to it. The calibration of the 217 GHz channel, \(c_{217}\), comes out of the fit with \(95.7\) per cent of the width it went in with: the data did not measure it and its value was supplied by the prior. The point-source amplitude at 143 GHz, \(A^\mathrm{PS}_{143}\), comes out at \(6.7\) per cent of its prior width and displaced to the low edge of the flat prior range: the data measured it, and its posterior is a genuine measurement of the unresolved source population. The tSZ–CIB correlation coefficient \(\xi\) comes out at \(98.7\) per cent of its prior width: the fit learned nothing about it and it was marginalised over. The posterior curves are weighted histograms of the published chain, not fitted kernels.](figures/prior_posterior.png)

Figure 3 places all 21 sampled nuisance parameters of Planck 2018 on the same
scale, and Table 4 gives the counts under all three classification rules.

![Figure 3. The ratio of marginalised posterior width to prior width for each of the 21 nuisance parameters sampled in the Planck 2018 baseline run. Values near \(1\) mean the data said nothing; values near \(0\) mean the data pinned the parameter. Marker and line style distinguish the two kinds of prior, because the ratio means different things for the two: for a Gaussian prior a value near \(1\) means the number was supplied from outside, and for a flat prior it means the number was marginalised over. The two vertical rules are the class boundaries, fixed before any width was computed. Nine parameters have a ratio above \(0.85\), and eight of the nine carry Gaussian priors; the ninth is \(\xi^\mathrm{tSZ-CIB}\).](figures/ratios.png)

| release | sampled nuisances | supplied | determined | partial | floating | rule |
| --- | --- | --- | --- | --- | --- | --- |
| Planck 2018 (PR3) | 21 | 10 | 5 | 4 | 2 | 1 |
| Planck 2018 (PR3) | 21 | 8 | 6 | 5 | 2 | 2 |
| Planck 2018 (PR3) | 21 | 5 | 7 | 8 | 1 | 3 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 3 | 5 | 1 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 3 | 5 | 2 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 4 | 4 | 3 |
| WMAP 3/5/7/9-year | 1 | 0 | 0 | 0 | 1 | 1, **[indicated]** |
| WMAP 1-year (2003) | 0 | no nuisance parameter to classify | — |  |  |  |
| Planck 2015 (PR2) | **[not reproducible]** — baseline chain not retrieved | — |  |  |  |  |

**Table 4.** *Classification of the sampled nuisance parameters. Rule 1 is the primary rule; rule 2 uses the Kullback–Leibler divergence; rule 3 moves the boundaries of rule 1 to \(0.5\) and \(0.9\). Planck 2015 is blank because its baseline chain could not be retrieved, and WMAP 1-year because it has no nuisance parameter to classify. The WMAP rows are **[indicated]** rather than **[demonstrated]**: no WMAP release distributes its sampler configuration, so the prior range of the single nuisance parameter is inferred from the chain's own support rather than read from a file.*

The intermediate class can be folded into its neighbours. Folded upward, each parameter
goes to *supplied* if its prior is Gaussian and to *floating* if it is flat, and
the Planck 2018 count reads 13 supplied, 5 determined, 3 floating; folded downward it reads
10, 9, 2. Planck 2013 reads 4, 4, 6 or 2, 7, 5.

The single WMAP nuisance parameter, the Sunyaev–Zeldovich template amplitude \(A_\mathrm{SZ}\),
is floating at all four vintages that sample it: its posterior width is between \(99.3\) and
\(99.9\) per cent of the inferred prior width and its posterior mean sits at the midpoint of
the inferred range. It was marginalised over, not measured. Because the prior range is
inferred rather than read, this is **[indicated]**.

## 3.5. How much the six care

The second measurement asks what the extra freedom costs the cosmology. The ideal
comparison is a published chain of the same data with the nuisances held at their best-fit
values, and no such chain exists. Importance reweighting would require evaluating the
likelihood itself, which is outside the scope of an audit of published products. A third
estimator was specified in advance — take the slice of the chain in which every nuisance
lies within a thin slab of its best fit — and it failed, for a reason worth recording:
in 21 nuisance dimensions a slab thin enough to mean *fixed* retains no samples, and
one thick enough to retain samples is not measuring a conditional at all. A slab of two
marginal widths per dimension already retains 29 per cent of the chain weight and returns
a width within \(0.2\) per cent of the marginal one. The estimator degrades continuously
from too thin to have samples to too thick to mean anything, with no usable window between,
and that is a property of 21 dimensions rather than of this chain.

What is reported instead is the Gaussian conditional: the Schur complement of the nuisance
block in the chain's weighted covariance matrix, which is the exact answer if the posterior
is Gaussian and an approximation otherwise. It is labelled **[indicated]** for that reason
and not **[demonstrated]**. Table 5 gives the result.

| release | \(\Omega_b h^2\) | \(\Omega_c h^2\) | \(100\theta_\mathrm{MC}\) | \(\tau\) | \(\ln(10^{10}A_s)\) | \(n_s\) |
| --- | --- | --- | --- | --- | --- | --- |
| Planck 2018 (PR3) | 1.099 | 1.025 | 1.006 | 1.018 | 1.053 | 1.231 |
| Planck 2013 (PR1) | 1.174 | 1.032 | 1.012 | 1.037 | 1.037 | 1.162 |

**Table 5.** *Inflation of the six cosmological uncertainties caused by marginalising over the nuisance parameters rather than fixing them, computed as a Gaussian conditional on the published chain. A value of \(1.00\) would mean the extra freedom costs the cosmology nothing. **[indicated]**: this is a conditional estimated under a Gaussian approximation to the posterior, not a rerun with the nuisances fixed.*

Fixed one group at a time, no group moves any of the six by more than \(5\) per cent
except the point sources and the SZ–CIB group, each of which accounts for about \(4.6\) per
cent of the width of \(n_s\) at Planck 2018. At WMAP, where there is a single nuisance
parameter and the conditional is exact, the largest effect on any of the six is \(1.1\) per
cent, through a correlation of \(+0.149\) between \(A_\mathrm{SZ}\) and \(\Omega_b h^2\) at the
7-year vintage.

# 4. Results

## 4.1. The counts

#### At Planck 2018, 56 numbers had to be supplied before the model could be compared
with the sky, of which 27 were varied and 6 are cosmological. **[demonstrated]**

All three counts are read from the run's own
configuration file and the shipped likelihood packages, name by name. The count including
enumerable hard-coded numbers is 68 and is a lower bound, because a number that no shipped
file exposes cannot be counted at all and was not estimated.

#### The Planck 2018 likelihood uses 2354 data points, of which about 1067 are
independent. **[demonstrated]**

The high-multipole part contributes 2289, which reproduces
the collaboration's own published degrees of freedom, and the effective count after the
bandpower correlations is 1058 for that component and 1067 for the two components that ship
a covariance. Correlations cost roughly a factor of two in temperature and polarisation
together and a factor of three in temperature alone; they do not change the order of
magnitude.

#### Under the primary rule, ten of the 21 sampled nuisance parameters at Planck 2018
were supplied by their priors rather than measured by the data, five were determined by the
data, and two floated. **[demonstrated]**

The counts move to 8, 6 and 2 under the divergence rule and to 5, 7 and
1 under the widened rule, with the intermediate class absorbing the difference. At Planck
2013 the pattern is different and more of the parameters are unconstrained: 2 supplied,
4 determined, 5 floating out of 14.

#### The extra parameters are very nearly separable from the cosmology.
**[indicated]**

Marginalising over the nuisances rather than fixing them inflates the six
cosmological uncertainties by factors between \(1.006\) and \(1.231\) at Planck 2018 and
between \(1.012\) and \(1.174\) at Planck 2013. The largest single effect anywhere in the
series is \(23\) per cent, on \(n_s\) at Planck 2018.

## 4.2. The series

| year | release | \(P_\mathrm{field}\) | varied | \(P_\mathrm{full}\) | status | \(N_1\) | \(N_2\) | \(N_1\) unbinned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2003 | WMAP 1-year | 6 | 6 | 6 | floor | 1348 | 1348 | 1348 |
| 2006 | WMAP 3-year | 6 | 7 | 7 | floor | 1492 | 1492 | 1492 |
| 2008 | WMAP 5-year | 6 | 7 | 7 | floor | 1492 | 1492 | 1492 |
| 2011 | WMAP 7-year | 6 | 7 | 7 | floor | 2042 | 2042 | 2042 |
| 2013 | WMAP 9-year | 6 | 7 | 7 | floor | 2042 | 2042 | 2042 |
| 2013 | Planck 2013 | 6 | 20 | 24 | complete | 7245 | 2592 | 7245 |
| 2015 | Planck 2015 | 6 | 21 | 21 | floor | 877 | 327 | 8205 |
| 2018 | Planck 2018 | 6 | 27 | 56 | complete | 2354 | 678 | 22930 |

**Table 6.** *The series, 2003 to 2018. Multipole ranges are those actually used. The data combination differs by row, which is deliberate — each release is audited at its own headline baseline — and it means a trend read down a column is in part a trend in what was observed. Two anomalies in this table carry their explanations here: the two \(P_\mathrm{full}\) entries marked *floor* are lower bounds, because those releases distribute no sampler configuration or their chains could not be retrieved; and \(N_1\) as distributed *falls* between 2013 and 2015, which happens only because Planck began binning its spectra into bandpowers in 2015 while every earlier release worked at multipole resolution. The last column repeats the count at multipole resolution, which is the like-for-like comparison.*

| release | data combination | multipole ranges used |
| --- | --- | --- |
| WMAP 1-year | TT \(+\) TE, 1-year | TT 2–900; TE 2–450 |
| WMAP 3-year | TT \(+\) TE \(+\) low-\(\ell\) polarisation | TT 2–1000; TE 2–450; EE, BB 2–23 |
| WMAP 5-year | as 3-year | TT 2–1000; TE 2–450; EE, BB 2–23 |
| WMAP 7-year | as 3-year | TT 2–1200; TE 2–800; EE, BB 2–23 |
| WMAP 9-year | as 3-year | TT 2–1200; TE 2–800; EE, BB 2–23 |
| Planck 2013 | Planck \(+\) WMAP polarisation | TT 2–2500; TE, EE, BB 2–32 |
| Planck 2015 | Planck TT \(+\) lowTEB | TT 2–2508; TE, EE, BB 2–29 |
| Planck 2018 | TT,TE,EE \(+\) lowE \(+\) lensing | TT 2–2508; TE 30–1996; EE 2–1996; \(\phi\phi\) 8–400 |

**Table 7.** *Data combinations and multipole ranges for the rows of Table 6.*

Figure 4 draws the same numbers.

![Figure 4. Parameter counts and data-point counts across eight releases, on a logarithmic scale. The lowest curve is flat by construction: every release states six. The dip in the as-distributed data-point count at Planck 2015 is a binning convention and not a loss of data, which is why the count at multipole resolution is drawn beside it. The two parameter curves for WMAP and for Planck 2015 are floors, because those releases distribute no sampler configuration or their chains could not be retrieved.](figures/series.png)

#### Between 2003 and 2018 the sampled parameter count grew by a factor of \(4.5\) and
the data-point count at multipole resolution by a factor of \(17.0\). **[demonstrated]**

This is the comparison the table supports cleanly, because the sampled count is the only
parameter column available for all eight rows. The wider count grew by \(9.3\) over the same
period, from 6 to 56, but that factor mixes a real increase with an increase in what the
archives publish: the WMAP releases distribute no sampler configuration, so their fixed
parameters cannot be counted at all and their \(P_\mathrm{full}\) is their \(P_\mathrm{varied}\) by
default. Read as each release distributes its own data vector, the data-point count grew
by only \(1.7\), and the entire difference between \(1.7\) and \(17.0\) is Planck's decision to
bin its spectra.

#### The ratio \(N/P\) at Planck 2018 spans \(4.3\) orders of magnitude across defensible
conventions. **[demonstrated]**

Against \(P_\mathrm{full}=56\) it is \(12\) under \(N_2\), \(42\)
under \(N_1\), \(409\) under \(N_1\) at multipole resolution and \(2.6\times10^{5}\) under \(N_3\).
Against \(P_\mathrm{field}=6\) it is \(392\) under \(N_1\). No claim in this paper turns on the
value of this ratio; it is reported as arithmetic.

## 4.3. Robustness

#### Binning is the largest single convention effect, and it is larger than anything
else in this work. **[demonstrated]**

The same Planck 2018 high-multipole data give \(613\)
data points binned and coadded over frequencies, \(2289\) binned and per cross-spectrum,
\(6413\) unbinned and coadded, or \(22865\) unbinned and per cross-spectrum: a factor of 37
between the extremes. The like-for-like comparison against Planck 2013 is unbinned per
cross-spectrum against unbinned per cross-spectrum, \(22865\) against \(7104\). The \(7104\) is
the high-multipole likelihood alone; the \(7245\) of Table 3 adds the 141
low-multipole points.

#### No other convention changes an ordering. **[demonstrated]**

Counting or
omitting the BB spectrum, which carries no signal in the baseline model, moves 22
of 2042 points at WMAP 9-year and 28 of 877 at Planck 2015, under 4 per cent everywhere.
Reading the Planck 2015 low-multipole component as the joint temperature-and-polarisation
likelihood rather than as temperature alone moves that release's total from 793 to 877, 11
per cent, and leaves its high-multipole 765 untouched. Using the shipped per-multipole sky
fractions instead of unity reduces the sky-mode count by 24 per cent at WMAP 1-year and 32
per cent at WMAP 9-year, so the upper bound overstates by less than a factor of \(1.5\).

## 4.4. Null and grey outcomes

Four things this work set out to measure could not be measured, and one estimator failed.

- **Planck 2015 has no classification and no second measurement.** **[not reproducible]** Its baseline chain could not be retrieved from the archive after repeated attempts across several phases of work. Its data-point count is unaffected, because its likelihood package was retrieved and read like every other Planck row.
- **Planck 2013's data-point counts are **[indicated]**, not **[demonstrated]**.** The CAMspec likelihood data product could not be retrieved, so the multipole ranges for that vintage come from [5] rather than from a likelihood file. The identity of all three components is independently confirmed by the run's own configuration.
- **The effective count \(N_4\) does not exist for any WMAP vintage.** **[not reproducible]** This is structural: the WMAP likelihood rebuilds its Fisher matrix from the model spectrum at every call, so no bandpower covariance is stored in any shipped file. There is nothing an archive could have supplied.
- **The WMAP nuisance prior is inferred, not read.** **[indicated]** No WMAP release distributes its sampler configuration. The chains name a parameter file that the archive does not ship, and a search of all four likelihood code distributions finds no prior on \(A_\mathrm{SZ}\). The range used is the chain's own support.
- **The pre-specified fallback estimator for the second measurement has no usable window at 21 dimensions**, as described in Section 3. This is reported as a property of the method rather than of the data.

## 4.5. What was expected, and what was wrong

Seven possible outcomes were registered before the first number was computed, four of
which would support the six-parameter description and three of which would count against
it. The verdicts:

1. *The nuisance parameters are in the main pinned by external priors.* Partly, and only at Planck 2018: 10 of 21 supplied and 4 more intermediate. At Planck 2013, 2 of 14.
2. *They are pinned while the six stay sharp.* Occurred. All six are determined at both Planck vintages and inflate by at most \(1.231\).
3. *\(N\) grew at least as fast as \(P\).* Convention-dependent, and this is the honest answer. At multipole resolution it occurred; as each release distributes its data vector it did not; the difference is entirely binning.
4. *The counts are stable under alternative conventions.* Did not occur, for \(N\): a factor of 37. \(P\) is steadier.
5. *A substantial number of parameters float and their number grew.* Did not occur. Floating: 1 of 1 at WMAP, 5 of 14 at Planck 2013, 2 of 21 at Planck 2018.
6. *The six depend strongly on the nuisance treatment.* Did not occur. The largest movement is \(23\) per cent.
7. *Parameters are held fixed at values themselves fitted to the same data elsewhere.* Occurred, in a weak and disclosed form, discussed below.

The expected outcome was recorded in advance as: the wider total at Planck 2018 lands
between twenty and forty; a clear majority of the non-cosmological parameters turn out
prior- or data-dominated rather than floating; and \(N\) exceeds \(P\) by three or four orders
of magnitude on any defensible convention. Two of those three clauses are wrong.

- The wider total is 56, above the predicted band, and 68 with the hard-coded numbers. What lands inside the band is the sampled count, 27 — which is not the count the prediction was about.
- The middle clause occurred: 15 of 21 are supplied or determined, against 2 floating.
- \(N\) does *not* exceed \(P\) by three or four orders of magnitude on any defensible convention. Under the convention designated in advance as the field's own, \(N/P_\mathrm{full}\) at Planck 2018 is about 42 — between one and two orders of magnitude. The advance claim that the ratio stays at three to four orders either way is false as written and is withdrawn here.

Both errors run in the direction that reduces the apparent margin of the result. They are
reported because that is the direction an author has no incentive to report.

## 4.6. The one dependency worth naming

At Planck 2018 six Galactic dust amplitudes in the EE spectra are held fixed at 0.055,
0.040, 0.094, 0.086, 0.21 and 0.70, at values estimated from Planck's own 353 GHz maps,
while the six corresponding TE amplitudes are varied under Gaussian priors. Several
correlated-noise, sub-pixel and beam-leakage template amplitudes are likewise held at
values taken from the collaboration's end-to-end simulations. The 353 GHz maps are not the
data entering the likelihood, which are the 100, 143 and 217 GHz half-mission
cross-spectra, but they are the same instrument observing the same sky. The collaboration
states both the fixing and its reason: opening the amplitudes up drives the
\(100\times143\) dust contribution to values inconsistent with the 353 GHz estimates
[1]. This is a disclosed dependency and it is recorded as such, not as a
finding against the release. **[holds up]**

# 5. Limitations

#### Half the series is a floor, not a count.

Five WMAP rows and one Planck row
report \(P_\mathrm{full}\) as a lower bound, because no WMAP release distributes its sampler
configuration and the Planck 2015 chains could not be retrieved. The growth factor of \(9.3\)
in the wider count is therefore partly a growth in archival practice. The sampled count is
the honest column for a trend, and it grows by \(4.5\).

#### The classification depends on a convention with more leverage than its
boundaries.

Taking the standard deviation of a flat prior on \([a,b]\) to be
\((b-a)/\sqrt{12}\) rather than the raw range \(b-a\) changes every flat-prior ratio by
\(\sqrt{12}\approx3.464\). That single choice moves more parameters between classes than
moving the class boundaries does. The prior ranges are printed beside the ratios in
Appendix A so that a reader who prefers the other convention can rescale.

#### The second measurement is a Gaussian approximation.

It is a conditional
computed from the chain's covariance, not a rerun with the nuisances fixed. Where the
posterior is not Gaussian the numbers in Table 5 will be wrong in an unknown
direction. That is why they are labelled **[indicated]**.

#### The sky-mode count is an upper bound.

It is quoted at \(f_\mathrm{sky}=1\)
throughout, and no sky fraction is assumed where a release does not ship one. Where a shipped file gives the sky fraction, the true value is 24 to 32 per cent
lower.

#### Some numbers cannot be counted at all.

Values inside the binary payload of a
likelihood package, the fiducial spectrum entering a covariance matrix, a point-source flux
cut: these are choices that change the answer and are not enumerable from the shipped files.
They are not estimated, and \(P_\mathrm{full}\) including hard-coded numbers is a floor because
of them.

#### An alternative reading of the same result.

Everything reported here is
consistent with the view that the count of 56 is an accounting artefact of no physical
interest, and Section 6 makes that case as strongly as it can be made.

# 6. Discussion

## 6.1. The objection that counting is a category error

The strongest objection available to a defender of the six-parameter description is that
this whole exercise commits a category error, and it deserves to be stated properly before
it is answered.

A cosmological model is a statement about the universe. The physical densities, the
acoustic scale, the optical depth, the amplitude and the tilt are quantities of that kind:
each is a property of the universe, each would have the value it has whether or not anyone
built a telescope, and each is what the theory is for. A dust amplitude in the TE spectrum
at \(143\times217\) GHz is not a quantity of that kind. It is a property of the Galaxy as
seen through a particular horn at a particular frequency behind a particular mask, and it
exists only because the measurement was made from inside a dusty galaxy with an instrument
of finite beam. To place the two on one list and report a total is to commit the same error
as reporting that a thermometer reading required six physical constants and twenty-one
machining tolerances. The tolerances are real, they must be modelled, and they are not part
of the physics.

The second half of the objection is stronger than the first. Once the data are compressed to
foreground-marginalised bandpowers, which the collaboration ships as a separate likelihood,
the foreground parameters are gone and the cosmology is unchanged. If a set of numbers can
be integrated away with no effect on the result, in what sense were they ever parameters of
the model? The collaboration has in effect already performed the experiment that answers the
question, and the answer is that the six survive the removal of the twenty-one.

Nor is anything hidden. The release devotes tens of pages to these parameters, tabulates
every prior, and states which are fixed and why. To recount them and report a larger number
is at best a restatement of the collaboration's own tables.

## 6.2. The answer, and what is conceded in it

The first half of the objection is correct about the nature of the parameters and this
paper concedes it without reservation. A Galactic dust amplitude is instrument-and-sky
description and is not a claim about cosmology. Nothing here counts a nuisance parameter as
though it were a cosmological one; that is precisely why the counts are reported side by
side and never one in place of the other, and why the classification of
Section 3 exists at all. The whole point of separating supplied from
determined from floating is that these parameters are not all the same kind of thing, and
neither are they the same kind of thing as the six.

What the objection does not establish is that the total is uninteresting, and two things
about it are. First, the count answers a question about description length rather than
about ontology. “Six parameters fit the whole cosmic microwave background” is a claim about how many numbers
must be supplied before the model reproduces the data, and the honest answer at Planck 2018
is 6 cosmological and varied, 21 further varied alongside them, and 29 more held at values
chosen elsewhere. Every one of those numbers had to be supplied by somebody before a
likelihood could be evaluated. That is a fact about the description, and it is fully
compatible with every non-cosmological number being exactly what the objection says it is.
Second, where the numbers came from is not always outside: ten of the 21 are supplied by
their priors, and for the six fixed EE dust amplitudes the release itself identifies the
source as another frequency channel of the same instrument observing the same sky.

The second half of the objection is answered by measurement rather than by argument, and
the measurement supports it. Marginalising over the nuisances rather than fixing them
inflates the six cosmological uncertainties by between \(1.006\) and \(1.231\). The six barely
move; the extra freedom is very nearly separable from the cosmology; and this paper reports
that as a result in the collaboration's favour, because it is one. What the marginalisation
does not do is make the numbers unnecessary. The compressed likelihood is built by first
fitting the foreground model and then integrating it out, so it carries the foreground
parameters in its covariance rather than in its parameter vector: its data vector has 613
entries and one nuisance parameter left, and those 613 entries were produced by a fit that
varied 21. Moving a number from the parameter vector into the covariance changes where it
is written down, not whether it had to be chosen.

The third part of the objection is conceded entirely. Nothing here alleges concealment and
no sentence should be read as doing so. Every number counted was read out of a file the
collaboration published or a table in a paper it wrote.

## 6.3. Two further objections

#### That the data-point count was chosen to flatter the argument.

Largely conceded,
and it is why four conventions are reported rather than one, why each was defined in writing
before any number was computed, and why the multipole range appears in every row. Three
things limit the damage: two of the four counts have published identities and are not this
paper's inventions; the elasticity is bounded and printed in full rather than selected from;
and no claim here turns on the value of the ratio. Where the elasticity does bite is the
series, and the table concedes it in its own caption.

#### That the series compares things that are not comparable.

Conceded, and it is why
the data combination is a column of Table 7 rather than a footnote. Each
release is audited at its own headline baseline, which is the only choice that does not
require inventing runs nobody performed. As a partial mitigation, the Planck 2018
temperature-only high-multipole likelihood was counted beside the baseline: it gives
\(N_1=765\) and an effective count of \(269.8\), against \(765\) and \(268.1\) for the 2015
temperature-only likelihood, so the two temperature-only rows can be compared at equal data
content.

## 6.4. Where this sits historically

The direction of travel across these fifteen years is not one-way. The parameter vector of
the high-multipole likelihood grew from 14 nuisance parameters in 2013 to 21 in 2018, but
part of that growth is polarisation data that did not exist in the earlier baseline, and
over the same period one class of parameter left the vector entirely: 19 beam eigenmode
amplitudes in 2013 became zero sampled modes in 2015 and 2018, and 60 beam-leakage
amplitudes present in 2015 are absent in 2018. Both changes moved uncertainty from the
parameter vector into the covariance matrix, which reduces the count without reducing the
number of things that had to be decided. A count of the parameter vector alone therefore
understates the stability of the description as much as it overstates its growth, and that
is a reason to report the counts in several forms rather than one.

# 7. Conclusion

The six-parameter description of the cosmic microwave background is accurate about what it describes and
incomplete as a count of what must be supplied. At Planck 2018 the complete count is 27
varied and 56 supplied, against 2354 data points of which roughly 1067 are independent.
Ten of the 21 sampled nuisance parameters were supplied by their priors rather than measured
by the data; five were measured, and are genuine measurements of the foreground sky; two
floated. The extra freedom costs the cosmological parameters at most 23 per cent of their
width. Across the series from 2003 to 2018 the sampled count grew by \(4.5\) and the
data-point count at multipole resolution by \(17.0\).

These are ratios that any physical model would be pleased to have, and the arithmetic says
so. What the audit adds is precision about what the six means and what it costs: not that
the six is a fiction, but that it is the cosmological subset of a longer list, that the
remainder is dominated by numbers the microwave data did not themselves determine, and that
the longer list is nowhere hidden — only nowhere assembled.

# Appendix A. The Planck 2018 parameter lists

Every entry below is read from the run's own configuration file or from the shipped prior
file of the likelihood. The ratio \(r\) is the marginalised posterior width divided by the
prior width, and the class is that of the primary rule.

| symbol | name | prior | \(\sigma_\mathrm{prior}\) | \(r\) | class |
| --- | --- | --- | --- | --- | --- |
| symbol | name | prior | \(\sigma_\mathrm{prior}\) | \(r\) | class |
| \(\Omega_b h^2\) | `omegabh2` | flat \([0.005, 0.1]\) | 0.027424 | 0.0053 | determined |
| \(\Omega_c h^2\) | `omegach2` | flat \([0.001, 0.99]\) | 0.28550 | 0.0041 | determined |
| \(100\theta_\mathrm{MC}\) | `theta` | flat \([0.5, 10.0]\) | 2.7424 | 0.0001 | determined |
| \(\tau\) | `tau` | flat \([0.01, 0.8]\) | 0.22805 | 0.0320 | determined |
| \(\ln(10^{10}A_s)\) | `logA` | flat \([1.61, 3.91]\) | 0.66395 | 0.0213 | determined |
| \(n_s\) | `ns` | flat \([0.8, 1.2]\) | 0.11547 | 0.0360 | determined |
| \(y_\mathrm{cal}\) | `calPlanck` | Gaussian \(1.0\pm0.0025\) | 0.0025 | 0.9780 | supplied |
| \(A^\mathrm{CIB}_{217}\) | `acib217` | flat \([0, 200]\) | 57.735 | 0.1142 | determined |
| \(\xi^\mathrm{tSZ-CIB}\) | `xi` | flat \([0, 1]\) | 0.28868 | 0.9871 | floating |
| \(A^\mathrm{tSZ}_{143}\) | `asz143` | flat \([0, 10]\) | 2.8868 | 0.6844 | partial |
| \(A^\mathrm{PS}_{100}\) | `aps100` | flat \([0, 400]\) | 115.47 | 0.2433 | determined |
| \(A^\mathrm{PS}_{143}\) | `aps143` | flat \([0, 400]\) | 115.47 | 0.0671 | determined |
| \(A^\mathrm{PS}_{143\times217}\) | `aps143217` | flat \([0, 400]\) | 115.47 | 0.0794 | determined |
| \(A^\mathrm{PS}_{217}\) | `aps217` | flat \([0, 400]\) | 115.47 | 0.0871 | determined |
| \(A^\mathrm{kSZ}\) | `aksz` | flat \([0, 10]\) | 2.8868 | 0.8443 | floating |
| \(A^{\mathrm{dust}TT}_{100}\) | `kgal100` | Gaussian \(8.6\pm2.0\) | 2.0 | 0.9150 | supplied |
| \(A^{\mathrm{dust}TT}_{143}\) | `kgal143` | Gaussian \(10.6\pm2.0\) | 2.0 | 0.8816 | supplied |
| \(A^{\mathrm{dust}TT}_{143\times217}\) | `kgal143217` | Gaussian \(23.5\pm8.5\) | 8.5 | 0.3846 | partial |
| \(A^{\mathrm{dust}TT}_{217}\) | `kgal217` | Gaussian \(91.9\pm20.0\) | 20.0 | 0.3618 | partial |
| \(A^{\mathrm{dust}TE}_{100}\) | `galfTE100` | Gaussian \(0.13\pm0.042\) | 0.042 | 0.9028 | supplied |
| \(A^{\mathrm{dust}TE}_{100\times143}\) | `galfTE100143` | Gaussian \(0.13\pm0.036\) | 0.036 | 0.8172 | supplied |
| \(A^{\mathrm{dust}TE}_{100\times217}\) | `galfTE100217` | Gaussian \(0.46\pm0.09\) | 0.09 | 0.9454 | supplied |
| \(A^{\mathrm{dust}TE}_{143}\) | `galfTE143` | Gaussian \(0.207\pm0.072\) | 0.072 | 0.7471 | supplied |
| \(A^{\mathrm{dust}TE}_{143\times217}\) | `galfTE143217` | Gaussian \(0.69\pm0.09\) | 0.09 | 0.8879 | supplied |
| \(A^{\mathrm{dust}TE}_{217}\) | `galfTE217` | Gaussian \(1.938\pm0.54\) | 0.54 | 0.5036 | partial |
| \(c_{100}\) | `cal0` | Gaussian \(1.0002\pm0.0007\) | 0.0007 | 0.8751 | supplied |
| \(c_{217}\) | `cal2` | Gaussian \(0.99805\pm0.00065\) | 0.00065 | 0.9573 | supplied |

**Table 8.** *The 27 quantities varied in the Planck 2018 baseline run.*

| name | value | where the value comes from |
| --- | --- | --- |
| name | value | where the value comes from |
| `galfEE100` | 0.055 | centre of a Gaussian prior the shipped prior file declares |
| `galfEE100143` | 0.040 | as above |
| `galfEE100217` | 0.094 | as above |
| `galfEE143` | 0.086 | as above |
| `galfEE143217` | 0.21 | as above |
| `galfEE217` | 0.70 | as above |
| `calEE0` | 1.021 | as above |
| `calEE1` | 0.966 | as above |
| `calEE2` | 1.040 | as above |
| `Acnoisee2e100` | 1.0 | value stated in the run configuration; no source given there |
| `Acnoisee2e143` | 1.0 | as above |
| `Acnoisee2e217` | 1.0 | as above |
| `Asbpx100TT` | 1.0 | as above |
| `Asbpx143TT` | 1.0 | as above |
| `Asbpx143217TT` | 1.0 | as above |
| `Asbpx217TT` | 1.0 | as above |
| `Asbpx100EE` | 1.0 | as above |
| `Asbpx100143EE` | 1.0 | as above |
| `Asbpx100217EE` | 1.0 | as above |
| `Asbpx143EE` | 1.0 | as above |
| `Asbpx143217EE` | 1.0 | as above |
| `Asbpx217EE` | 1.0 | as above |
| `calPol` | 1.0 | as above |
| `galfEEindex` | \(-2.4\) | as above |
| `galfTEindex` | \(-2.4\) | as above |
| `ncib` | \(-1.3\) | as above |
| `deltazrei` | 0.5 | modelling convention, the sampler's default, no stated source |
| `mnu` | 0.06 | chosen minimal neutrino mass sum under a normal hierarchy |
| `nnu` | 3.046 | standard neutrino decoupling calculation |

**Table 9.** *The 29 quantities held fixed at a chosen value in the Planck 2018 baseline run, and counted in the wider parameter count. The first 26 are held at values determined outside this fit; the last three are fixed from theory or convention.*

Fourteen further quantities are fixed at the values that state the boundary of the model
and are reported separately rather than added to the wider count: the lensing amplitude
rescalings at unity, the isocurvature amplitude, the dark-matter annihilation efficiency,
the sterile-neutrino mass, the running and the running of the running of the tilt, the
tensor tilt and its running, the spatial curvature, the tensor-to-scalar ratio, and the
dark-energy equation of state at \(-1\) with no evolution. Twelve numbers are hard-coded and
enumerable: the pivot scale \(0.05 \mathrm{Mpc}^{-1}\), the two hard bounds on \(H_0\) at 40
and 100, and the multipole and bin counts of the four likelihood components.

# Appendix B. The multipole cuts of the Planck 2018 high-multipole likelihood

Read from the likelihood's own selection mask and bin edges, not from a paper. The sum is
the 2289 of Table 3, and all sixteen rows agree with the published table of cuts
[1].

| spectrum, channel pair | \(\ell_\mathrm{min}\) | \(\ell_\mathrm{max}\) | bins | spectrum, channel pair | \(\ell_\mathrm{min}\) | \(\ell_\mathrm{max}\) | bins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TT \(100\times100\) | 30 | 1197 | 136 | TE \(100\times100\) | 30 | 999 | 114 |
| TT \(143\times143\) | 30 | 1996 | 199 | TE \(100\times143\) | 30 | 999 | 114 |
| TT \(143\times217\) | 30 | 2508 | 215 | TE \(100\times217\) | 505 | 999 | 55 |
| TT \(217\times217\) | 30 | 2508 | 215 | TE \(143\times143\) | 30 | 1996 | 199 |
| EE \(100\times100\) | 30 | 999 | 114 | TE \(143\times217\) | 505 | 1996 | 140 |
| EE \(100\times143\) | 30 | 999 | 114 | TE \(217\times217\) | 505 | 1996 | 140 |
| EE \(100\times217\) | 505 | 999 | 55 |  |  |  |  |
| EE \(143\times143\) | 30 | 1996 | 199 | TT subtotal 765 |  |  |  |
| EE \(143\times217\) | 505 | 1996 | 140 | TE subtotal 762 |  |  |  |
| EE \(217\times217\) | 505 | 1996 | 140 | EE subtotal 762 |  |  |  |

A trap worth recording for anyone repeating this: the header of the likelihood package
declares 645 bins, and 645 is not the length of the data vector. It is the binning
operator applied to each of three spectra, \(215\times3\). The data vector is longer, because
each bin is measured by several frequency cross-spectra, and shorter than \(215\times21\),
because the selection mask drops most channel pairs in most bins. The correct answer, 2289,
follows only from the mask.

# Appendix C. The Planck 2013 nuisance parameters

Table 10 lists the 14 nuisance parameters sampled in the Planck 2013
baseline run, with the ratio of posterior to prior width and the class each falls in.

| symbol | name | \(r\) | class | note |
| --- | --- | --- | --- | --- |
| \(A^\mathrm{PS}_{100}\) | `aps100` | 0.5748 | partial |  |
| \(A^\mathrm{PS}_{143}\) | `aps143` | 0.1721 | determined |  |
| \(A^\mathrm{PS}_{217}\) | `aps217` | 0.1274 | determined |  |
| \(A^\mathrm{CIB}_{143}\) | `acib143` | 0.9244 | floating |  |
| \(A^\mathrm{CIB}_{217}\) | `acib217` | 0.3226 | determined | borderline |
| \(A^\mathrm{tSZ}_{143}\) | `asz143` | 0.9548 | floating |  |
| \(r^\mathrm{PS}\) | `psr` | 0.2766 | determined |  |
| \(r^\mathrm{CIB}\) | `cibr` | 0.7637 | floating |  |
| \(n^\mathrm{CIB}\) | `ncib` | 0.6203 | partial |  |
| \(c_{100}\) | `cal0` | 0.9936 | supplied | prior from the release's table |
| \(c_{217}\) | `cal2` | 0.9153 | supplied | prior from the release's table |
| \(\xi^\mathrm{tSZ-CIB}\) | `xi` | 0.9977 | floating |  |
| \(A^\mathrm{kSZ}\) | `aksz` | 0.9853 | floating |  |
| \(\beta_1\) | `bm_1_1` | 0.5666 | partial | prior from the release's table |

**Table 10.** *The 14 nuisance parameters sampled in the Planck 2013 baseline run, with the ratio of posterior to prior width and the class under the primary rule. Three of the priors — for the two relative calibrations and the beam eigenmode amplitude — are Gaussians applied inside the likelihood module rather than through the sampler, so they do not appear in the run's configuration file at all; they are taken from the release's own prior table [6]. Under the configuration-only reading those three would be classed determined rather than supplied or partial, and the note in the last column marks them.*

Six of the flat-prior parameters at Planck 2013 and two at Planck 2018 return a negative
Kullback–Leibler divergence under the Gaussian form used for the alternative rule. That is
not an error in the divergence: it is what the Gaussian form returns when the posterior is
indistinguishable from a flat prior, and those parameters are exactly the ones the primary
rule calls floating. The affected entries are marked wherever the divergence is reported.

# Appendix D. Self-examination

Five standard failure modes of this kind of count were worked through explicitly.

1. *Reading a parameter list from the wrong likelihood variant.* The run writes a file naming its four likelihood objects, and exactly those four directories were opened. The distribution ships variants that would have been wrong: a temperature-only high-multipole likelihood, whose data vector is 765 rather than 2289, a foreground-marginalised variant, and two wrong-spectrum low-multipole likelihoods.
2. *Confusing the baseline run with an extension run.* Settled by the file stem, which carries no extension token, and independently confirmed because the recovered multipole cuts and the recovered \(N_1\) reproduce the release's published baseline numbers.
3. *Counting a derived parameter as a sampled one.* Checked three ways: against the sampler's own configuration rather than only against the naming convention of the parameter-name file; through the advance sanity check that all six cosmological parameters classify as determined, which a derived quantity could not have done for want of a prior; and directly in the per-vintage tables, where \(H_0\), \(\sigma_8\), \(\Omega_m\), \(\Omega_\Lambda\), the age, the reionisation redshift and the sound horizon all carry the derived class at both vintages.
4. *Missing that a parameter is fixed in one release and varied in the next.* This is a real migration in this series and it is documented at both ends, for the beam eigenmodes and the beam-leakage templates.
5. *Chain burn-in not removed.* The pooled weighted standard deviations reproduce the shipped summaries to better than \(10^{-4}\) with no cut and to only \(10^{-3}\) with one, which is the signature of chains distributed with the transient removed.

One documentary conflict was found and is reported here rather than resolved silently. The
two Planck 2018 papers disagree by one about the size of the low-multipole data vector: one
gives 27 degrees of freedom for the low-multipole temperature and polarisation likelihoods
over a range it prints as \(\ell=2\) to \(29\), under a caption defining that column as the
number of multipoles, and the other writes 28 for the same likelihood
[1, 2]. The shipped files read \(\ell_\mathrm{min}=2\) and
\(\ell_\mathrm{max}=29\), and the polarisation package states a mode count of 28 explicitly.
This work uses 28. Every other entry in the same table matched exactly, so this is a local
slip rather than a systematic disagreement.

# Data and code availability

The record of the work is released with the paper. The analysis plan, frozen before the
first number was computed and not revised afterwards, is `METHOD.md`; the decisions
taken without asking, each with its reason and the consequence if it is wrong, are in
`ASSUMPTIONS.md`; every deviation from a published value, with the protocol used to
search for its cause and its final status, is in `DISCREPANCIES.md`.

The code that produced every number and every figure here is released with it:
`code/param_audit.py` for the parameter tables, `code/classify.py` for the
prior and posterior widths and the classification, `code/nuisance_impact.py` for
the Gaussian conditional, `code/clikdata.py` and `code/count_n.py` for the
data-point counts read out of the likelihood packages, `code/build_series.py` for
the series, and `code/make_figures.py` for the figures. The analysis ran
under Python 3.12.13 with numpy 2.5.2 and astropy; the full environment is recorded in
`results/env-2026-09-08.json`. The repository is
https://github.com/Calculemus1685/t003-cmb-parameter-count.

All data used are public. The Planck likelihood packages and the Planck parameter chains
of the 2013 and 2018 releases were obtained from the Planck Legacy Archive at
https://pla.esac.esa.int/; the WMAP likelihood codes for all five releases and the
parameter chains for the 3-, 5-, 7- and 9-year releases from NASA LAMBDA at
https://lambda.gsfc.nasa.gov/. Forty downloads are logged with URL, retrieval date,
byte count and SHA-256 in `data/download_log.json`. Four archive products could
not be retrieved, and no result here depends on them except as stated in the text: the
Planck 2015 baseline and TT,TE,EE parameter chains, the Planck 2013 CAMspec likelihood
data product, and the Planck 2018 parameter-table archive.

# Closing note

Results in science are never final. The findings reported here depend on the data,
methods and sources available at the date of this paper. Further investigation,
independent repetition and criticism are welcome.

# References

1. Planck Collaboration, *Planck 2018 results. V. CMB power spectra and likelihoods*, arXiv:1907.12875.
2. Planck Collaboration, *Planck 2018 results. VI. Cosmological parameters*, arXiv:1807.06209.
3. Planck Collaboration, *Planck 2015 results. XI. CMB power spectra, likelihoods, and robustness of parameters*, arXiv:1507.02704.
4. Planck Collaboration, *Planck 2015 results. XIII. Cosmological parameters*, arXiv:1502.01589.
5. Planck Collaboration, *Planck 2013 results. XV. CMB power spectra and likelihood*, arXiv:1303.5075.
6. Planck Collaboration, *Planck 2013 results. XVI. Cosmological parameters*, arXiv:1303.5076.
7. D. N. Spergel et al., *First year Wilkinson Microwave Anisotropy Probe (WMAP) observations: determination of cosmological parameters*, arXiv:astro-ph/0302209.
8. G. Hinshaw et al., *First year WMAP observations: the angular power spectrum*, arXiv:astro-ph/0302217.
9. L. Verde et al., *First year WMAP observations: parameter estimation methodology*, arXiv:astro-ph/0302218.
10. D. N. Spergel et al., *WMAP three year observations: implications for cosmology*, arXiv:astro-ph/0603449.
11. L. Page et al., *Three year WMAP observations: polarization analysis*, arXiv:astro-ph/0603450.
12. G. Hinshaw et al., *Three-year WMAP observations: temperature analysis*, arXiv:astro-ph/0603451.
13. J. Dunkley et al., *Five-year WMAP observations: likelihoods and parameters from the WMAP data*, arXiv:0803.0586.
14. E. Komatsu et al., *Five-year WMAP observations: cosmological interpretation*, arXiv:0803.0547.
15. D. Larson et al., *Seven-year WMAP observations: power spectra and WMAP-derived parameters*, arXiv:1001.4635.
16. E. Komatsu et al., *Seven-year WMAP observations: cosmological interpretation*, arXiv:1001.4538.
17. C. L. Bennett et al., *Nine-year WMAP observations: final maps and results*, arXiv:1212.5225.
18. G. Hinshaw et al., *Nine-year WMAP observations: cosmological parameter results*, arXiv:1212.5226.
