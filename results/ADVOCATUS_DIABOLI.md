# T003 — advocatus diaboli

Brief §7 requires the strongest objections to this work's own conclusions, stated as well
as they can be made and then answered or conceded, in sentences. It names the strongest
of them in advance: that nuisance parameters are instrument description, not cosmology,
and that counting them is a category error. That objection is made first and at length,
because it is the one a defender of the six-parameter claim would actually make.

Phase 8 draws the paper's corresponding section from here.

---

## 1. The category error

**The objection.** A cosmological model is a statement about the universe. Ω_b h², Ω_c h²,
θ_MC, τ, A_s and n_s are quantities of that kind: each is a property of the universe, each
would have the value it has whether or not anyone built a telescope, and each is what the
theory is for. A_dust^TE at 143 × 217 GHz is not a quantity of that kind. It is a property
of the Galaxy as seen through a particular horn at a particular frequency behind a
particular mask, and it exists only because the measurement was made from inside a dusty
galaxy with an instrument of finite beam. To place the two on one list and report a total
is to commit the same error as reporting that a thermometer reading required 6 physical
constants and 21 machining tolerances. The tolerances are real, they must be modelled, and
they are not part of the physics.

There is a second half to the objection, and it is stronger than the first. Once the data
are compressed to CMB-only bandpowers with the foregrounds marginalised out — which the
Planck collaboration ships, as `plik_lite` — the foreground parameters are gone and the
cosmology is unchanged. If a set of numbers can be integrated away with no effect on the
result, in what sense were they ever parameters of the model? The collaboration has, in
effect, already performed the experiment that answers the question, and the answer is
that the six survive the removal of the twenty-one.

Nor is there anything hidden here. Planck 2018 V devotes tens of pages to these
parameters, tabulates every prior, and states which are fixed and why. Nobody is
concealing a count. To recount them and present a larger number is at best a restatement
of the collaboration's own tables and at worst an insinuation that something was withheld.

**The answer, and what is conceded in it.** The first half of the objection is correct
about the *nature* of the parameters and this paper concedes it without reservation: a
Galactic dust amplitude is instrument-and-sky description and is not a claim about
cosmology. Nothing here says otherwise, and nothing here counts a nuisance parameter as
though it were a cosmological one. That is why the two counts are reported side by side
and never one in place of the other, and why the classification of §5 exists at all: the
whole point of separating `supplied`, `determined` and `floating` is that these
parameters are *not* all the same kind of thing, and neither are they the same kind of
thing as the six.

What the objection does not establish is that the total is uninteresting. Two things
about it are:

- **The count answers a question of description length, not of ontology.** "Six
  parameters fit the whole cosmic microwave background" is a claim about how many numbers
  must be supplied before the model reproduces the data. The honest answer at Planck 2018
  is that 6 are cosmological and varied, 21 further numbers are varied alongside them, and
  29 more are held at values chosen elsewhere — 56 in all under RUBRIC §1.2, and 68 with
  the hard-coded numbers that could be enumerated. Every one of those numbers had to be
  supplied by somebody before a likelihood could be evaluated. That is a fact about the
  description, and it is compatible with every one of the non-cosmological numbers being
  exactly what the objection says it is.
- **Where the numbers came from is not always outside.** Ten of the 21 varied nuisance
  parameters at Planck 2018 are `supplied`: their posterior width is essentially their
  prior width, so the CMB data did not measure them and the value came from elsewhere.
  Whether "elsewhere" is an independent measurement matters to the reader, and for the six
  fixed EE dust amplitudes the release itself says where: the 353-GHz Planck maps. That is
  a different frequency channel of the same instrument observing the same sky. The
  dependency is disclosed by the collaboration and is not circularity of the kind RUBRIC
  §3 is written against, and this paper says so plainly rather than leaving the reader to
  wonder.

The second half of the objection — that `plik_lite` integrates the nuisances away and the
six survive — is answered by measurement rather than by argument, and the measurement
supports the objection. Marginalising over the nuisances rather than holding them at their
best fit inflates the six cosmological uncertainties by between ×1.006 and ×1.231 at
Planck 2018 and between ×1.012 and ×1.174 at Planck 2013. The six barely move. The extra
freedom is very nearly separable from the cosmology, and this paper reports that as a
result in the collaboration's favour, because it is one. What the marginalisation does not
do is make the numbers unnecessary: `plik_lite` is built by first fitting the foreground
model and then integrating it out, so the compressed likelihood contains the foreground
parameters in its covariance rather than in its parameter vector. Its data vector has 613
entries and one nuisance parameter left, and the 613 were produced by a fit that varied
21. Moving a number from the parameter vector into the covariance changes where it is
written down, not whether it had to be chosen.

The third half — that none of this is hidden — is conceded entirely. Nothing in this paper
alleges concealment, and no sentence should be read as doing so. Every number counted here
was read out of a file the collaboration published or a table in a paper it wrote. What
does not exist in the literature, as far as this work could establish, is the count itself:
the two totals side by side, per release, from WMAP 1-year to Planck 2018, with N beside
them. Assembling what is already public into one table is the contribution, and it is a
modest one.

---

## 2. That N is being counted under a convention chosen to flatter the argument

**The objection.** N is far more elastic than P, and the paper's own numbers show it. The
same Planck 2018 high-ℓ data yield 613, 2289, 6413 or 22865 "data points" depending on
whether one deduplicates the frequency cross-spectra and whether one uses the release's
bandpowers or the underlying multipoles — a factor of 37. An author who wanted N/P to look
small could quote 613; one who wanted it to look large could quote 22865, or 1.4 × 10⁷ if
sky modes are counted. Any conclusion drawn from N/P is therefore a conclusion about the
author's choice.

**The answer.** Largely conceded, and it is why four conventions are reported rather than
one, why the definition of each is fixed in writing before any number was computed, and
why the series table carries the multipole range in every row. Three things limit the
damage:

- Two of the four counts have published identities and are not this paper's inventions.
  N1 = 2289 is the Ndof of Planck 2018 V Table 20; N2 = 613 is the length of the
  collaboration's own CMB-only compressed data vector, described in Planck 2018 V as
  "N_b = 613 CMB bandpowers, consisting of 215 data points describing TT, followed by 199
  elements for the EE spectrum, and 199 for TE".
- The elasticity is bounded and stated: at Planck 2018, N/P_full runs from 12 to
  2.6 × 10⁵, a span of 4.3 orders of magnitude, and the paper prints all of it rather
  than selecting from it.
- No claim in this paper turns on the value of N/P. The ratio is arithmetic, it is
  reported as arithmetic, and nothing is inferred from it about whether ΛCDM is true. A
  model that accounts for thousands of independent measurements with tens of numbers has
  an excellent ratio, and that is what these numbers show.

The one place the elasticity does bite is the series, and the paper concedes it in the
table itself: read as each release distributes its own data vector, N appears to fall
between 2013 and 2015, and it does so only because Planck began binning its spectra. Read
at multipole resolution, which is what every release before 2015 used, it does not fall.
Both readings are printed and the reason for the difference is stated in the caption.

---

## 3. That the RUBRIC §1.2 count is inflated by definition

**The objection.** P_full = 56 at Planck 2018 is reached by counting 29 numbers that
nobody varied — fixed dust amplitudes, fixed calibration efficiencies, fixed template
normalisations at unity. A number fixed at 1 is not a free parameter. Counting it is a
choice of accounting, and a tendentious one.

**The answer.** Conceded that it is a choice, and it is stated as one: P_varied = 27 and
P_full = 56 are printed side by side in every table, so a reader who rejects the wider
convention can use the narrower one throughout without recomputing anything. What the
wider convention captures is that a number held at 1.0 by decision is a number somebody
decided, and that the decision was informed by data — Planck 2018 V says the EE dust
amplitudes were fixed because opening them up disagreed with the 353-GHz estimates. That
is a use of information, and RUBRIC §1.2 counts it. It is also why the count that includes
the enumerable hard-coded numbers, 68, is labelled a lower bound and not a total: a number
that no shipped file exposes cannot be counted at all, and the paper says so instead of
estimating it.

---

## 4. That the classification boundary was chosen after seeing the widths

**The objection.** `supplied`, `determined` and `floating` are separated at r = σ_post /
σ_prior equal to 1/3 and 1/√2. Those are arbitrary, and the counts move with them: at
Planck 2018 the `supplied` class holds 10, 8 or 5 parameters under the three rules
reported.

**The answer.** The boundaries were fixed in METHOD §5.2 before any posterior width was
computed, and METHOD is frozen and unrevised. Two further protections were built in
before looking rather than afterwards: a fourth class, `partial`, was admitted in advance
so that no parameter near a boundary would be forced to one side of it, and a
pre-registered sanity check required all six sampled cosmological parameters to come out
`determined` — a rule that classified them otherwise would have been reported as
suspect before anything else was said. All six did. The dependence on the boundary is
real, it is not hidden, and the counts under all three rules are printed.

A sharper version of the same objection is harder to answer and is conceded: σ_prior for
a flat prior is taken to be the uniform standard deviation (b − a)/√12, and that single
convention has more leverage on the `determined`/`floating` split than the boundary values
do. A reader who prefers the raw range rescales every flat-prior ratio by √12 ≈ 3.464,
which would move most flat-prior parameters into `determined`. The raw ranges are printed
beside the ratios so this costs the reader nothing but arithmetic.

---

## 5. That the series compares things that are not comparable

**The objection.** The rows of the series table are different missions, different data
combinations, different spectra and different multipole ranges. WMAP 1-year is TT and TE
to ℓ = 900 and 450; Planck 2013 is temperature plus a borrowed WMAP polarisation
likelihood; Planck 2015 is temperature only; Planck 2018 is temperature, polarisation and
lensing. A trend read down such a column is a trend in what was observed, not in how many
numbers a model needs.

**The answer.** Conceded, and it is why the data combination is a column of the table
rather than a footnote to it. Each release is audited at its own headline baseline, which
is the only choice that does not require inventing runs nobody performed. Two mitigations
are offered rather than one: the Planck 2018 temperature-only high-ℓ likelihood is counted
beside the baseline so that the 2015 row and a 2018 row can be compared at the same data
content, and the multipole ranges are printed in every row so the reader can see exactly
what changed. The one comparison the table does support cleanly is the one it is for:
between 2003 and 2018 the number of numbers that had to be supplied grew by a factor of
9.3, and the number of independent measurements at multipole resolution grew by a factor
of 17.

---

## 6. That two of the eight rows are not counts at all

**The objection.** Planck 2015's P_full is a floor, not a count, because its chains could
not be retrieved; and every WMAP row's P_full is a floor because no WMAP release
distributes its sampler configuration. Half the series is therefore a lower bound
presented in the same column as a measurement.

**The answer.** Conceded, and marked in the table: the status of P_full is a column, and
the two kinds of row are labelled `stated lower bound` and `complete for the classes
counted`. The right response to a gap is to state it, and this one is stated three times —
in the table, in the text and in the record of what could not be retrieved. It is also
narrower than it looks for N: Planck 2015's *likelihood* package was retrieved even though
its chains were not, so its N is read from its own files under the four conventions like
every other Planck row, and only the identity of its low-ℓ component rests on the paper
rather than on a run configuration.
