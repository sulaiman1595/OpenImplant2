# Phase 5f - metric and decision rule for the Cai et al. boron SIMS data (fixed BEFORE any comparison)

Written 2026-11-15 on branch phase5f-cai-sims and committed before any simulation is compared with
data/cai1999/. Later changes to this file are visible commits and must be reported.

## 0. Disclosure: what is already known
- Phase 5a (Tian Fig. 10b, B 80 keV on axis): srim 19-24 % too shallow; Hobler readings "a, keV"
  -1 to -7 %, "f, eV" +11 to +14 %; "a, eV" like srim; "f, keV" about twice too deep; both surviving
  readings 7-9 % too shallow off axis (B 15 keV 7/30, Tian Fig. 10a).
- The Cai figures were seen (the page was rendered to identify the curves). No simulation of this
  project has been compared with them.
- The 10 % tolerance below is chosen knowing those Phase 5a numbers. It is taken from a stated
  source, not tuned: "accuracy of the depth calibration 5 %-10 %" for SIMS at a commercial laboratory
  (Posselt et al., Appl. Phys. Lett. 83, 545 (2003)). Cai et al. state no depth accuracy.

## 1. Data and roles
data/cai1999 (vector paths, validation/phase5f/extract_cai.py): boron, 1e13 cm^-2, 15 / 35 / 80 keV.
| Role | Curves | Why |
|---|---|---|
| DECISION | fig1: <100>, 0/0, three energies | channel stopping, damage-free, three energies |
| VETO | fig3: <100>, tilt 7 / rotation 30, three energies | the random part must not be spoiled |
| Reported only | fig2: <110>, 0/0 | a (110) wafer; this code has only (100) wafers, so the beam is sent along [110] of a (100) crystal (tilt 45, twist 45) and depth is taken along the beam: an emulation |
Conditions as stated by Cai et al.: native oxide 16 A, 300 K, damage neglected. Not stated: beam
divergence, wafer miscut, SIMS depth accuracy and resolution.

## 2. Quantity (as in Phase 5a)
Depth d_k at which a curve falls to C_max x 10^(-k/2) on its falling edge (deepest crossing, linear
interpolation of log10 C); C_max = the curve's own maximum (data: largest point; simulation: its
histogram maximum, bins of 50 A). Levels are used if they lie at or above 10^16.0 cm^-3 (one decade
above the bottom of the axes, where the SIMS curves turn noisy) and the simulation has >= 20 ions at or
beyond d_k for every candidate. Statistical error: jackknife over 20 interleaved ion groups.
Reported per level: d_k (simulation, data), relative difference in %, and z with the statistical and
line-width errors only.

## 3. Simulations
implant_si(oxide=16, damage=False, 300 K), 102,400 ions per run; fig2: oxide 16 cos(45 deg) so that
the path through the oxide is 16 A. Candidates: srim (default) and Hobler f/eV, f/keV, a/eV, a/keV
(Wittmann table; for boron both tables agree). Q4 is not a variant (Phase 5a, MISSING.md).
Sensitivity rows, run for every candidate on DECISION and VETO curves: beam divergence 0.5 and
1.0 deg (this code's Gaussian divergence); DECISION curves also tilt 0.5 deg. Nominal: divergence 0,
tilt as stated.

## 4. Decision rule
A candidate FITS a curve if every used level is within +-10 % in depth (section 0).
A candidate is CHOSEN for Q1-Q2 only if, in the nominal row,
 1. it fits all three DECISION curves and all three VETO curves;
 2. no other candidate does;
 3. in every sensitivity row it still fits all DECISION and VETO curves, or fails by no more than
    the default srim changes between that row and the nominal row at the same level.
Otherwise: no choice; the numbers are reported. If several candidates satisfy 1, none is chosen.
A chosen candidate would become a labelled CALIBRATION preset for boron in (100) Si, 15-80 keV, OFF by
default; changing a default remains the user's decision.
Also reported, no decision: fig2 (<110>), the Phase 5a Tian curve next to fig1 80 keV (two independent
SIMS measurements of the same implant), and chi2 = sum z^2 per curve.
