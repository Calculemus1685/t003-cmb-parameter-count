# Method — how P, N and the parameter classification are counted

Task T003, "Is ΛCDM a six-parameter model? The Planck likelihood, counted."
Workspace `cosmology`. Written in Phase 2, on 2026-09-08, **before any number was
computed**: at the time of writing, no analysis code exists in `code/` beyond the three
retrieval and file-handling scripts of Phase 1, and nothing has been counted, fitted or
classified.

**This file is frozen.** Constitution §6.1 and brief §3 require it to be written in
advance and not revised. If a rule below turns out to be unworkable, the rule is *not*
edited: the departure is recorded in `DISCREPANCIES.md` with its reason, and both the
result under the original rule and the result under the departure are reported, so that
a reader can see what the change bought. The only edits permitted here are the
correction of a typographical error that does not change a rule.

Environment: `~/miniforge3/envs/agsci/bin/python`; versions recorded in
`results/env-2026-09-08.json`.

---

## 1. What would count as support, written before looking

Constitution §6.1 forbids beginning an analysis without first recording what a
*supporting* outcome would look like. Brief §3 fixes the list; it is reproduced here
because this is the file that is frozen.

**Outcomes that would support the field's six-parameter economy claim.**

1. The non-cosmological parameters are in the main tightly constrained by *external*
   priors — the posterior width equals the prior width, the number was supplied from
   outside rather than fitted, and the effective number of free parameters stays close
   to six.
2. Alternatively, they are tightly constrained *by the data* while the six cosmological
   parameters remain sharply determined, so the extra freedom did not degrade the
   cosmological inference. This is measurable as the change in the six parameters'
   uncertainties between marginalising over the nuisances and holding them fixed.
3. N, the number of independent observations, grew at least as fast as P across the
   WMAP-to-Planck series.
4. The counts are stable under reasonable alternative conventions, so that nothing
   hinges on a contestable choice of mine.

**Outcomes that would count against it.**

5. A substantial number of parameters are neither pinned by external priors nor by the
   data — they float and are marginalised over — and their number grew faster than N
   across the series.
6. The six cosmological parameters' uncertainties depend strongly on the nuisance
   treatment, so that the six are entangled with the rest rather than separable.
7. Parameters are held fixed at values that were themselves fitted to the same data
   elsewhere. That is circularity and is documented as such under RUBRIC §3 if found.

**Expected outcome, recorded so that it cannot be claimed afterwards.** The honest total
under RUBRIC §1.2 for Planck 2018 lands between twenty and forty; a clear majority of
the non-cosmological parameters turn out prior-dominated or data-dominated rather than
floating; N exceeds P by three or four orders of magnitude on any defensible convention.
That combination is a **supporting** result and will be reported as one. Phase 7 states
explicitly which of items 1–7 occurred.

**The hard rule that governs every sentence written from these counts.** A parameter
count is an argument about economy of description (RUBRIC §1, closing line;
constitution §4). It is never evidence that a model is false, unlikely or unsound, and
no wording in the draft may take that step or gesture at it. A model that needs thirty
numbers to account for thirty thousand independent measurements has an excellent ratio,
and if that is what the arithmetic shows, that is what the paper says, in those words.

---

## 2. The framework boundary

A count without a stated boundary is meaningless (RUBRIC §1.1). Every count in this work
carries a boundary line of this form:

> ΛCDM as fitted to *\<data combination\>*, *\<release\>*, using *\<likelihood
> components, named by the run's own record\>*, sampler *\<sampler and version\>*,
> theory code *\<Boltzmann code and version\>*.

For the primary case the boundary is fixed now:

> ΛCDM as fitted to Planck 2018 (PR3) TT,TE,EE+lowE+lensing, baseline run
> `base_plikHM_TTTEEE_lowl_lowE_lensing`, whose four likelihood components are named by
> its own `.likelihoods` file: `smicadx12_Dec5_ftl_mv2_ndclpp_p_teb_consext8` (lensing),
> `simall_100x143_offlike5_EE_Aplanck_B` (low-ℓ EE), `commander_dx12_v3_2_29` (low-ℓ TT)
> and `plik_rd12_HM_v22b_TTTEEE` (high-ℓ TT,TE,EE).

Inside the boundary: everything the sampler varied, everything the sampler held at a
chosen value, and everything hard-coded in the likelihood that a shipped file documents
as a chosen number. Outside the boundary: the Boltzmann solver's numerical accuracy
settings, the physical constants, and the data-reduction steps upstream of the delivered
bandpowers. The boundary is stated per vintage and is not moved between vintages to make
the series look smoother.

---

## 3. Counting P

### 3.1 Two counts, always side by side

RUBRIC §1.4 requires both, and the brief forbids presenting either alone.

- **P_field** — the count the release's own papers state, quoted with the paper, section
  and table it comes from, and reported without alteration. For Planck 2018 this is
  expected to be six; it is taken from the paper, not from memory, and if the paper's
  own statement is other than six, the paper's statement is what is reported.
- **P_full** — the RUBRIC §1.2 count: every independent number, inside the stated
  boundary, that was either fitted to data or chosen by someone.

P_full is never presented as a correction of P_field. They answer different questions,
and the paper says which question each answers.

### 3.2 The classification every name receives

Each name appearing in the run's configuration files is placed in exactly one class.
The decision is mechanical and is made from the files, in this order of authority:

1. the run's own `.inputparams` (CosmoMC's flattened dump of the configuration actually
   used, all includes resolved) and `.ranges`;
2. the run's `.paramnames`;
3. the shipped `batch3/*.ini` files;
4. the release's papers.

Where a lower-numbered source contradicts a higher-numbered one, the higher-numbered one
loses and the contradiction is a finding written into `DISCREPANCIES.md` (brief §4).
Phase 1 already met two instances of this: a `prior[...]` line in a shipped `.ini` for
three parameters that the run held fixed (D2), and a prose prior table headed for the
wrong likelihood version (D1).

**Class C — sampled cosmological.** Varied by the sampler *and* entering the theory
prediction of the CMB spectra, i.e. passed to the Boltzmann code. Counted in P_field and
in P_full.

**Class U — sampled nuisance.** Varied by the sampler and entering only the data model —
foreground amplitudes and indices, calibration factors, correlated-noise amplitudes,
subpixel and beam-leakage amplitudes, beam-eigenmode amplitudes where they are sampled.
Counted in P_full, not in P_field.

The C/U boundary is decided by *where the number enters*, not by its name. A parameter
that multiplies the theory spectrum but describes the instrument — the absolute
calibration `calPlanck` (A_planck) is the case in hand — is class U, because it is a
statement about the detector and not about the universe. This is stated explicitly in
the paper, because it is the one boundary a defender of the six-parameter claim would
reasonably contest, and the count is reported with `calPlanck` moved to class C as a
one-line robustness note.

**Class F — fixed at a chosen value.** Not varied, but present in the model with a
numerical value somebody selected. Identified by either of two file signatures, which
must agree: `param[x] = <a single value>` in `.inputparams`, and a row in `.ranges`
whose lower and upper bounds are identical. Counted in P_full, in a column of its own,
with the source of the value recorded. Subdivided:

- **F1 — fixed from an external measurement or estimate.** A number imported from
  outside the fit. Example shape: an instrumental calibration factor held at the central
  value of an externally determined prior. Counted in P_full.
- **F2 — fixed from theory within the model.** A number whose value follows from a
  stated calculation rather than from a fit — a neutrino-decoupling result, a chosen
  minimal neutrino mass. Counted in P_full, and flagged, because a value taken from
  theory is still a number the fit did not determine; where the value follows from a
  *derivation* rather than a choice, that is recorded in the "source" column and is
  precisely the kind of parameter elimination the programme cares about.
- **F3 — fixed at the value that defines the model.** An extension parameter switched
  off: spatial curvature at zero, the dark-energy equation of state at −1, the running
  of the spectral index at zero, the lensing-amplitude rescaling at one, the
  tensor-to-scalar ratio at zero. **These are not counted in P_full.** Setting them is
  the act of stating the framework boundary of §2, not a choice made inside it; counting
  them would mean any model could be inflated arbitrarily by listing extensions it does
  not have. They are counted separately as **P_boundary** and reported in their own
  column, so a reader who disagrees can add the two numbers. This is a decision between
  defensible alternatives and is logged in `ASSUMPTIONS.md` as A8.

**Class D — derived.** A function of the sampled parameters, computed after the fact and
stored in the chain. H₀, Ω_m and σ₈ in the baseline run are derived, not free.
**Counted in neither P_field nor P_full.** Getting this wrong would invert the paper's
central number, so the marking is established from two independent signatures which must
agree (brief §7):

- the trailing `*` on the name's line in `.paramnames`;
- the absence of that name from the sampler's varied set, i.e. no
  `param[name] = <five values>` line in `.inputparams` and no `.ranges` row with
  distinct bounds.

If the two disagree for any name, the sampler configuration wins, the `*` convention is
recorded as unreliable for that release, and the disagreement goes to
`DISCREPANCIES.md`. Phase 5 performs this check name by name and records that it did.

**Class R — determined by a stated relation.** A number that is neither sampled nor
freely chosen because a functional relation fixes it from other parameters — a helium
abundance computed from the baryon density through a BBN interpolation is the archetype.
**Counted as zero parameters**, with the relation and its source recorded. A relation
replacing a free number is elimination in the sense of constitution §2, and the paper
says so where it occurs. Distinguishing class R from class F requires reading the
switches in `.inputparams` (a name may carry a fixed value in `.ranges` that the run
never used because a consistency relation superseded it); Phase 5 does this from the
files and states the evidence.

**Class T — external template or tabulated input.** A vector of numbers imported whole
from an external measurement or simulation: a dust template, a bandpass, a fiducial
spectrum used to build a covariance. **Not counted in P**, because counting a
several-thousand-element template as several thousand parameters is not a defensible use
of a parameter count and would swamp every other number in the table. Templates are
reported in a separate column as a *count of templates*, each with its source, and the
paper states plainly that this is a convention choice a reader may reject.

**Class H — hard-coded pipeline number.** A chosen number inside the likelihood code or
its data files that no parameter file exposes — a bin width, a fiducial value entering a
covariance, an ℓ cut. RUBRIC §1.2 requires these to be counted, and they are, but only
where a shipped file documents them. Where such numbers plainly exist but cannot be
enumerated from public files, they are **not estimated**: P_full is then reported as a
*stated lower bound*, with that phrase attached to the number wherever it appears.

### 3.3 Beam eigenmodes

Beam uncertainty is the case where the same physics appears as a parameter in one
release and as an entry in a covariance matrix in another, and it can make P appear to
fall when only the bookkeeping changed. The rule is fixed here, before any release's
files have been examined for it:

- A beam-eigenmode amplitude is counted in P_full **if and only if** the run's own
  configuration sampled it (class U) or fixed it at a chosen value (class F1).
- Where beam uncertainty is instead marginalised analytically into the bandpower
  covariance matrix, it contributes **nothing to P**. It is reported in a separate
  column **B**, as the number of eigenmodes so marginalised where the shipped files
  state it, and as `not stated in shipped files` where they do not. B is never added
  into P.
- The series table of brief §6.5 carries a footnote at every release where the treatment
  changes, saying which of the two it is. Without that footnote the series is
  misleading, and a reduction in P that is really a migration into the covariance would
  be the single easiest error to make in this whole task.

The same rule applies to any other quantity that migrates between the parameter vector
and the covariance — correlated-noise amplitudes and calibration uncertainties among
them.

### 3.4 Uniqueness, sharing and totals

- Each independent number is counted once. A parameter shared by two likelihood
  components — an absolute calibration used by both the low-ℓ and the high-ℓ
  likelihood — is counted once in the total and attributed, in the per-component table,
  to the component whose configuration declares it, with the sharing stated in the row.
- A parameter constrained only through a linear combination with another (the case D3,
  `aksz` and `asz143` under a single prior on `a_kSZ + 1.6 a^tSZ_143`) is two sampled
  parameters, not one. The joint prior affects the classification of §5, not the count.
- Per-component subtotals are reported alongside the total, because "how many parameters
  does the high-ℓ likelihood carry" is the question a reader will actually ask.
- The reported quantity is the triple **(P_field, P_full, P_boundary)** plus the columns
  F, D, R, T, B — never a single number.

### 3.5 The series over time

The same procedure is applied per release, with the release's own boundary statement.
Two disciplines:

- A parameter fixed in one release and varied in the next is counted as it stands in
  each release. No back-propagation, no harmonisation.
- Where a release's parameter list cannot be obtained from its own shipped files, the
  count is marked `not reproducible` for that release and the paper's series table shows
  a gap with the reason in the cell. A gap stated is a result; a gap filled from the
  literature's summary of itself is not (brief §4: do not state a parameter count from
  memory of the literature).

---

## 4. Counting N

N is the harder and more contestable half (RUBRIC §1.3), so it is reported under several
conventions and never under one. Four are defined; at least the first two are computed
for every vintage where the files permit.

Throughout, the ℓ ranges used are taken from **the run's own configuration and the
likelihood files**, not from the prose of the paper. Where the two disagree the file
wins and the disagreement is written into `DISCREPANCIES.md`. In particular the
`nbins` entry in a `clik` `_mdb` header is the *file's* bin count for the object as
stored; the number of bandpowers actually entering the fit depends on the ℓ cuts applied
by the run, and it is the latter that is counted.

**N1 — length of the data vector actually used.** The number of numbers the likelihood
compares against theory, after all ℓ cuts, summed over spectra and over frequency
cross-spectra. For a binned Gaussian bandpower likelihood this is the number of
bandpowers. For a per-multipole likelihood (the low-ℓ Commander component is
`gibbs_gauss`, not a bandpower likelihood) it is the number of multipoles covered; that
this is a convention rather than an equivalence is stated where it is used.
**This is the convention the field would prefer**, because it is what "number of data
points" means in a χ² statement, and the paper says so.

**N2 — unique (spectrum type, multipole bin) pairs.** N1 deduplicated over frequency
cross-spectra: each combination of spectrum type (TT, TE, EE, φφ) and multipole bin
counted once, however many frequency pairs measure it. The rationale, stated in the
paper: the frequency cross-spectra observe the same sky, so the extra bandpowers carry
information about the foregrounds rather than additional cosmological information. N2 is
the more conservative count and will be the smaller of the two.

**N3 — independent modes on the sky.** Σ_ℓ (2ℓ+1) f_sky over the ℓ range used, per
spectrum, with f_sky the effective sky fraction of the mask that component used. TT and
EE each receive (2ℓ+1) f_sky modes; TE receives the same count and is reported with the
explicit statement that three spectra are formed from two fields, so the TE modes are
not independent of the TT and EE ones. N3 is an upper bound: it counts what the sky
could supply, not what the likelihood used. Where f_sky is not stated in the shipped
files it is **not guessed**: the count is given at f_sky = 1, labelled as an upper bound,
and the missing f_sky is recorded.

**N4 — effective number of independent data points, covariance-aware.** For a component
whose bandpower covariance C can be read from the shipped files, with correlation matrix
R and p = N1 for that component,

    N4 = p² / tr(R²) = p² / (p + Σ_{i≠j} R_ij²).

This is the participation-ratio effective dimension: it equals p for a diagonal
covariance and falls as the bandpowers become correlated. It is the direct answer to
brief §6.4's requirement to say how the correlations encoded in the covariance are
handled. N4 is computed only where the covariance can be read from the shipped files
without executing `clik`; elsewhere it is marked `not reproducible` and the reason is
given. `clik` is not installed or run for this task, which counts what the likelihood
contains rather than evaluating it.

**Reporting.** N is reported per likelihood component and as a total, under N1 and N2
always, under N3 and N4 where possible, with the ℓ ranges used printed beside each. The
series table of brief §6.5 uses N1 and N2 for every vintage, because a series computed
under mixed conventions is not a series.

**What is never done with N.** The ratio N/P is reported as arithmetic and nothing is
inferred from it about whether ΛCDM is true. The ratio is a statement about economy of
description, not about correctness (constitution §4).

---

## 5. Classifying supplied / determined / floating

This is the measurement of brief §5, and the rule is fixed here, before any posterior
width has been computed.

### 5.1 The two widths

For every **sampled non-cosmological** parameter (class U) in the baseline run:

- **σ_prior.** For a Gaussian prior of stated width σ_G, σ_prior = σ_G. For a flat prior
  on [a, b], σ_prior = (b − a)/√12, the standard deviation of the uniform distribution —
  chosen so that the two prior types are compared on the same footing, since a ratio of
  a standard deviation to a full range would not be. The full range is printed in the
  table alongside, so a reader preferring (b − a) can rescale by √12 ≈ 3.464.
  (`ASSUMPTIONS.md` A9.)
  Where a parameter carries **both** a Gaussian prior and a flat sampling range,
  σ_prior is the smaller of σ_G and (b − a)/√12 — the binding constraint — and which one
  bound is recorded in the row.
- **σ_post.** The weighted standard deviation of that parameter over the four baseline
  chains concatenated, using the chains' first column as the weight. Burn-in is **not**
  re-cut: the distributed chains record `burn_removed=T` in `.properties.ini`, and
  Phase 3 states this explicitly rather than removing a burn-in twice. No thinning.

The statistic is **r = σ_post / σ_prior**.

Monte-Carlo error on σ_post is estimated from the spread of the four chains' individual
weighted standard deviations, reported as the largest deviation from the pooled value.
Any parameter whose class would change if σ_post moved by that amount is labelled
**borderline** in the table and counted in both neighbouring classes in a footnote.

### 5.2 The primary rule, R1

Boundary values, fixed in advance:

| Condition | Class |
|---|---|
| r ≤ 1/3 | **determined** |
| 1/3 < r < 1/√2 | **partial** |
| r ≥ 1/√2 and the prior is Gaussian (informative) | **supplied** |
| r ≥ 1/√2 and the prior is flat (uninformative) | **floating** |

The two boundaries are 0.3333 and 0.7071 and they are chosen for a reason that can be
stated in one line each, not for convenience:

- **r = 1/√2.** For a Gaussian prior and a Gaussian likelihood, 1/σ_post² =
  1/σ_prior² + 1/σ_data², so r = 1/√2 is exactly the point at which the data and the
  prior contribute equal information. Above it, the prior carries more than half of what
  is known about the parameter — the number was supplied more than it was measured.
- **r = 1/3.** By the same relation, r = 1/3 means the data carry eight times the
  prior's information. The number was measured, and the prior is a detail.

**The fourth class is deliberate.** The brief's three labels do not partition the r axis:
"supplied" and "determined" are its two ends and there is a middle where the data and
the prior both contributed materially. Forcing that middle into one of the two ends
would be a manufactured result. It is reported as `partial`, its members are named, and
the counts are also given with `partial` merged into `supplied` and merged into
`determined`, so a reader who wants three classes can have either version.
(`ASSUMPTIONS.md` A13.)

**Range-limited parameters.** A flat-prior parameter whose posterior presses against its
sampling bound has a σ_post set by the bound rather than by the data. Fixed test: the
parameter is labelled **range-limited** if (μ_post − a) < σ_post or (b − μ_post) <
σ_post. Range-limited parameters keep their R1 class and carry the label in the table,
because their r is not a clean statement about what the data did.

### 5.3 The alternative rule, R2 — information gain

R1 sees only widths. A parameter whose posterior has the same width as its prior but sits
two prior-widths away has been strongly informed by the data, and R1 would call it
`supplied`. R2 is the Kullback–Leibler divergence of posterior from prior, in nats, which
sees the shift as well as the width. For a Gaussian prior N(μ_pr, σ_pr) and a Gaussian
posterior N(μ_po, σ_po),

    D_KL = ln(σ_pr/σ_po) + (σ_po² + (μ_po − μ_pr)²) / (2 σ_pr²) − 1/2 ,

and for a flat prior on [a, b] with the posterior contained in it,

    D_KL = ln( (b − a) / (σ_po √(2πe)) ) .

Boundaries, fixed in advance: **determined** for D_KL ≥ 0.65 nat, **supplied** (Gaussian
prior) or **floating** (flat prior) for D_KL ≤ 0.10 nat, **partial** between. Those two
numbers are the D_KL values that R1's boundaries 1/3 and 1/√2 take when the posterior
mean sits exactly at the prior mean, so R1 and R2 agree by construction on unshifted
parameters and differ exactly where the data moved one. A parameter that R1 calls
`supplied` and R2 calls `determined` is a parameter in tension with its own prior, and
that is reported by name.

For flat priors the D_KL above depends on the arbitrary width of the sampling range;
flat-prior parameters are therefore classified primarily under R1, with R2 given for
completeness and that caveat printed with it.

### 5.4 The threshold-robustness rule, R3

The same statistic r as R1 with the boundaries moved to **0.5 and 0.9**, reported as a
third column. Its only purpose is to show how many parameters change class when the
boundaries move, which is what brief §5 means by showing the reader what the choice
buys. If the class counts are stable between R1 and R3, that is item 4 of §1 above and
it is stated as support.

### 5.5 Cases fixed in advance

- **`aksz` and `asz143` (D3).** The run places a Gaussian prior of 9.5 ± 3 not on either
  parameter but on the combination `SZComb = a_kSZ + 1.6 a^tSZ_143`. Neither parameter
  has an individual σ_prior and none is invented. Rule: each is classified under R1 using
  its **flat sampling range** as σ_prior, and the table carries **one additional row** for
  the combination itself, with σ_prior = 3 and σ_post computed from the chain as the
  weighted standard deviation of `aksz + 1.6 × asz143`. The additional row is marked as a
  combination and is **not** added to any parameter count. (`ASSUMPTIONS.md` A14.)
- **Fixed parameters (class F) are not classified.** They have no posterior width. They
  appear in the parameter table with class `fixed` and the source of their value, and
  they are counted in P_full.
- **Derived parameters (class D) are not classified.**
- **The six cosmological parameters are classified too, as a check on the rule.** Brief
  §5 asks only about the non-cosmological ones, but all six have flat priors and should
  come out `determined` under R1. Recorded here in advance: if any of the six comes out
  `partial` or `floating`, the classification rule is suspect and Phase 6 says so before
  reporting anything else. This is a pre-registered sanity check, not a result.

### 5.6 The second measurement — how much the six care

Brief §5's second half: the marginalised uncertainties of the six cosmological
parameters with the nuisances marginalised over, against the same six with the nuisances
held at their best-fit values.

Order of preference, fixed now:

1. A published chain of the same data combination in which the nuisances were not
   varied. The `plik_lite` likelihood, which marginalises the foregrounds analytically,
   is the natural candidate. Phase 1 established that **no `plik_lite` chain exists in
   the base-plikHM package**; such a chain lives in a different PLA product and would
   have to be fetched.
2. Failing that, importance reweighting of the baseline chain onto the nuisance-fixed
   case, which requires evaluating the likelihood and is therefore not available without
   running `clik`.
3. Failing both, the **conditional width**: the standard deviation of each cosmological
   parameter in the subset of chain samples whose nuisance parameters all lie within a
   fixed fraction of their best-fit values, compared against the marginal standard
   deviation. This is computable from the chain alone. It is a weaker statement than 1 or
   2 — it measures the width of a slice of the posterior, not the width of a posterior
   with the nuisances fixed at the sampling level — and if it is used, it is labelled
   `indicated` and its difference from the ideal comparison is stated in the sentence
   that reports it, not in a footnote.

Whichever is used, the reported quantity is the ratio σ_fixed/σ_marginal for each of the
six, and the paper states plainly whether the six moved or not.

---

## 6. The chain-versus-published-table agreement threshold

Brief §4 makes this validation mandatory and requires the threshold to be fixed before
looking. It is fixed here.

### 6.1 What is compared

The six sampled cosmological parameters of the baseline run — the baryon density, the
cold dark matter density, the acoustic-scale parameter, the optical depth, the amplitude
and the tilt of the primordial spectrum, under whatever names the run's `.paramnames`
gives them — as marginalised mean and standard deviation from the four concatenated
chains, against the corresponding column of the parameter table in Planck 2018 VI
(arXiv:1807.06209v4, on disk at `data/papers/arXiv_1807.06209.pdf`) for
TT,TE,EE+lowE+lensing, 68% limits.

The published values are transcribed by hand into `results/published_table_2018VI.json`
with the table number and page recorded in the file, and **nothing is taken from memory**
(brief §4). The column used is the marginalised mean ± 68% column, not the best-fit
column; which column was read is recorded in the JSON.

The derived parameters H₀, Ω_m and σ₈ are compared as well and reported, but they do not
gate the validation, because a derived parameter's agreement follows from the six.

### 6.2 The tolerance

Published values are rounded, and a threshold that ignores the rounding would fail a
correct chain. Let u_μ be the unit of the last printed digit of the published mean and
u_σ the unit of the last printed digit of the published uncertainty. For each of the six:

- **Mean:** |μ_chain − μ_pub| ≤ 0.1 σ_pub + u_μ/2.
- **Standard deviation:** |σ_chain − σ_pub| ≤ 0.05 σ_pub + u_σ/2.

The 0.1 σ on the mean is comfortably above the Monte-Carlo error expected from four
chains with R − 1 = 0.01135 and well below any real disagreement. The 5% on the width
sits above the ≈1.4% Monte-Carlo error on a standard deviation from a chain of this
length and above the ≈3% rounding of a two-significant-figure uncertainty, and below the
size of a genuine mismatch such as a wrong data combination.

### 6.3 The verdict, in three states

- **match** — all twelve comparisons (six means, six widths) within tolerance. The chain
  is the published baseline and is used without reservation.
- **match with reservation** — at most one of the twelve outside tolerance but within
  twice it. The chain is still used, the affected comparison is recorded in
  `DISCREPANCIES.md` with the numbers, and every headline claim resting on that
  parameter carries the reservation in the sentence that makes it.
- **no match** — anything else. Per brief §4 the chain is **not used for any headline
  claim**; what was tried goes to `DISCREPANCIES.md`, and the paper says so.

The verdict is recorded in `DISCREPANCIES.md` whether it passes or fails.

### 6.4 One statistical subtlety, handled in advance

The published ± is a 68% credible interval, which equals the standard deviation only for
a Gaussian posterior. The optical depth is the parameter most likely to be skewed. Rule:
the chain's weighted standard deviation is the primary statistic; the chain's half-width
of the 68% credible interval is computed as well, and where the two differ by more than
5% for a parameter, the credible-interval half-width is the one compared against the
published number for that parameter, and the substitution is stated in the table.

### 6.5 Structural preconditions, checked before the numerical comparison

Four checks, all of which Phase 1 has already satisfied and Phase 3 restates from the
files rather than from this document: the run's `.likelihoods` names the four intended
components; `.properties.ini` records `burn_removed=T`; `.converge_stat` records
R − 1 = 0.01135; and the chains have 96 columns against 94 `.paramnames` lines, i.e.
weight and −2 ln L followed by one column per name. A structural failure here stops the
numerical comparison rather than being reported alongside it.

---

## 7. The error checklist, to be worked explicitly

Brief §7 names the standard failures. Phase 7 works this list in writing and records
that it did; each item is answered with the file that settles it.

1. Reading a parameter list from the wrong likelihood variant. (The run's own
   `.likelihoods` file names the variants; note D4 — the shipped TTTEEE likelihood is
   `v22b` while its parameter-name file is called `v22`.)
2. Confusing the baseline run with an extension run (+r, +Σm_ν, +N_eff). (Select by exact
   file stem; `_post_*` files are importance-reweighted variants with longer
   `.paramnames` — `ASSUMPTIONS.md` A2.)
3. Counting a derived parameter as a sampled one. H₀, σ₈ and Ω_m are derived in the
   baseline chains. (§3.2, class D, two-signature check.)
4. Missing that a parameter is fixed in one release and varied in the next. (§3.5.)
5. Chain burn-in not removed. (`burn_removed=T`; not re-cut.)
6. A `prior[...]` line in a shipped `.ini` mistaken for evidence that a parameter was
   varied. (D2; the `.ranges` bounds settle it.)
7. Beam or calibration uncertainty migrating between the parameter vector and the
   covariance between releases. (§3.3, column B.)

---

## 8. Evidence tiers

RUBRIC §2 tiers are assigned to each quantity the paper reports, in the paper:

- a delivered bandpower with its covariance: **E2** — instrumental, but foreground- and
  beam-corrected with auxiliary modelling;
- a foreground or calibration parameter's posterior: **E3** — it exists only inside the
  model being fitted;
- a cosmological parameter's posterior: **E3**;
- any quantity resting on a simulation-calibrated covariance: **E4**;
- a parameter count or an ℓ range read from a shipped file: not an empirical claim at
  all, and labelled `demonstrated` on the strength of the file it came from.

---

## 9. Reproducibility conventions

- Every number in the draft comes from a script in `code/` that was run, or from a
  primary source that was read. Nothing from memory (constitution §7, brief §4).
- Each script writes its output to `results/` as JSON or CSV, and each output file
  records: the script that produced it, the UTC time, and the SHA-256 of every input
  file it read. A rerun must reproduce the numbers.
- No random seeds are needed; nothing here samples.
- Figures are produced by committed code from files on disk. No image is taken from
  anywhere. Every figure on disk is either used in the draft or deleted (WRITING §3).
- Confidence labels `demonstrated` / `indicated` / `not reproducible` / `holds up` /
  `speculative` are attached to every headline claim.
- The paper never cites this file, `ASSUMPTIONS.md` or `DISCREPANCIES.md` outside the
  reproducibility statement (WRITING §5). Where one of them holds something the reader
  needs — and §3.3, §4 and §5.2 all do — the content is written into the paper.

---

## 10. What this method cannot decide

Stated now so that it is not discovered as a disappointment later.

- It cannot say what the "right" P is. There is no such number; there are conventions,
  and this file fixes a set of them and reports the alternatives.
- It cannot count hard-coded numbers that no shipped file exposes. Where those exist,
  P_full is a lower bound and says so.
- It cannot produce the nuisance-fixed comparison of §5.6 in its strongest form without
  either an additional chain from another archive product or a working `clik`
  installation. The fallback of §5.6.3 is weaker and is labelled as such.
- It cannot settle whether nuisance parameters "ought" to count. That is the category
  question, it is argued in the paper's advocatus diaboli section with the objection
  made properly before it is answered, and this method's answer is to report both counts
  and let the reader choose.
