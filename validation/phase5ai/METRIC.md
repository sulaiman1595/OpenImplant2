# Phase 5ai - Herzog et al. 1995: wafer rotation of the 7 deg panel, and SIMS scale against the stated dose (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ai-herzog-twist-scale and committed with the scripts and the read
peak points before any run of this phase. Follow-up of Phase 5ah (two things found there).

## Part A - do the SIMS curves of panels a and c hold the stated dose? (data, then simulation)
The digitised curves of Phases 5n / 5r start behind the maximum or leave the part hidden by the
paper's staircases empty. Added here: the surface-to-maximum part of each of the six curves (a and c,
three doses) READ BY EYE on gridded 4x enlargements (overlays/zoom_<panel>_<low|mid|top>.png) as a
few points (data/herzog1995/peak_points.csv; pixel positions; where the SIMS line is hidden under
the staircase the staircase's own level is taken, which the line touches on both sides). Reading
error taken as +-5 px = +-0.026 decade = +-6 % in concentration. Axes: calib.py (the tick code of
Phase 5r). One stray digitised point of a_sims_lowdose.csv (0.0094 um, a tick mark) is left out here.
Quantity: I = integral of the SIMS curve (read part joined to the digitised part; trapezium in linear
concentration) from the first read point to the last digitised point, divided by the stated dose;
and the same fraction for the simulation (P1 = IMSIL phosphorus stopping, default dose model,
oxide 0 and 10 A, the runs of Part B at twist 0; panel c: tilt 0). Reported: S = I(SIMS) /
I(simulation) per curve, with the reading error and the jackknife error.
Statements fixed beforehand: the curve and the dose AGREE if S is within 0.85-1.15 for both oxides.
No correction is applied to anything; if curves do not agree this is recorded as an unknown of the
data set (and its size in depth is given by re-reading the levels with the simulation scaled by S).

## Part B - panel a (tilt 7, "rotate 0") at other wafer rotations
Twist in this code: 0 (tilt towards [011]; used so far), 22.5, 45 (towards [010]); by symmetry 0-45
covers every rotation. P 25 keV, the three doses (1.3e13, 1.2e14, 1.2e15), levels of Phase 5r (low:
3e17, 1e17, 3e16 as Phase 5n; mid: 3e18, 1e18, 3e17, 1e17; high: 3e19 ... 1e17), absolute levels,
deepest crossing, 100 A bins, 102,400 ions, 400 dose steps, crystal 8000 A, jackknife over 20 groups,
20-ion rule. Models: P1 with D0 (default dose model) and D3 (f_rec 0.8, N_sat = N_Si, rho_dechannel
= 2 N_Si: the weak rule of Phase 5r). Oxide 0 and 10 A.
Reported per twist / model / oxide: the differences from SIMS and the number of levels within 10 %.
Statements fixed beforehand:
- the Phase 5r finding for panel a ("the default rule is too shallow at the two higher doses and the
  weak rule is closer") HOLDS AT A TWIST if D3 has more levels within 10 % than D0 at the mid and high
  dose together, for both oxides; it is ROBUST if it holds at all three twists;
- a twist is COMPATIBLE with the lowest-dose curve if some model / oxide has all three levels within
  10 % there.
Nothing is adopted or changed.

## Disclosure
Known: Phase 5ah (panel a, lowest dose, P1 default, no oxide: twist 0 +5 / 0 / -6 %, twist 45 -22 / -31 /
-33 %; SIMS of b, e, f hold 1.23-1.39 times less than the simulation over the digitised window);
Phases 5n, 5r, 5u (all at twist 0). The peak points were read before this file was written; no
integral of them has been computed and no run of this phase exists. Expected: at twist 45 the low
dose will not be compatible (seen); the rest is not known.

## Addition after the result was seen (2026-11-16; calib_bef.py, scale_bef.py)
The integral check of Part A repeated for panels b, e, f (lowest dose) with their maxima read by eye
in the same way: they agree with the dose too; the "30 % deficit" of Phase 5ah was an artefact of
digitised curves without maxima and is withdrawn (VALIDATION.md).
