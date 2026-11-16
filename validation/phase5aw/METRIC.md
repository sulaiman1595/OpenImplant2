# Phase 5aw - boron at tilt 0, 4, 9 deg with stated rotation (Klein, Park, Tasch 1990) against the presets (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5aw-klein-tilt and committed with the data and scripts before any run.
The user asked for this comparison.

## Why
Phase 5av: two measurements of boron near 10 keV disagree (Bohmayr, 7 deg: this code matches; Claudio, 15-30 deg:
this code is 20-30 % too shallow). A third measurement with stated tilt AND rotation, at low dose, is held and
was never used: Klein, Park, Tasch, IEDM 1990, pp. 745-748 (refs/IEEE; read in full in Phase 5g), Figs. 3 and 4:
boron 15 keV and 35 keV, 1e13 cm^-2, (100) Si, tilt 0, 4, 9 deg at rotation 0 and 30 deg; SIMS.

## Data (digitise_klein.py, digitise_klein.log, data/klein1990/crossings.csv)
The SIMS curves are chains of open diamonds; the mask of the diamonds separates them from the paper's own
simulation lines (runs/mask_*.png inspected). Read: the depth at which each curve falls through 1e17, 10^16.5
and 1e16 (below that the SIMS runs into its noise floor), centre and half width of the band. Where the 4 and
9 deg curves run together (15 keV rotation 0 at 1e17; 35 keV rotation 0 at all levels) one wide band is
recorded for both. Check of the reading: the 0 deg curve appears in both panels of each figure and comes out
the same within 1.2 nm (253.3 / 254.5, 280.3 / 280.5, 296.0 / 296.5 nm; 402.8 / 402.8, 432.9 / 433.2, 456.6 / 456.9 nm).
Calibration from the major ticks of both vertical axes (the scan is skewed by about 0.6 deg; corrected).
Not stated in the paper: surface oxide, beam divergence ("appropriate values ... have been determined"), and
the reference direction of the rotation angle (taken as this code's twist, as for the other data of the same
laboratory used in Phases 5a-5ag).

## Runs (compare_klein.py)
implant_si('B', 15 or 35 keV, 1e13, tilt, twist = rotation), 102,400 ions, 300 K, bare surface, dose model on (it
does nothing at 1e13); settings default and preset 'boron_imsil'. Depth at the deepest crossing of the three
levels (25 A bins at 15 keV, 50 A at 35 keV; jackknife over 20 groups; 20-ion rule).
Sensitivity rows (preset only): 15 A oxide; beam divergence 0.5 deg.

## Statements fixed beforehand
- a curve (energy, rotation, tilt) is FITTED if every level is within 10 %, or within the half width of the
  band where that is larger (merged bands); a level the simulation does not reach is a miss;
- THE VERDICT is for the preset on the eight OFF-AXIS curves (tilt 4 and 9 deg; two energies, two rotations),
  bare surface: the number fitted. The four on-axis curves are reported without verdict (they depend on
  oxide and divergence more than on anything tested here);
- for the question of Phase 5av, from the four 15 keV off-axis curves with the preset: "this code is too
  shallow off axis at low energy" if at least three of them miss with every level negative; "it is not" if
  at least three are fitted; otherwise undecided;
- nothing is adopted or changed.

## Disclosure
Known for the same laboratory's data: Park et al. 1991, 35 keV at 7 / 30, bare: 11-18 % too shallow with the preset
two decades below the maximum (Phase 5ag; a labelling question in that paper is open); Tian's 15 keV at 1 / 0:
within 2-5 % (Phase 5p). 15-17 keV on <100>: 6-14 % too shallow (Phases 5k-5o). No run of this phase exists.
