# Phase 5af - boron 80 keV through screen oxides, magnitudes (Park et al. IEDM 1991, Figs. 2, 3) (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5af-park-magnitudes and committed, with the read values, the
reader and the script, before any simulation is compared with them.

## Why
Phase 5i tested the screen-oxide paper only on the SIGNS of its trends, because the figures were
judged too crowded to digitise. At two levels the four curves of Figs. 2 and 3 are in fact separate
(read_park.py), so the magnitudes can be tested. This is the only boron data set held in which the
surface layer is STATED and measured (thermal oxide of 10, 20, 40 nm) and thick enough that the
unknown native oxide does not matter for six of the eight curves. SIMS depth scale "accurate to
within 5 %"; beam divergence "typically <= 0.5 deg" (both stated in the paper).

## Data
data/park1991/fig2_fig3_levels.csv: B 80 keV, 1e14 cm^-2, (100) Si; depth (from the top surface,
oxide included) where each SIMS curve crosses 3e17 and 1e17 cm^-3 on its falling side; Fig. 2 at 0/0,
Fig. 3 at 7/30; bare, 10, 20, 40 nm oxide (axes: tick residuals 0.0005 um and 0.003 decades; line
half-width 0.002-0.007 um). The assignment of the three oxide curves within a figure rests on their
line styles and on the order the paper states in words; the bare (solid) curve is unambiguous.
(The overlays overlay_fig2.png / overlay_fig3.png were written and inspected AFTER the comparison:
VALIDATION.md.)
Values (um), 3e17 / 1e17: Fig. 2: bare 0.694 / 0.724, 10 nm 0.619 / 0.665, 20 nm 0.563 / 0.638, 40 nm
0.529 / 0.611. Fig. 3: bare 0.427 / 0.487, 10 nm 0.459 / 0.533, 20 nm 0.475 / 0.546, 40 nm 0.491 / 0.567.

## Simulation and quantities
implant_si('B', 80, 1e14, tilt, twist = rotation, oxide = 0 / 100 / 200 / 400 A, default damage model),
102,400 ions, crystal 34,000 A, 400 dose steps; depth from the top surface; 100 A bins;
concentration = counts x dose / (ions started x bin width); deepest crossing of 3e17 and 1e17;
jackknife over 20 groups; a level with fewer than 20 ions beyond it: not fitted.
Candidates: srim (default stopping) and the preset 'boron_imsil'.
Rows: nominal = divergence 0, "bare" = no oxide at all; sensitivity rows: bare with a 16 A native
oxide (not stated); divergence 0.5 deg (the stated typical upper value) for all eight curves.
Statements fixed beforehand:
- a candidate FITS a curve if both levels are within 10 % in depth; it PASSES if it fits all eight
  curves in the nominal row; the count of fitted curves is given for every row;
- the size of the oxide effect, D(40 nm) - D(bare) at 1e17: SIMS -0.113 um at 0/0 and +0.080 um at
  7/30; the simulated values are reported with their errors (no rule).
Nothing is adopted or changed.

## Disclosure
Known: Phase 5i (default code: all five trend tests pass) and Phase 5p (with the preset T4 fails its
threshold; bare 80 keV 0/0 at 1e17: 7258 A with the preset, 5618 A with srim, against "about 0.75 um
by eye": the present reading is 0.724 um). So the bare 0/0 curve is known in advance to favour the
preset. The six oxide curves and the bare 7/30 curve have not been compared in magnitude.
