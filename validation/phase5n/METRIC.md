# Phase 5n - metric for phosphorus against the Herzog et al. data (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5n-herzog-phosphorus and committed, with the digitised curves and
the digitiser, before any simulation of this project is compared with them.

Data: Herzog, Simionescu, Hobler, Palmetshofer, Piplits, Grasserbauer, ESSDERC 95, Fig. 1 (read in
full): P 25 keV, SIMS (Cameca IMS 3f), lowest-dose curves digitised from the scan by
validation/phase5n/digitise_herzog.py (axes from the tick marks: residuals <= 0.0009 um and <= 0.007
decades; the SIMS polyline separated from the simulation staircase by stroke direction; overlays in
validation/phase5n/overlays were inspected). The flat top of each curve coincides with the staircase
and is not digitised, so C_max is NOT used: levels are absolute concentrations.
| Role | Panel | Condition | Levels (cm^-3) |
|---|---|---|---|
| DECISION | c | (100) Si, tilt 0 / rotate 0 ([100] channeling), 1.5e13 cm^-2 | 3e17, 1e17 |
| VETO | a | (100) Si, tilt 7 / rotate 0, 1.3e13 cm^-2 | 3e17, 1e17, 3e16 |
| DIAGNOSTIC, reported | d | (110) Si, tilt 0 ([110] channeling), 1.2e13 cm^-2; EMULATED here on a (100) crystal (tilt 45 / twist 45, depth along the beam) | 1e17, 3e16 |
Quantity: depth where the concentration last falls below the level (deepest crossing; SIMS: linear
interpolation of the digitised points in log concentration; simulation: counts per 100 A bin x stated
dose / (ions started x bin width), jackknife error over 20 groups; a level is used only if the SIMS
curve crosses it and every candidate has at least 20 ions beyond it). FITS = every used level within
+-10 % in depth (Phase 5f tolerance).

Not stated in the paper (its "further details" are in J. Appl. Phys. 77, 3697, not held): native
oxide, beam divergence. Rows, run for every candidate: oxide 0 / 10 / 20 A with divergence 0, and
oxide 10 A with divergence 0.5 deg. Damage: implant_si default (damage on, MCIMPL constants of this
code for phosphorus); one extra row without damage (oxide 10 A) is reported.
Rule: a candidate PASSES if in at least one of the four rows it fits panel c and panel a (the same
row for both). The row(s) are reported. 51,200 ions per run; crystal depth 8000 A (a, c), 12,000 A (d).

Candidates: srim (default); P1 = stopping='hobler', hobler_table='imsil' (the phosphorus set printed
in this same paper); P2 = stopping='hobler_srim', hobler_table='imsil' (this code's construction).

What panel d is for: Herzog's figure shows IMSIL with these parameters following the [110] SIMS
(channelled plateau to about 0.6 um). If this engine with P1 reproduces panel d, the engine's <110>
behaviour is right for the calibration data and the 30-40 % excess against Cai's boron <110> SIMS
(Phase 5l) points at those data; if it does not, the engine (or the emulation) is at fault. Stated
before the run: within 10 % at both levels counts as "reproduces".

Disclosure: Phase 5m is known (P1 against Cai's second-hand phosphorus curves: channelled tail and
off-axis profile right, first level at 15 / 50 keV 13-20 % too shallow; no candidate passed). The
figure and the overlays have been looked at, including the paper's own IMSIL histograms, which lie
close to the SIMS in all three panels; this test is therefore about THIS ENGINE running the
published calibration (and the damage model at 1.2-1.5e13), not about the parameters. No simulation
of this project has been compared with these curves. Expected outcome: not known.
