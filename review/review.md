reject

# Referee report — *How many numbers does the microwave background take?*

Reviewed: `draft.tex` (1230 lines) and `draft.pdf` (21 pages, built 9 September 2026,
pdfTeX 1.40.25). Figures were read in the PDF at 110 and 300 dpi. No `figures/`
directory is present in this review directory; the graphics are embedded in the PDF and
were assessed there.

The rejection is narrow. The substance of this audit is sound and I could not break it.
Every headline number reproduces from the draft's own tables (see §A below), the
classification is internally consistent on all 35 classified entries, and the four
references I spot-checked are exact. The defects below are repairable without new
analysis, with the single exception of item 2.

---

## A. What I checked and could not fault

Recorded first, because a referee who lists only defects misrepresents the draft.

**Arithmetic (checklist 2).** I recomputed, from the draft's own appendix tables:
the TT/TE/EE subtotals 765/762/762 and their sum 2289 from the sixteen multipole cuts;
the unbinned per-cross-spectrum count 22865 and the series entry 22930 (= 22865 + 28 +
28 + 9); the Planck 2015 entries 8205 (= 8093 + 112), 877, 327 and 793; the WMAP counts
1348 and 2042 from the stated multipole ranges; the sky-mode counts 896 and 160737 from
$(\ell_{\max}+1)^2-\ell_{\min}^2$; the growth factors 17.01 and 4.5; the binning ratio
37.3; the ratios 42.0, 12.1, 409, $2.6\times10^5$, 392; and the span of 4.33 orders of
magnitude. All reproduce. The decompositions $56 = 6+21+26+3$, $68 = 56+12$ and
$2354 = 2289+28+28+9$ hold, and Appendix A contains exactly 27 rows and Appendix B
exactly 29.

**Classification consistency.** All 21 Planck 2018 entries and all 14 Planck 2013 entries
in Appendices A and C fall in the class the primary rule assigns them ($r<1/3$
determined; $r>1/\sqrt2$ floating if flat, supplied if Gaussian; otherwise partial), and
the totals match Table 4 row by row.

**Framework description (checklist 3).** The parameter structure attributed to the Planck
likelihoods is correct: 15 TT nuisances as 12 foreground plus 3 calibration, 6 further
TE dust amplitudes giving 21 at 2018, with the 6 EE dust amplitudes and 3 EE calibrations
fixed. Table 3 states each release's own count in its own terms without distortion.

**Checklist 1 — no §3 prior.** Nothing in the draft argues from complexity to falsity, in
plain or disguised form. §1.2 disclaims it explicitly, the abstract closes with "Nothing
here bears on whether the model is correct", and the Conclusion states that the ratios
"any physical model would be pleased to have". I looked for the inference and it is not
there.

**RUBRIC §4 — historical parallels.** There are none. No epicycle, ether, caloric or
transuranium analogy appears anywhere, and §6.4 uses internal history only, in the
direction that weakens the growth narrative. Clean.

**Checklist 4 — nulls and greys.** §4.4 reports four unmeasurable items and one failed
estimator, and §4.5 reports two of three pre-registered clauses as wrong and withdraws an
advance claim. This is the strongest part of the draft.

**Checklist 6 — speculation.** None present; nothing to confine.

**Checklist 7 — symmetry.** §6.1 states the category-error objection at length and better
than most defenders would, and §6.2 concedes its first and third parts outright and
reports the second-part measurement as favouring the collaboration.

**Checklist 12, in part.** Every bibliography entry carries an arXiv id. Four spot-checks
against arXiv returned exact title and author matches: 1907.12875, 1507.02704,
astro-ph/0302209, 1212.5226.

**WRITING §5 and §5a.** Internal documents are named only in the reproducibility
statement, which is the permitted place. No Markdown/LaTeX mixing, no stray `%`
placeholders, no one-word italic asides.

---

## B. Defects requiring correction

### 1. Figure 2 caption contradicts Appendix A — demonstrable error
**Checklist 10 and 2; §3.3, caption of Figure 2 (p. 8); Appendix A (p. 15).**

The caption states: "The eight parameters whose ratio exceeds $0.85$ carry Gaussian
priors in seven cases out of eight."

From the draft's own Table 6 there are **nine** parameters with $r>0.85$ — `calPlanck`
0.9780, `xi` 0.9871, `kgal100` 0.9150, `kgal143` 0.8816, `galfTE100` 0.9028,
`galfTE100217` 0.9454, `galfTE143217` 0.8879, `cal0` 0.8751, `cal2` 0.9573 — of which
**eight** are Gaussian and one (`xi`) is flat. The correct statement is "nine parameters,
Gaussian in eight cases out of nine." The near-miss `aksz` at 0.8443 sits just below the
threshold and is presumably the source of the slip.

This is category (a), a demonstrable error, and it is in the caption of the figure that
carries the paper's second measurement. A reader who checks the appendix — which this
draft invites, by printing every ratio — finds the caption wrong on the first count
attempted. Recompute the caption from the table rather than by eye.

### 2. No figure shows measured data with the models drawn over it
**Checklist 9; WRITING §3 and §7. Figures 1–3.**

WRITING §3 is categorical: "Every empirical draft contains at least one figure showing
the actual data with the models drawn over it, for one concrete, named case." This is an
empirical draft and no such figure exists. Figure 1 shows prior and posterior densities
for three named parameters, Figure 2 a ratio per parameter, Figure 3 counts per release.
Figure 1 is the closest and is not aggregate, but it shows a chain against a prior, not
measurements against models.

The consequence is specific, not formal: a paper about how many numbers the microwave
background takes never shows the microwave background. The natural discharge is one
panel of the Planck 2018 TT bandpowers — the 765-point data vector the draft already read
out of the likelihood package — with the best-fit six-parameter model and the fitted
foreground components drawn over it. That figure would show in one glance what the 21
nuisance parameters are for, which is the draft's own subject and is currently carried
entirely by prose. §6.1's claim that the foregrounds are "instrument-and-sky description"
and §6.2's reply both become visible in it.

I do not think this requires new analysis, only a plot of data already in hand.

### 3. Two unexplained mismatched counts
**Checklist 11; WRITING §4.**

- **§4.3, "Binning is the largest single convention effect" (p. 11):** "the like-for-like
  comparison against Planck 2013 is unbinned per cross-spectrum against unbinned per
  cross-spectrum, 22865 against **7104**." Table 6 on the facing material gives Planck
  2013 $N_1 = N_1^{\text{unbinned}} = 7245$. The difference of 141 is, by reconstruction,
  the low-multipole components, so 7104 is CAMspec alone — but the draft says so nowhere,
  at either occurrence. A reader comparing the two pages sees two different unbinned
  counts for the same release and no note. One clause fixes it.

- **§4.3, "No other convention changes an ordering" (p. 11):** "Counting or omitting the
  BB spectrum ... moves at most **44** of 2042 points at WMAP 9-year and **28** of 877 at
  Planck 2015." By the draft's own ranges (Table 7: WMAP EE, BB 2–23) BB alone is 22
  points, and $2042 = 1199 + 799 + 22 + 22$; the 44 is EE **and** BB. The paired Planck
  2015 figure of 28 is BB alone. The same sentence uses two different scopes for "the BB
  spectrum". The conclusion ("under 4 per cent everywhere") survives either way, which is
  why this is a labelling defect rather than a numerical one — but WRITING §4 exists
  precisely because an unexplained mismatch costs more than the thing it hides.

### 4. Half the reference list is never cited
**Checklist 12; WRITING §6 ("Citations in the text point to it by number").**

Eighteen entries are printed; nine are never cited anywhere in the text:
`hinshaw2003`, `verde2003`, `page2007`, `hinshaw2007`, `komatsu2009`, `komatsu2011`,
`bennett2013`, `planck2013xvi`, `planck2015xiii`.

This matters beyond tidiness. §2.2 and §4.4 state that the Planck 2013 multipole ranges
"come from the release's papers rather than from a likelihood file", and Appendix C states
that three priors are "taken from the release's own prior table" — in both places the
source is the load-bearing one for an `[indicated]` result, and in neither is a numbered
citation attached. The reader cannot tell which of the nine uncited entries was used for
what, or whether they were used at all. Either cite them where the numbers enter, or
remove them.

### 5. "Demonstrated" is the wrong label on a rule-dependent count
**RUBRIC §6 confidence labels; §4.1, third headline paragraph (p. 10).**

"Ten of the 21 sampled nuisance parameters at Planck 2018 were supplied by their priors
rather than measured by the data, five were determined by the data, and two floated.
`[demonstrated]`" — and the next sentence gives 8, 6, 2 under rule 2 and 5, 7, 1 under
rule 3. A quantity that moves from 10 to 5 across the draft's own three classification
rules is not demonstrated; the rule-1 count is. The draft labels the Gaussian conditional
`[indicated]` for a smaller dependence than this, so the practice is inconsistent with
itself. Either move the label to `[indicated]`, or put the condition inside the claim
sentence ("under the primary rule, ten of the 21 ...") as checklist 13 requires.

The other five labelled headline claims are, in my judgment, correctly labelled.

### 6. The legend covers the headline data point
**Checklist 10; Figure 3 (p. 11).**

At 300 dpi the Planck 2018 marker of the "N at multipole resolution" series — the value
22930, which is the endpoint of the factor-of-17.0 growth that is a labelled headline
claim — sits underneath the legend box, and the dashed segment leading to it is washed out
by the legend's fill. The single most important point in the figure is the one a reader
cannot see. Move the legend outside the axes or extend the y-range.

Two lesser points on the same figure: the x-axis carries no label (tolerable, the
categories are self-evident), and the multipole-resolution series is drawn only for the
three Planck releases, so the 17.0 growth is traced across two different line series
rather than one.

---

## C. Smaller points

7. **§1.1, "without qualification" (checklist 3).** The draft says the collaboration
   "states it plainly and without qualification: the baseline model is described as having
   'six base-$\Lambda$CDM parameters'." This is the paper's only direct quotation of the
   mainstream position and it is the hinge of the framing, but it carries no section or
   table locator. I confirmed the phrase is **not** in the abstract of arXiv:1807.06209; I
   could not retrieve the full text to locate it and therefore do not allege it is wrong —
   I record that it is unverified and needs a locator. Separately, "without qualification"
   is in tension with §6.1 of this same draft, which states that the release "devotes tens
   of pages to these parameters, tabulates every prior, and states which are fixed and
   why." A competent defender would object to the adverb. Drop it; the quotation carries
   the point without it.

8. **§2.1, the $N_3$ counting unit (checklist 2).** $N_3$ is defined as
   "$\sum(2\ell+1)f_{\rm sky}$ over the range used" without stating the counting unit,
   while the units for $N_1$ and $N_2$ are stated meticulously. The reported
   $1.427\times10^7$ is reproducible only on the deduplicated (spectrum type, multipole)
   unit; computed per cross-spectrum, as $N_1$ is, it would be $4.64\times10^7$. The
   choice is defensible — sky modes cannot be counted twice — but it is a factor of 3.3
   and it feeds the "4.3 orders of magnitude" headline claim. State it.

9. **§3.3, folding the intermediate class.** Folding "partial" upward is reported as
   "14 supplied, 5 determined, 2 floating", which places `asz143` — a flat-prior parameter
   — in *supplied*. By the draft's own semantics a flat prior with a high ratio is
   floating, not supplied, so the fold should read 13 supplied and 3 floating. The same
   applies to `aps100` and `ncib` in the Planck 2013 fold. Arithmetically the totals are
   right; the class names are not.

10. **§2.1, "was not permitted" (WRITING §5).** Twice — "guessing a sky fraction where
    they do not was not permitted" and the same in §5. Permitted by whom? This explains
    compliance with an instruction the reader never saw. "No sky fraction was assumed
    where the release does not ship one" says the same thing to an audience.

11. **§4.1, first headline: "the model requires 56 supplied numbers."** The plain-words
    opening is careful — "had to be supplied before the model could be compared with the
    sky" — and §6.2 concedes without reservation that the nuisances are not part of the
    physics. "The model requires" attributes to the model what the draft elsewhere is
    careful to attribute to the analysis. Match the headline to the opening paragraph's
    wording.

12. **Residual, not a defect.** $P_{\rm full}$ is a measure this paper introduces and
    applies to exactly one family of analyses. Without one calibration case counted the
    same way, a reader has no way to judge whether 56 is a large number or an ordinary
    one. The draft partly defuses this by resting no claim on the ratio, and §5's
    admission that half the series is a floor is honest about the series. I raise it
    because a reader will, not because I think it is answered wrongly.

---

## D. Checklist disposition

| # | Item | Result |
|---|---|---|
| 1 | §3 prior in any disguise | pass — searched, absent |
| 2 | Numbers traceable | mostly pass; fails at B1 (caption), C8 ($N_3$ unit), B4 (uncited sources for `[indicated]` results) |
| 3 | Mainstream fairly stated | pass in substance; C7 on "without qualification" and the missing quotation locator |
| 4 | Nulls and greys included | pass, strongly |
| 5 | Conclusions within results | pass; C11 is a wording drift, not overreach |
| 6 | Speculation confined | pass, vacuously |
| 7 | Symmetric scepticism | pass |
| 8 | Plain opening paragraph | pass — a physicist outside cosmology can restate it, and it concedes the good ratio in its own voice |
| 9 | One real object, data, models over it | **fail** (B2) |
| 10 | Axis units, legend, caption point | **fail** (B1 caption wrong, B6 legend occlusion) |
| 11 | Anomalies explained where they appear | **fail** (B3, two counts); otherwise unusually good — the 645-bin trap, the negative KL divergences, the 27-vs-28 documentary conflict and the `acib217` borderline entry are all handled exactly as the standard asks |
| 12 | Numbered references, identifiers, unretrieved marked | **fail** (B4); identifiers present, four spot-checks exact, unretrieved *data products* correctly listed |
| 13 | Declarative headline claims | pass, with B5 the exception |

---

## E. What would earn a pass

Items B1 and B3 are corrections of fact and take an hour. B4 and B6 are mechanical. B5 is
a one-word label change or a five-word insertion. B2 is the only item requiring
production, and it needs a plot, not an analysis.

I found no error in the audit itself. Resubmit with the six items in section B addressed
and I expect to pass it.
