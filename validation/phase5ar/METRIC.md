# Phase 5ar - BF2 in the crystal engine, model A "boron with BF2 damage numbers" (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ar-bf2 and committed with the code and scripts before any comparison run.
The user chose: model A only; an explicit option, no preset.

## The model (opt-in; defaults bit for bit)
implant_si('BF2', E0, dose, bf2_damage='bohmayr'): the molecule dissociates at the surface; the boron atom
starts with E0 m_B / m_BF2 = 0.2247 E0 (Tian et al. 1998, sect. IV-C; Bohmayr's dissertation, sect.
"Statistisches Modell mit Rekombination"); only the boron atom is followed; the damage of the fluorine
atoms is contained in the damage numbers fitted for the molecule, f_rec = 1.2, N_sat = 5e22 cm^-3 (Bohmayr
Table 2.6; f_rec 1.2 also in the IMSIL manual 2021). CALIBRATION of another simulator (R5). Refused without
bf2_damage. Dose = molecules = boron atoms. No fluorine profile.
Choices of this code, stated: the damage numbers act through this code's statistical model exactly as
for a single ion (the boron cascade times f_rec); the de-channeling rule is the default unless a row
says otherwise.

## Data
1. Bohmayr 1995, Fig. 6.8: BF2 40 keV, 5e13, 7 deg tilt, 63 deg twist, 10 nm oxide; SIMS (boron), 112 points
   digitised (digitise_bohmayr_bf2.py), integral 4.97e13. Depth from the oxide surface (Phase 5ap).
2. Tian et al. 1998, Fig. 7(a): BF2 65 keV, tilt / rotation 1 / 0, 1e13, 5e14, 2e15, 8e15; SIMS (boron), dashed
   curves on a scanned figure (digitise_tian7a.py, the Phase 5a digitiser). The SIMS dashes mostly lie on
   the simulated histograms and are lost; what remains: 13 points for 1e13 (0.009-0.126 um), 8 for 5e14, 11
   for 2e15, 4 for 8e15, none beyond 0.13 um (the three high-dose tails merge in the histogram noise).
   Calibration residual of the y axis: factor 1.065 (flagged by the digitiser: above its 1.05 limit).
   Oxide: not stated (bare is run; 16 A as a sensitivity row, as in earlier phases).

## Runs (compare_bf2.py)
102,400 ions, 300 K, jackknife over 20 groups, 20-ion rule, 25 A bins. Six settings: damage numbers
{boron alone (plain boron at the reduced energy, boron's own f_rec / N_sat: no fluorine at all); model A;
model A with the weak de-channeling rule rho_dechannel = 2 N_Si (comparison row only)} x stopping
{default; preset 'boron_imsil'}.
Quantities:
- Bohmayr: depth at the deepest crossing of 3e18, 1e18, 3e17, 1e17, 3e16;
- Tian 5e14: depth at 3e19 and 2e19; Tian 2e15: at 1e20 and 5e19 (the levels the digitised points bracket
  on the falling side);
- Tian 8e15: depth at 3e20, REPORTED WITHOUT VERDICT (the two points bracketing it are 0.021 um apart);
- Tian 1e13 (flat profile, no usable level): simulated / measured concentration at 0.06, 0.10 and 0.125 um
  (mean of 25 A bins within +-50 A; SIMS interpolated between its points).

## Statements fixed beforehand
- a setting FITS a depth curve if every level is within 10 %; it FITS the 1e13 curve if the three
  concentration ratios are within 0.80-1.25;
- THE VERDICT is for model A with the preset 'boron_imsil' (the recommended boron stopping), nominal rows:
  the number of curves it fits out of four (Bohmayr; Tian 1e13, 5e14, 2e15);
- model A "is needed" if it fits a curve that "boron alone" (same stopping) does not; "does harm" if the
  reverse;
- all other rows are reported the same way without verdict;
- nothing becomes a default and no preset is added, whatever the result.

## Disclosure
Known: boron 5 and 10 keV on a bare surface (Phase 5ap) come out 13-30 % too deep against one of two
SIMS curves; boron 15 keV at 1 / 0 from Tian's Fig. 9 fits within 2-5 % with the preset (Phase 5p). The
dissertation's own simulation follows its BF2 SIMS closely. Expected: at 5e13 through 10 nm oxide the
damage numbers hardly matter; at 5e14-2e15 near the axis model A should be shallower than boron alone;
whether either fits is not known. No BF2 run of this code exists (tests only: 1,600 ions).
