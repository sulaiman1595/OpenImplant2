# Phase 5ap - the SIMS profiles of Bohmayr's dissertation (stated oxide, tilt, twist) against the presets (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ap-bohmayr-sims and committed with the scripts before any run.

## Data
W. Bohmayr, dissertation TU Wien 1995, chapter 6 (https://www.iue.tuwien.ac.at/phd/bohmayr/, node115-124,
node128; text read; figures are GIF images, saved with the user's permission to validation/phase5ap/runs/img,
not in git). Figure titles as printed (read at full size):
| name | implant | tilt / twist | oxide | SIMS points | integral / stated dose |
|---|---|---|---|---|---|
| B40 | B 40 keV, 5e13 | 7 / 180 | 10 nm | 54 | 1.04 |
| B280 | B 280 keV, 5e13 | 7 / 63 | 10 nm | 118 | 0.96 |
| P50 | P 50 keV, 3e14 | 7 / 180 | 10 nm | 134 | 0.98 |
| As50 | As 50 keV, 1e14 | 7 / 180 | 10 nm | 105 | 0.88 |
| As30 | As 30 keV, 1e14 | 30 / 180 | 10 nm | 64 | 0.90 (with the surface spike) |
| B5 | B 5 keV, 5e13 | 7 / 22 | 0 nm | 92 | 0.91 |
| B10 | B 10 keV, 5e13 | 7 / 22 | 0 nm | 69 | 0.95 |
Digitised by digitise.py: marker centres by a matched filter on the two-level images, axes from the
frame lines and major ticks matched to the printed labels (digitise.log; overlays inspected). Reading
error about 1 pixel: 0.2-0.8 nm in depth (2.5 nm for B280), 0.006-0.01 decades. The integrals show that the
absolute scales are right, so absolute levels are used.
NOT used: Fig. 6.1 (B 35 keV on axis, data of Morris et al., the UT Austin set already compared in Phase
5af); BF2 40 keV (no molecular ions in the crystal engine); the second SIMS curve of B5 and B10.

## What is not known about the data (stated, not resolved)
- who measured the profiles and how; whether "10 nm oxide" was measured or nominal; whether the depth
  axis starts at the oxide surface (ASSUMED here, as SIMS sputters from the surface);
- the twist reference: Fig. 2.7 of the dissertation shows 0 deg twist at the (110) flat, which is the
  convention of this code; 180 deg is then equivalent to 0, 63 to 27, 22 to 22 (crystal symmetry). At 7 deg
  tilt and twist 0 the beam lies in a {110} plane (planar channeling), so the four "180 deg" curves
  are also run with twist 45 as a SENSITIVITY row;
- B5 and B10: the figures show a second SIMS curve of the same implant taken with the primary beam at
  40 deg, which lies clearly deeper than the one digitised (0 deg). The measurement itself is uncertain
  by about that difference, so these two curves get NO verdict; with "0 nm oxide" a 15 A native oxide
  is run as a sensitivity row.

## Runs (compare_bohmayr.py)
implant_si, 300 K, 102,400 ions, oxide and angles as stated, jackknife over 20 groups, 20-ion rule, bins 25 A
(B5, B10, As30, As50), 50 A (B40, P50), 200 A (B280); depth at the deepest crossing of fixed concentrations:
B40: 1e18, 3e17, 1e17, 3e16, 1e16;  B280: 1e18, 3e17, 1e17, 3e16, 1e16;  P50: 1e19, 3e18, 1e18, 3e17, 1e17, 3e16;
As50: 1e19, 3e18, 1e18;  As30: 1e19, 3e18 (below that the SIMS is noise);  B5: 1e19, 3e18, 1e18, 3e17, 1e17;
B10: 3e18, 1e18, 3e17, 1e17.
Settings: boron: default (srim) and preset 'boron_imsil' (B280: the preset is expected to refuse, it is
valid to about 150 keV; then srim only); phosphorus: default and preset 'phosphorus_imsil'; arsenic:
default, preset 'arsenic_weak', and the Phase 5ao option (hobler_table='imsil' with rho_dechannel = 2 N_Si).

## Statements fixed beforehand
- a setting FITS a curve if every level is within 10 % (a level not reached counts as a miss);
- reported per curve and setting: the deviations with their errors, and FITS or not; for the
  sensitivity rows the same, marked as such;
- verdict per preset: how many of its curves (boron: B40; phosphorus: P50; arsenic: As50, As30) it fits
  in the nominal row; B5, B10 and B280 are reported without verdict (B280 only if the preset refuses);
- nothing is adopted or changed by this phase.

## Disclosure
The dissertation's own simulations (MCIMPL with Hobler's parameters of its Tables 2.5, 2.6) follow
these SIMS curves closely, as the figures show; that is their calibration data or close to it. No run
of this code under these conditions exists. Expected from earlier phases: boron with the preset
within 5-10 % at 40 keV; phosphorus and arsenic at 1e14-3e14 through 10 nm oxide not known (all earlier
comparisons had 0-16 A): a 10 nm oxide scatters the beam strongly, so the dose model should matter less.

## Additions after the result was seen (2026-11-16; addition.py, addition.log)
1. The depth origin was an assumption. Test on the cached runs: centre of the region above 70 % of
   the maximum, simulated against measured, with depth counted from the oxide surface and from the
   silicon surface.
2. Phosphorus: the preset changes stopping, f_rec / N_sat and the de-channeling rule together. Two
   runs separate them: IMSIL stopping with the default dose model; the same with f_rec 0.8, N_sat = N_Si
   and the default rule.
3. The captions of Figs. 6.17 and 6.20 were re-read in full (a filter had dropped lines): alpha is the
   angle of incidence of the primary sputtering beam; the SIMS was done with 2 keV primary ions (the
   species is an image). Who measured the profiles is not said there either.
All seven overlays of the final digitiser were inspected (points sit on the markers; legends excluded).
