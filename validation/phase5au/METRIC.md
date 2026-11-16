# Phase 5au - amorphous layers from deposited energy (the CED criterion of Bohmayr's chapter 5), opt-in (fixed BEFORE the comparison runs)

Written 2026-11-16 on branch phase5au-energy-criterion and committed with the code and scripts before any
comparison with measured thicknesses. The user chose: boron, silicon, phosphorus and arsenic as published;
an option, no default changed.

## The model (crystal.py: CED_TABLE, ced_threshold, ImplantSiResult.ced / amorphous_layers(criterion='energy'))
W. Bohmayr, dissertation TU Wien 1995, chapter 5 (node94-110; text of sect. 5.1, 5.2.2, 5.2.3, 5.3, 5.4, 5.5 read;
eqs. 5.1-5.5 and Tables 5.1, 5.2 read as images; sect. 5.2.1 and Figs. 5.2-5.7 other than 5.4 not opened):
a depth is amorphous when dose x e_d(z) >= e_c(z, T), with e_d the nuclear energy transferred by the ions
per atom and unit dose, e_c0 = 12 eV per atom, the temperature law of eq. 5.2 and the position dependence of
eqs. 5.3, 5.4 with the parameters of Tables 5.1 (B 40 keV: 77 meV, 305 K; Si 300 keV: 120 meV, 426 K; P 40 keV:
90 meV, 437 K; As 120 keV: 120 meV, 600 K) and 5.2 (e_E 0.63, e_T 0.31, measured for silicon ions and used by
the dissertation for every ion). CALIBRATION of another simulator (R5).
What this code adds, stated as its own choices:
- e_d is the kernel's existing tally of the nuclear energy transferred by the ions (recoils are not
  followed in implant_si, so the energy is deposited where it is transferred); no kernel change;
- eq. 5.5 (T_inf,max at another energy scales with e_d,max^e_T) needs e_d,max at the reference energy; the
  dissertation does not print it, so it is computed with this code (reference.py: 7 / 30, bare, no damage:
  10.11, 32.22, 86.30, 235.9 eV per A and ion for B, Si, P, As). The dissertation tested eq. 5.5 between 150 and
  300 keV for silicon ions only;
- it only reports layers: the ions still see the dose model's defects, not this criterion.
Check of the coding (test): eq. 5.2 with the silicon numbers gives 12.0, 16.6, 33.8, 45.7 eV per atom at 82, 197,
274, 296 K; Fig. 5.4 of the dissertation shows about 12, 16, 33, 45.

## Data
- Arsenic: the 13 measured thickness points of Tian et al. 1998, Fig. 3 (data/tian1998/fig3_thickness_points.csv;
  6 RBS, 7 differential reflectometry; 15-180 keV, 1e14-8e15), as in Phase 5z.
- Phosphorus: Posselt et al. 2003, P 140 keV, "an amorphous layer about 280 nm thick" by RBS/C at 4.8e15 on
  axis and 6.71e15 at 7 deg (Phase 5y).
Not covered: BF2 (no parameters; fluorine not followed). Boron: no measured layer held.

## Runs (thickness_ced.py)
Arsenic exactly as Phase 5z: implant_si('As', E, dose, 7 / 30, default stopping and dose model, no oxide), 25,600
ions, 400 dose steps, crystal depth 5 x the largest measured thickness of that energy, 3 seeds, 300 K.
Phosphorus as Phase 5y: 140 keV, [001] 4.8e15 and 7 / 22.5 6.71e15, oxide 15 A, depth 6000 A, 3 seeds; settings
default and preset 'phosphorus_imsil'.
Thickness, both criteria on the SAME runs: deeper edge of the amorphous region (defects: C >= 0.2 N_Si, the
code's default; energy: dose x e_d / e_c >= 1), linear interpolation between bin centres; for the energy
criterion the region is the one containing the maximum of dose x e_d / e_c.
Sensitivity (no new runs): the energy criterion at 280 and 320 K for arsenic.

## Statements fixed beforehand
- a point is FITTED if within +-10 % or within the reading uncertainty, whichever is larger; counts
  for RBS and reflectometry separately, for each criterion; phosphorus: within 10 % of 280 nm;
- the energy criterion "does better for arsenic" if it fits more of the 13 points than the default
  criterion, "worse" if fewer, "the same" otherwise; the largest deviation of each is reported too;
- nothing is adopted or changed: a default is the user's decision, to be put to him with the numbers.

## Disclosure
Known: Phase 5z, default criterion: arsenic layers 11-17 % too thick against RBS at 5e14-8e15 and 48 nm
against 29 / 17 nm at 50 keV, 1e14. One trial run of this phase (As 120 keV, 5e14, 7 / 30, 6,400 ions): energy
criterion 105 nm, default 138 nm (Tian's 100 keV, 5e14 RBS point: 104 nm; not the same energy). Seen while
testing: with the arsenic parameters at 300 K the printed equations make e_c FALL away from the damage
maximum (25 eV per atom at the maximum, 22 at half of it) before it becomes infinite below about a tenth of
the maximum; for silicon ions it rises, as in Fig. 5.4. No other run exists.

## Additions after the result was seen (2026-11-16)
- check_fig54.py: the position dependence for 300 keV silicon ions against values read by eye off Fig. 5.4.
- addition.py: the criterion with ONE threshold for all depths (eq. 5.2 at the damage maximum), and the
  threshold each measured arsenic point would need. One seed.

## CORRECTION after the first result (2026-11-16); the first result stays on record as v1_*.log
A review found that the reference e_d,max (235.9 eV per A and ion for As 120 keV) was about twice what the
comparison runs themselves gave (about 130). Two errors of this code's own choices, both in the text above:
1. e_d was taken as the RAW nuclear energy transfer (tally T[1]). The dissertation's "damage energy" is the
   transfer less what the recoils lose to electrons. Evidence: its Fig. 5.3 (opened only now) shows, for 300 keV
   silicon ions, a maximum of 21.8 eV per A and ion at 0.335 um; this code gives 32.4 at 0.29 um with the raw
   transfer and 21.9 at 0.32-0.35 um with the modified Kinchin-Pease damage energy (recovered from the defect
   tally T[2]). e_d is now the damage energy.
2. The reference runs were made in a PERFECT crystal (damage off), where the arsenic profile has its maximum
   in the first bin at the surface (147 against about 80 eV per A in the body of the profile), while the
   comparison runs, with damage, have none. The reference is now computed in a randomised lattice (the
   code's stand-in for amorphous silicon): 7.245, 21.89, 35.90, 86.05 eV per A and ion for B 40, Si 300, P 40,
   As 120 keV (the silicon value against the dissertation's 21.8).
METRIC's statement that the dissertation does not print e_d,max is wrong for silicon ions (Fig. 5.3).
Everything was rerun with the corrected quantity (thickness_ced.log, check_fig54.log, addition.log). The
statements fixed beforehand are unchanged and are applied to the corrected runs; the first verdict
(v1_thickness_ced.log: "worse", 0 against 2 of 13) is the same.
The phosphorus test is Posselt's stated 280 nm, as written above, not the Tian damage profiles named in
the plan shown to the user (those have the normalisation problem of Phase 5y).
