# Phase 5ah - phosphorus 25 keV into (110) wafers off the [110] axis: Herzog et al. 1995, panels b, e, f (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5ah-herzog-panels and committed, with the digitised curves, the
digitisers and the script, before any simulation is compared with them.

## Data
Lowest-dose SIMS curves of Fig. 1, panels b ((110) wafer, tilt 38 / rotate 90, 1.2e13), e ((110) wafer,
tilt 10 / rotate 0, 1.5e13, "along the (111)-plane") and f ((110) wafer, tilt 30 / rotate 0, 1.3e13, "along
the [211]-direction"). Panels b and e: the Phase 5n digitiser unchanged except the frame threshold
(digitise_bef.py); panel f: the seeded line follower of Phase 5r with a guide line, because the SIMS
line runs inside the staircase (trace_f.py); overlays inspected (overlays/panel_b.png, panel_e.png,
panel_f_traced.png). Levels (deepest crossing; digitised neighbours within 0.01 um): b and e: 1e18,
3e17, 1e17 (their 3e16 crossings lie in the noise); f: 3e17, 1e17, 3e16 (its maximum is 1.2e18).
SIMS depths (um): b 0.0475 / 0.0700 / 0.0983; e 0.0557 / 0.0932 / 0.1656; f 0.1028 / 0.2284 / 0.3681.

## Beam directions: what is stated and what is not
The paper gives tilt and "rotate" per panel but not the reference of the rotation. In words it says:
(b) "the incidence direction with respect to the crystallographic axis is the same as in a 7 deg
implantation in (100)-Si"; (e) "along the (111)-plane"; (f) "along the [211]-direction". Those three
statements cannot all follow from one rotation reference: b needs the tilt towards [1 -1 0] (then
rotate 0 would be towards [001]), e and f need it towards [1 -1 2] (then rotate 90 would be towards
[1 -1 -1], and b would be 7 deg off <311>, not <100>).
NOMINAL = each panel as described in words: b: 38 deg from [110] towards [1 -1 0], i.e. 7 deg from
[100]; e: 10 deg from [110] within the (1 -1 -1) plane; f: along [211] (30 deg from [110]).
ALTERNATIVE (reported): the other reading of each: b towards [1 -1 -1]; e and f towards [001].

## Simulation
(110) wafer emulated on the (100) crystal: the beam direction is converted to this code's tilt / twist
(checked numerically), depth = projection of the stopping position on [110] (exact), oxide thickness
scaled so that the path through it is the stated one. implant_si, P 25 keV, stated dose, 102,400 ions,
400 dose steps, 100 A bins, absolute levels, jackknife over 20 groups; 20-ion rule per model.
Candidates: P1 = IMSIL phosphorus stopping with (i) the default dose model REF, (ii) the weak rule W
(rho_dechannel = 2 N_Si), (iii) no damage; srim with no damage (reference).
Rows: oxide 0 and 10 A (not stated; the rows of Phases 5n / 5r).
Statements fixed beforehand: a model FITS a panel if every level is within 10 %; reported per row:
which panels each model fits. No rule of adoption; nothing is changed.
Also reported (data only, no simulation): if panel b really has the direction of panel a, the depth
of a level in b should be cos 38 / cos 7 = 0.794 of that in a (same path, different surface); and,
as a side check of Phase 5n, panel a re-run at this code's twist 45 (tilt towards [010]) instead of
twist 0 (towards [011]), since "the same direction as b" would mean twist 45.

## Disclosure
Known: Phase 5n (panels a, c, d at the lowest dose: P1 fits a and d without oxide, c within 13 %; with
10 A oxide 15-23 % too shallow on c); Phases 5r / 5u (dose dependence). The figure and the overlays
were looked at, including the paper's IMSIL staircases, which follow the SIMS in all three panels.
The data-only ratio b / a was computed before this file was written: 0.75, 0.70, 0.69 at 1e18, 3e17,
1e17. No simulation has been compared with panels b, e, f. Expected outcome: not known.

## Additions after the result was seen (2026-11-16; validation/phase5ah/supplement.py)
The damage dose of the emulation was not scaled (it must be, like the oxide): re-run and reported next
to the pre-set table; SIMS integrals against the dose; overlays of the simulated profiles. See
VALIDATION.md. The pre-set verdicts are those of compare_bef.log.
Further additions (supplement2.py, cached runs): how well the SIMS levels are defined, concentration
ratios on the shoulders, window integrals and a scale sensitivity. (The window integrals suggested
that the SIMS curves hold about 30 % less than the stated dose: WITHDRAWN in Phase 5ai, a digitising
artefact; the digitised curves lack their maxima.)
