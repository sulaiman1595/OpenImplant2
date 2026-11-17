# Phase 5bi - Phases 5ac and 5ah again with the real wafer option instead of the emulation (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bi-rerun-wafers, committed with the script before any run. Announced to the user
after Phase 5bh, which showed that the emulation (a (100) crystal with the beam along the other axis) loses ions through
its wrong face and is biased deep by up to about 2 % in the mean (boron 45 keV).

## Runs (rerun_wafers.py), every setting as then except the wafer
- Phase 5ac: boron 17 / 45 / 100 / 150 keV, 1e13, no damage, along [111]: now `wafer='111'`, normal incidence (the flat does
  not matter at normal incidence; (1,-1,0) is given), oxide 20 A (nominal) and 10 A given as they are (the emulation had
  scaled them to keep the path length); settings srim, preset boron_imsil (K1), hobler1991 (H91); 102,400 ions; depth where
  concentration / dose falls through 1e4 and 1e3 cm^-1 against the SIMS edges of Hobler 1990 Fig. 5.
- Phase 5ah: phosphorus 25 keV on (110) wafers, panels b, e, f of Herzog 1995 (38, 10, 30 deg from [110]; 1.2-1.5e13): now
  `wafer='110'` with the flat chosen so that twist 0 tilts the beam towards the in-surface direction used then
  (flat = normal x direction), tilt = the angle, oxide 0 and 10 A as they are; the "nominal" and "alternative" directions
  and the four models of then (P1 REF, P1 W, P1 no damage, srim no damage); 102,400 ions; depth at the absolute levels.
  New against then: the damage of the dose model is now binned along the true wafer normal.
Errors: 8 disjoint subsets / sqrt 8.

## Statements fixed beforehand
- Per row: deviation from SIMS then (the logged emulation) and now; FITS = every level within 10 % (the rule of both
  phases), then and now.
- "The verdicts of Phases 5ac and 5ah STAND" if no row changes between fits and not fits; otherwise the changed rows are
  listed and the SCORECARD lines of those phases corrected.
- Expected from Phase 5bh: changes of up to about 2 % for absolute levels near the top of a profile, less at deep edges.
- No setting is changed and nothing is adopted.

## Disclosure
Known then: 5ac: K1 and H91 fit all four energies at both oxides (edges within 5 %), srim none; 5ah: the 7-deg-type panel
within 10 % with 10 A oxide and the weak rule, plane / [211] panels no fit by the 10 % rule. No run with the real option
exists for these cases (Phase 5bh ran boron 45 keV without oxide only).
