# Phase 5aa - arsenic into amorphous silicon (180 keV) and arsenic 5 keV against Cai et al. Figs. 7, 8 (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5aa-cai-p11 and committed, with the extracted curves and the
script, before any simulation of this project is compared with these curves.

## Data
extract_cai_p11.py (vector paths, as Phases 5f / 5x; log-axis tick check <= 0.0028 decades):
- Fig. 7: As 180 keV into AMORPHOUS silicon, SIMS (28 points, to 3000 A); integral 1.02e13 cm^-2.
- Fig. 8: As 5 keV into (100) Si at 0/0 and at tilt 10 / rotation 22, SIMS; integrals 1.00e12 cm^-2
  each (so the dose of these two curves is 1e12, not the 1e13 of the other figures; the text gives
  no dose for them). Oxide 3 A stated for these wafers (HF dip, implanted within 2 hours).
Not stated: how the amorphous silicon of Fig. 7 was made and how thick it was; tilt for Fig. 7.

## Part 1 - Fig. 7: the amorphous (SRIM-2013 physics) engine against SIMS
openimplant.simulate (the Phase 1 engine, default srim stopping; silicon of SRIM's density; normal
incidence; 200,000 ions; 50 A bins). This is the first comparison of the amorphous engine with a
MEASURED profile (Phase 1 proved equivalence with SRIM, not agreement with experiment).
Quantities: (a) mean depth Rp and standard deviation dRp of the profile between 0 and 3000 A (SIMS:
from the curve, linear concentration, trapezoid rule; simulation: from the histogram on the same
range); (b) depth of the maximum; (c) depths where the profile is at C_max x 10^(-k/2), k = 1 ... 6,
on the falling side (deepest crossing) and k = 1, 2 on the rising side (first crossing), levels at
or above 1e15 cm^-3. Statement: a quantity AGREES if within +-10 % (the SIMS depth accuracy quoted by
Posselt et al.; Cai state none); for the rising-side depths, which are small, within +-10 % or 50 A.
Reported; no rule beyond that. Sensitivity row: 16 A SiO2 on top (Cai's general native oxide).

## Part 2 - Fig. 8: arsenic 5 keV in the crystal
implant_si('As', 5, 1e12, oxide 3 A, damage off), 102,400 ions, 0/0 and 10/22; Phase 5f quantities
(depth at C_max x 10^(-k/2), levels >= 1e16, 50 A bins... 5 keV profiles are only 600-800 A deep, so
bins of 10 A are used here instead: stated now). Candidates: srim and the eight unverified readings of
the arsenic "Hobler table" (as Phase 5x). FITS = every used level within 10 %. A candidate PASSES if
it fits both curves. Sensitivity row for srim: oxide 16 A. Nothing is adopted.

## Disclosure
The page was looked at to identify the curves (the paper's own simulations are on it). Known: Phase 5x
(As 15-180 keV at 1e13: srim fits off axis, nothing fits on axis; at 15 keV on axis srim is 7-26 % too
shallow at absolute levels). No simulation of this project has been compared with these curves.
Expected outcome: not known.
