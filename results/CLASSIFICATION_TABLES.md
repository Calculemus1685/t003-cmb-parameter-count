# Phase 6 — the supplied / determined / floating measurement, and how much the six care

Produced by `code/classify.py`, `code/wmap_asz.py`, `code/nuisance_impact.py` and rendered by `code/write_classification_tables.py`. Rules fixed in `METHOD.md` §5 before any width was computed: **R1** on r = σ_post/σ_prior with boundaries 1/3 and 1/√2; **R2** on the Kullback–Leibler divergence with boundaries 0.10 and 0.65 nat; **R3** = R1 with the boundaries moved to 0.5 and 0.9. σ_prior for a flat prior on [a,b] is (b−a)/√12 (A9); where a parameter carries both a Gaussian and a flat prior, σ_prior is the binding one.

**The pre-registered sanity check of METHOD §5.5 passed.** All six sampled cosmological parameters come out `determined` under R1 at both Planck vintages, with r between 0.0001 and 0.13. Had any come out `partial` or `floating`, the rule would have been suspect and this section would say so before anything else.

## 1. The counts

| release | nuisances classified | supplied | determined | partial | floating | rule |
|---|---|---|---|---|---|---|
| Planck 2018 (PR3) | 21 | 10 | 5 | 4 | 2 | R1 |
| Planck 2018 (PR3) | 21 | 8 | 6 | 5 | 2 | R2 |
| Planck 2018 (PR3) | 21 | 5 | 7 | 8 | 1 | R3 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 3 | 5 | R1 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 3 | 5 | R2 |
| Planck 2013 (PR1) | 14 | 2 | 4 | 4 | 4 | R3 |
| WMAP 9-year (2013) | 1 | 0 | 0 | 0 | 1 | R1, *indicated* — prior inferred, not read |
| WMAP 7-year (2011) | 1 | 0 | 0 | 0 | 1 | R1, *indicated* — prior inferred, not read |
| WMAP 5-year (2008) | 1 | 0 | 0 | 0 | 1 | R1, *indicated* — prior inferred, not read |
| WMAP 3-year (2006) | 1 | 0 | 0 | 0 | 1 | R1, *indicated* — prior inferred, not read |
| WMAP 1-year (2003) | 0 | — | — | — | — | no nuisance parameter; nothing to classify |
| Planck 2015 (PR2) | *not reproducible* | — | — | — | — | no baseline chain held |

METHOD §5.2 requires the counts with `partial` merged each way, so that a reader who wants the brief's three labels can have either version:

| release | rule | partial → supplied | partial → determined |
|---|---|---|---|
| Planck 2018 (PR3) | R1 | supplied 14, determined 5, floating 2 | supplied 10, determined 9, floating 2 |
| Planck 2013 (PR1) | R1 | supplied 5, determined 4, floating 5 | supplied 2, determined 7, floating 5 |

## 2. Per likelihood component

At both Planck vintages **every sampled nuisance parameter belongs to the high-multipole likelihood**. The low-ℓ temperature likelihood, the low-ℓ polarisation likelihood and the lensing likelihood introduce none of their own; they require the one absolute calibration parameter, which the high-ℓ likelihood declares and which is counted there once (METHOD §3.4).

**Planck 2018 (PR3)**

| component | nuisances varied | supplied | determined | partial | floating |
|---|---|---|---|---|---|
| `plik_rd12_HM_v22b_TTTEEE` | 21 | 10 | 5 | 4 | 2 |
| `commander_dx12_v3_2_29` | 0 | — | — | — | — |
| `simall_100x143_offlike5_EE_Aplanck_B` | 0 | — | — | — | — |
| `smicadx12…` (lensing) | 0 | — | — | — | — |

Within that component, by what the parameter models:

| models | parameters | R1 class of each |
|---|---|---|
| totcal (shared with commander, simall, lensing) | 1 | `calPlanck` supplied |
| gcib | 1 | `acib217` determined |
| gibXsz | 1 | `xi` floating |
| sz | 1 | `asz143` partial |
| pointsource | 4 | `aps100` determined, `aps143` determined, `aps143217` determined, `aps217` determined |
| ksz | 1 | `aksz` floating |
| galactic dust TT | 4 | `kgal100` supplied, `kgal143` supplied, `kgal143217` partial, `kgal217` partial |
| galactic dust TE | 6 | `galfTE100` supplied, `galfTE100143` supplied, `galfTE100217` supplied, `galfTE143` supplied, `galfTE143217` supplied, `galfTE217` partial |
| icalTP | 2 | `cal0` supplied, `cal2` supplied |

**Planck 2013 (PR1)**

| component | nuisances varied | supplied | determined | partial | floating |
|---|---|---|---|---|---|
| `CAMspec_v6.2TN` | 14 | 2 | 4 | 3 | 5 |
| `commander_v4.1_lm49` | 0 | — | — | — | — |
| `lowlike_v22` | 0 | — | — | — | — |

Within that component, by what the parameter models:

| models | parameters | R1 class of each |
|---|---|---|
| point source | 3 | `aps100` partial, `aps143` determined, `aps217` determined |
| CIB | 2 | `acib143` floating, `acib217` determined |
| tSZ | 1 | `asz143` floating |
| point source correlation | 1 | `psr` determined |
| CIB correlation | 1 | `cibr` floating |
| CIB spectral index | 1 | `ncib` partial |
| relative calibration | 2 | `cal0` supplied, `cal2` supplied |
| tSZ-CIB correlation | 1 | `xi` floating |
| kSZ | 1 | `aksz` floating |
| beam eigenmode | 1 | `bm_1_1` partial |

## 3. Every sampled parameter, both Planck vintages

### Planck 2018 (PR3)

Chain: `data/extracted/chains_PR3_base_plikHM/base/plikHM_TTTEEE_lowl_lowE_lensing`, 4 files, 25225 rows, weight 57848. Burn-in: not re-cut; PR3 .properties.ini records burn_removed=T.

σ_post is cross-checked against the `.margestats` the release itself ships with the chain: the largest relative deviation over all 27 sampled names is 7.8e-05.

| parameter | class | prior | σ_prior | σ_post | r | D_KL/nat | R1 | R2 | R3 | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| `omegabh2` | C | [0.005, 0.1] | 0.027424 | 0.00014575 | 0.0053 | 5.061 | determined | determined | determined |  |
| `omegach2` | C | [0.001, 0.99] | 0.2855 | 0.0011782 | 0.0041 | 5.314 | determined | determined | determined |  |
| `theta` | C | [0.5, 10.0] | 2.7424 | 0.00031168 | 0.0001 | 8.906 | determined | determined | determined |  |
| `tau` | C | [0.01, 0.8] | 0.22805 | 0.0073035 | 0.0320 | 3.265 | determined | determined | determined |  |
| `logA` | C | [1.61, 3.91] | 0.66395 | 0.014146 | 0.0213 | 3.672 | determined | determined | determined |  |
| `ns` | C | [0.8, 1.2] | 0.11547 | 0.0041538 | 0.0360 | 3.149 | determined | determined | determined |  |
| `calPlanck` | U | 1.0 +/- 0.0025 | 0.0025 | 0.0024451 | 0.9780 | 0.031 | supplied | supplied | supplied |  |
| `acib217` | U | [0.0, 200.0] | 57.735 | 6.5908 | 0.1142 | 1.994 | determined | determined | determined |  |
| `xi` | U | [0.0, 1.0] | 0.28868 | 0.28495 | 0.9871 | -0.163 | floating | floating | floating | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `asz143` | U | [0.0, 10.0] | 2.8868 | 1.9757 | 0.6844 | 0.203 | partial | partial | partial |  |
| `aps100` | U | [0.0, 400.0] | 115.47 | 28.09 | 0.2433 | 1.237 | determined | determined | determined |  |
| `aps143` | U | [0.0, 400.0] | 115.47 | 7.748 | 0.0671 | 2.525 | determined | determined | determined |  |
| `aps143217` | U | [0.0, 400.0] | 115.47 | 9.1636 | 0.0794 | 2.357 | determined | determined | determined |  |
| `aps217` | U | [0.0, 400.0] | 115.47 | 10.056 | 0.0871 | 2.264 | determined | determined | determined |  |
| `aksz` | U | [0.0, 10.0] | 2.8868 | 2.4372 | 0.8443 | -0.007 | floating | floating | partial | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `kgal100` | U | 8.6 +/- 2.0 | 2 | 1.8299 | 0.9150 | 0.017 | supplied | supplied | supplied |  |
| `kgal143` | U | 10.6 +/- 2.0 | 2 | 1.7631 | 0.8816 | 0.027 | supplied | supplied | partial |  |
| `kgal143217` | U | 23.5 +/- 8.5 | 8.5 | 3.2695 | 0.3846 | 0.698 | partial | determined | determined |  |
| `kgal217` | U | 91.9 +/- 20.0 | 20 | 7.235 | 0.3618 | 0.585 | partial | partial | determined |  |
| `galfTE100` | U | 0.13 +/- 0.042 | 0.042 | 0.037916 | 0.9028 | 0.080 | supplied | supplied | supplied |  |
| `galfTE100143` | U | 0.13 +/- 0.036 | 0.036 | 0.029419 | 0.8172 | 0.045 | supplied | supplied | partial |  |
| `galfTE100217` | U | 0.46 +/- 0.09 | 0.09 | 0.085085 | 0.9454 | 0.029 | supplied | supplied | supplied |  |
| `galfTE143` | U | 0.207 +/- 0.072 | 0.072 | 0.053788 | 0.7471 | 0.102 | supplied | partial | partial |  |
| `galfTE143217` | U | 0.69 +/- 0.09 | 0.09 | 0.079914 | 0.8879 | 0.044 | supplied | supplied | partial |  |
| `galfTE217` | U | 1.938 +/- 0.54 | 0.54 | 0.27193 | 0.5036 | 0.351 | partial | partial | partial |  |
| `cal0` | U | 1.0002 +/- 0.0007 | 0.0007 | 0.00061256 | 0.8751 | 0.305 | supplied | partial | partial |  |
| `cal2` | U | 0.99805 +/- 0.00065 | 0.00065 | 0.00062227 | 0.9573 | 0.025 | supplied | supplied | supplied |  |
| `SZComb` | *combination* | 9.5 ± 3 | 3 | 2.6667 | 0.8889 | 0.369 | supplied | partial | partial | METHOD 5.5 / A14. A combination, not a parameter: not added to any count. |

### Planck 2013 (PR1)

Chain: `data/extracted/chains_PR1/base_planck_lowl_lowLike/base/planck_lowl_lowLike`, 8 files, 78373 rows, weight 177447. Burn-in: not re-cut; the pooled weighted sd reproduces the shipped .margestats sddev to better than 1e-4 relative on every sampled name, so the distributed chains already have it removed.

σ_post is cross-checked against the `.margestats` the release itself ships with the chain: the largest relative deviation over all 20 sampled names is 4.2e-05.

| parameter | class | prior | σ_prior | σ_post | r | D_KL/nat | R1 | R2 | R3 | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| `omegabh2` | C | [0.005, 0.1] | 0.027424 | 0.00028292 | 0.0103 | 4.398 | determined | determined | determined |  |
| `omegach2` | C | [0.001, 0.99] | 0.2855 | 0.0026713 | 0.0094 | 4.495 | determined | determined | determined |  |
| `theta` | C | [0.5, 10.0] | 2.7424 | 0.00063349 | 0.0002 | 8.197 | determined | determined | determined |  |
| `tau` | C | [0.01, 0.8] | 0.22805 | 0.013052 | 0.0572 | 2.684 | determined | determined | determined |  |
| `ns` | C | [0.9, 1.1] | 0.057735 | 0.0073054 | 0.1265 | 1.891 | determined | determined | determined |  |
| `logA` | C | [2.7, 4.0] | 0.37528 | 0.024791 | 0.0661 | 2.541 | determined | determined | determined |  |
| `aps100` | U | [0.0, 360.0] | 103.92 | 59.73 | 0.5748 | 0.377 | partial | partial | partial |  |
| `aps143` | U | [0.0, 270.0] | 77.942 | 13.416 | 0.1721 | 1.583 | determined | determined | determined |  |
| `aps217` | U | [0.0, 450.0] | 129.9 | 16.546 | 0.1274 | 1.884 | determined | determined | determined |  |
| `acib143` | U | [0.0, 20.0] | 5.7735 | 5.3372 | 0.9244 | -0.098 | floating | floating | floating | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `acib217` | U | [0.0, 80.0] | 23.094 | 7.4512 | 0.3226 | 0.955 | determined | determined | determined | borderline |
| `asz143` | U | [0.0, 10.0] | 2.8868 | 2.7562 | 0.9548 | -0.130 | floating | floating | floating | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `psr` | U | [0.0, 1.0] | 0.28868 | 0.079861 | 0.2766 | 1.109 | determined | determined | determined |  |
| `cibr` | U | [0.0, 1.0] | 0.28868 | 0.22047 | 0.7637 | 0.093 | floating | floating | partial |  |
| `ncib` | U | 0.7 +/- 0.2 | 0.2 | 0.12407 | 0.6203 | 0.525 | partial | partial | partial |  |
| `cal0` | U | [0.98, 1.02] | 0.0004 | 0.00039744 | 0.9936 | 0.001 | supplied | supplied | supplied | prior from Planck 2013 XV Table 6, p. 13 (c_100) (A30); config-only reading r=0.034 → determined |
| `cal2` | U | [0.95, 1.05] | 0.0015 | 0.0013729 | 0.9153 | 0.014 | supplied | supplied | supplied | prior from Planck 2013 XV Table 6, p. 13 (c_217) (A30); config-only reading r=0.048 → determined |
| `xi` | U | [0.0, 1.0] | 0.28868 | 0.288 | 0.9977 | -0.174 | floating | floating | floating | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `aksz` | U | [0.0, 10.0] | 2.8868 | 2.8443 | 0.9853 | -0.162 | floating | floating | floating | D_KL<0: Gaussian form inapplicable, posterior ≈ prior |
| `bm_1_1` | U | [-20.0, 20.0] | 1 | 0.56656 | 0.5666 | 0.370 | partial | partial | partial | prior from Planck 2013 XV Table 6, p. 13 (beta_ij, 0 +/- 1) (A30); config-only reading r=0.049 → determined |

## 4. WMAP: the one sampled nuisance parameter

NOT READ FROM ANY FILE. No WMAP release distributes the sampler configuration; the chains' logfile.txt line 1 names ../../Inifile/Params/lcdm.ini, which LAMBDA does not ship, and a search of the four likelihood-code distributions for a prior on A_SZ returns nothing. The range below is inferred from the chain's own support and is labelled `indicated` wherever it is used.

| release | A_SZ posterior | chain support | σ_prior (indicated) | r (indicated) | class |
|---|---|---|---|---|---|
| WMAP 3-year (2006) | 1.0262 ± 0.5733 | [0.00003, 1.99995] | 0.5774 | 0.9930 | floating |
| WMAP 5-year (2008) | 1.0353 ± 0.5765 | [0.00026, 1.99997] | 0.5774 | 0.9986 | floating |
| WMAP 7-year (2011) | 0.9741 ± 0.5737 | [0.00022, 1.99985] | 0.5774 | 0.9936 | floating |
| WMAP 9-year (2013) | 0.9713 ± 0.5768 | [0.00000, 2.00000] | 0.5774 | 0.9991 | floating |

At all four vintages the posterior is the prior to within 0.7 %, and the posterior mean sits at the midpoint of the inferred range. A_SZ was marginalised over, not measured.

## 5. The second measurement — how much the six care

Gaussian conditional (Schur complement) on the chain's weighted covariance; METHOD 5.6 item 4 as added by ASSUMPTIONS A31. Label: indicated - a conditional estimated under a Gaussian approximation to the posterior, not a rerun with the nuisances fixed.

| release | parameter | σ marginalised | σ nuisances fixed | ratio | inflation |
|---|---|---|---|---|---|
| Planck 2018 (PR3) | `omegabh2` | 0.00014575 | 0.00013264 | 0.9100 | ×1.099 |
| Planck 2018 (PR3) | `omegach2` | 0.0011782 | 0.0011493 | 0.9755 | ×1.025 |
| Planck 2018 (PR3) | `theta` | 0.00031168 | 0.00030995 | 0.9944 | ×1.006 |
| Planck 2018 (PR3) | `tau` | 0.0073035 | 0.0071762 | 0.9826 | ×1.018 |
| Planck 2018 (PR3) | `logA` | 0.014146 | 0.01344 | 0.9501 | ×1.053 |
| Planck 2018 (PR3) | `ns` | 0.0041538 | 0.0033752 | 0.8126 | ×1.231 |
| Planck 2013 (PR1) | `omegabh2` | 0.00028292 | 0.00024092 | 0.8516 | ×1.174 |
| Planck 2013 (PR1) | `omegach2` | 0.0026713 | 0.0025872 | 0.9685 | ×1.032 |
| Planck 2013 (PR1) | `theta` | 0.00063349 | 0.00062609 | 0.9883 | ×1.012 |
| Planck 2013 (PR1) | `tau` | 0.013052 | 0.012592 | 0.9648 | ×1.037 |
| Planck 2013 (PR1) | `logA` | 0.024791 | 0.023916 | 0.9647 | ×1.037 |
| Planck 2013 (PR1) | `ns` | 0.0073054 | 0.0062873 | 0.8606 | ×1.162 |

One group of nuisances fixed at a time, everything else still marginalised over (σ_fixed/σ_marginal):

**Planck 2018 (PR3)**

| group fixed | `omegabh2` | `omegach2` | `theta` | `tau` | `logA` | `ns` |
|---|---|---|---|---|---|---|
| calibration (calPlanck, cal0, cal2) | 0.998 | 0.996 | 0.999 | 0.997 | 0.966 | 0.996 |
| galactic dust TT (kgal*) | 0.998 | 1.000 | 1.000 | 1.000 | 0.999 | 0.993 |
| galactic dust TE (galfTE*) | 0.996 | 0.999 | 0.999 | 0.999 | 0.999 | 1.000 |
| point sources (aps*) | 0.982 | 0.995 | 0.999 | 0.997 | 0.997 | 0.954 |
| SZ and CIB (acib217, asz143, aksz, xi) | 0.989 | 0.999 | 1.000 | 0.998 | 0.997 | 0.954 |

**Planck 2013 (PR1)**

| group fixed | `omegabh2` | `omegach2` | `theta` | `tau` | `logA` | `ns` |
|---|---|---|---|---|---|---|
| calibration (cal0, cal2) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| beam eigenmode (bm_1_1) | 0.998 | 0.995 | 0.999 | 0.999 | 1.000 | 0.999 |
| point sources (aps*, psr) | 0.983 | 0.992 | 0.998 | 0.996 | 0.996 | 0.985 |
| CIB (acib143, acib217, cibr, ncib) | 0.993 | 1.000 | 1.000 | 0.995 | 0.990 | 0.980 |
| SZ (asz143, aksz, xi) | 0.998 | 1.000 | 1.000 | 0.998 | 0.996 | 0.991 |

**WMAP**, where there is one nuisance and the conditional is exactly σ√(1−ρ²):

| release | strongest correlation with A_SZ | largest effect on any of the six |
|---|---|---|
| WMAP 3-year (2006) | `omegabh2` +0.114 | `omegabh2` 0.993 |
| WMAP 5-year (2008) | `omegabh2` +0.128 | `omegabh2` 0.992 |
| WMAP 7-year (2011) | `omegabh2` +0.149 | `omegabh2` 0.989 |
| WMAP 9-year (2013) | `omegach2` -0.080 | `omegach2` 0.997 |

## 6. Where METHOD §5.6's own preferred estimators could not be used

METHOD §5.6 fixed an order of preference before the data were looked at. Item 1 (a published nuisance-free chain of the same data combination) is not held. Item 2 (importance reweighting) needs `clik` evaluations. Item 3 (the sample slice) is computable and was computed — and it retains no samples at any slab thin enough to mean *fixed*. The weight retained, at Planck 2018, over 21 nuisance dimensions:

| slab rule | ≤0.5 | ≤1 | ≤2 | ≤3 | ≤5 |
|---|---|---|---|---|---|
| fraction of the marginal width, max_j |nu_j-nu_hat_j|/sigma_j | 0 samples | 22 samples | 7283 samples | 21463 samples | 25224 samples |
| fraction of the best-fit value, max_j |nu_j-nu_hat_j|/|nu_hat_j| | 7 samples | 23 samples | 35 samples | 43 samples | 65 samples |
| Mahalanobis radius in the nuisance block | 0 samples | 0 samples | 0 samples | 165 samples | 15744 samples |

A slab of ±2σ per dimension already retains 29 % of the weight and returns a width within 0.2 % of the marginal one — it is not measuring a conditional at all. The estimator degrades continuously from *too thin to have samples* to *too thick to mean anything*, with no usable window between, and that is a property of 21 dimensions rather than of this chain.

| vintage | second measurement possible? |
|---|---|
| Planck 2015 (PR2) | no baseline chain held; not reproducible |
| WMAP 1-year (2003) | no public chain, and no nuisance parameter to fix |
| WMAP 3/5/7/9-year | chains held and the test is possible with the single nuisance A_SZ; reported in this file |

