# Phase 5ax - the Klein boron curves again with the stated beam divergence and an inferred 10 A oxide (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ax-klein-conditions and committed with the script before any run.
The user asked to continue with what is best; this was the recommendation given to him.

## Why
Phase 5aw compared the preset 'boron_imsil' with Klein, Park, Tasch (IEDM 1990) Figs. 3 and 4 on a bare surface
(4 of 8 off-axis curves fitted) and showed, as sensitivities run separately, a 15 A oxide (8 of 8) and a
divergence of 0.5 deg as a Gaussian standard deviation (6 of 8). Neither the oxide nor the divergence was
stated in the IEDM paper. The papers read on 2026-11-16 (refs/IEEE_PAPERS_NOTES.md, last section) give:
- STATED for these boron wafers (Klein, Park, Tasch, IEEE TED 39, 1614 (1992), read in full): "The beam
  divergence of this implanter has been determined to be 0.5 deg"; the sister papers of the same implanter
  call it the half-angle divergence (Yang 1992: "less than 0.5 deg"; Gupta 1992: "approximately 0.5 deg").
- NOT STATED for these boron wafers: the native oxide. "About 1.0 nm" is stated for the arsenic and BF2 wafers
  of the same laboratory and implanter (Yang 1992, Gupta 1992; other batches).
So this phase is NOT "at the stated conditions": it is the stated divergence plus an INFERRED oxide.
The 10 A is a choice of this comparison (R4), not a datum; MISSING.md keeps the oxide of the boron wafers open.

## Divergence: conversion fixed here
The TED paper: "Two different models for the beam divergence are now available, one which spreads the incoming
ion beam isotropically within a cone defined by the divergence angle characteristic of the ion implant machine,
and a second which gives a Gaussian spread to the incoming ion beam, where the input divergence angle sets the
three-sigma angle of the Gaussian distribution of the incoming beam." Which was used for the figures is not
said; whether three sigma refers to the polar angle or to each axis is not said.
This code has one model: two independent Gaussian angles, `divergence` = their standard deviation
(engine.beam_directions; a definition of this code). No code is changed. Conversions (choices of this code):
- VERDICT setting: divergence = 0.25 deg. A beam uniform in solid angle within a cone of half angle 0.5 deg has
  a root-mean-square deviation of 0.5 / 2 = 0.25 deg along each axis; the Gaussian has the same variance.
  A Gaussian standing in for a cone is an approximation of this comparison.
- SENSITIVITY: divergence = 0.167 deg (three sigma = 0.5 deg, taken per axis).

## Data
data/klein1990/crossings.csv as digitised in Phase 5aw (unchanged; overlays inspected, all 36 points on the curves).

## Runs (compare_conditions.py; own runs/ folder; does not import the Phase 5aw scripts)
implant_si('B', 15 or 35 keV, 1e13, tilt, twist = rotation, oxide = 10.0, divergence = 0.25, preset = 'boron_imsil'),
300 K, 409,600 ions (four times Phase 5aw, because one curve is expected near the 10 % line). Depth at the
deepest crossing of 1e17, 10^16.5, 1e16 (25 A bins at 15 keV, 50 A at 35 keV; jackknife over 20 groups; 20-ion rule).
Same again with divergence = 0.167 (sensitivity, off-axis curves only).

## Statements fixed beforehand
- Criterion as in Phase 5aw: a level is within tolerance if |sim - SIMS| <= max(10 % of SIMS, half width of the band).
  New here: a level whose distance from the tolerance line is less than two jackknife errors is BORDERLINE.
  A curve is FITTED if every level is clearly inside, MISSED if at least one level is clearly outside (or not
  reached), UNDECIDED otherwise.
- THE VERDICT: the number fitted / undecided / missed among the same EIGHT OFF-AXIS curves as in Phase 5aw
  (tilt 4 and 9 deg, two energies, two rotations), at oxide 10 A + divergence 0.25 deg.
- On axis, reported separately, same criterion: TWO curves (15 and 35 keV). Rotation has no meaning at tilt 0
  and the 0 deg SIMS curve is one curve drawn in both panels, so Phase 5aw's "all twelve" counted these twice:
  it was ten distinct curves. Judged against the rotation-0 panel reading.
- Phase 5av question, from the four 15 keV off-axis curves: "too shallow off axis at low energy" if at least
  three are missed with every level negative; "not too shallow" if at least three are fitted; else undecided.
- Nothing is adopted or changed. No other oxide thickness, divergence value or tilt offset (the +-2.5 deg
  variation of the actual tilt across a 125 mm wafer, Park et al. 1991) will be tried after the result is seen.

## Disclosure (what is already known)
Phase 5aw, preset, 102,400 ions: bare 4 of 8 off-axis curves fitted (misses: 15 keV 30/4 and 30/9 at -11 to -14 %,
35 keV 30/4 at -11 %, 35 keV 0/9 at +10.6 %); 15 A oxide 8 of 8; divergence 0.5 deg (sigma) on a bare surface 6 of 8.
On axis: bare 15 keV +6.5 / +0.2 / -2.6 %, 35 keV +10.4 / +6.1 / +2.7 %; 15 A oxide 15 keV -3.7 / -4.7 / -5.0 %,
35 keV +5.0 / +2.9 / +0.2 %. The outcome is therefore bracketed in advance: between 4 and 8 of 8, most likely
6 to 8; 15 keV at 30/4 is expected near -9 to -10 % (the reason for the borderline rule). No run of this phase exists.
