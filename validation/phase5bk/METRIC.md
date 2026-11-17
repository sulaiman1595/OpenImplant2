# Phase 5bk - boron 20 keV channeling implants on real (110) and (100) wafers (Hobler et al. 1995, Figs. 3-7) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bk-hobler95; committed with the data, the digitiser, the seeds, the overlays and the
comparison script before any simulation of this phase. The user was asked "run the Hobler 1995 boron comparison?" and
answered yes.

## Why
The open item of Phases 5k / 5l / 5ab / 5ac / 5bj: against Cai's Fig. 2 the simulated boron profiles along <110> are 32-56 %
too deep with the preset, and no second measurement was held. This paper is the second measurement: the same kind of
implant on REAL (110) wafers, by the group whose stopping model the preset is.

## Source and conditions
G. Hobler, A. Simionescu, L. Palmetshofer, C. Tian, G. Stingeder, J. Appl. Phys. 77, 3697 (1995); supplied by the user
(he decided on 2026-11-16 that the supplied copies count as sources); text read in full, the numbers below checked on the
page image. Boron 20 keV, room temperature, dose rate below 0.1 uA/cm^2; alignment 0.2 deg in tilt, about 1 deg in
rotation, checked by backscattering. SIMS: depth scale "<= +-5 % rel.", concentration +-5 % above 1e16.
- Fig. 3: (110) wafer, tilt 0: along [110]; 1e13, 1e14, 1e15.   Fig. 7: the same at 1e16.
- Fig. 4: (100) wafer, tilt 0: along [100]; 1e13, 1e14, 1e15.
- Fig. 5: (110) wafer, sample edge along a <111> direction parallel to the tilt axis, tilt 10: beam parallel to a (111) plane.
- Fig. 6: the same sample geometry, tilt 30: along [211].
Not in the paper, choices of this comparison (R4): the beam divergence (not stated: 0 in the verdict runs; the paper says
it has little influence); the native oxide was NOT measured: 10 A on the (110) wafers and 15 A on the (100) wafer are the
values the AUTHORS FITTED with their simulator, taken over here and labelled so; the direction of the possible 1 deg
misalignment of Fig. 6 (the authors assumed 1 deg in their simulation; the direction is not given).

## Data (digitise_hobler95.py, seeds.json, digitise_hobler95.log, overlays/; data/hobler1995/*.csv)
The SIMS lines were traced with a line follower from seeds set by eye; every curve was checked on its overlay
(overlays/fig3 ... fig7.png, all.png, edge46.png) before this commit. The authors' histograms lie on top of the SIMS lines
over most of their length (flag in the files); on the falling edges the SIMS lines are free except where they cross the
risers. Known limits of the reading: in Fig. 4 the edges of 1e14 and 1e15 run within a few pixels of each other between
about 1e17 and 1e18 (traced separately, but the assignment there rests on continuity); below 1e16 nothing is used; nothing
closer to the surface than 0.012 um is kept. Reading error of an edge depth: about 2 px = 0.0025 um, small against the
5 % of the depth scale.
Integral of each traced curve against its nominal dose (a check of axes and assignment): Fig. 3: 0.83, 0.88, 1.05; Fig. 4:
0.98, 0.98, 1.09; Fig. 5: 0.91, 0.86, 1.31; Fig. 6: 0.82, 0.83, 0.88; Fig. 7: 0.88. Twelve of thirteen lie within 0.82-1.09;
Fig. 5 at 1e15 gives 1.31, outside the +-5 % the paper states for concentrations: its overlay follows the printed line, the
axis ticks are those of the other curves of the same panel (0.91, 0.86), so this is recorded as a property of the printed
curve, NOT explained. Every quantity below is relative to the curve's own maximum, so a wrong absolute scale does not enter.

## Quantity
As in Phases 5f / 5k / 5bj: the depth where the profile falls k half-decades below its own maximum (deepest crossing;
50 A bins in the simulation), compared with the same reading of the SIMS line. Levels fixed here from the SIMS curves alone,
before any run: all levels above 1e16 that lie on the falling edge behind the last shoulder, at most 5 (ion statistics):
| figure | 1e13 | 1e14 | 1e15 | 1e16 |
|---|---|---|---|---|
| 3 / 7, [110] | 1, 2 (5418, 5739 A) | 1-4 | 2-5 (level 1 lies on the plateau between the two humps) | 3-5 (levels 1, 2 lie on the surface peak) |
| 4, [100] | 1-3 (2708, 3162, 3387 A) | 1-5 | 1-5 | |
| 5, (111) plane | 2, 3 (level 1 lies on the surface peak) | 2-5 | 3-5 | |
| 6, [211] | 2, 3 (level 1 lies on the shoulder) | 2-5 | 3-5 | |
A level with fewer than 40 ions in its bin is not counted. Errors: 8 disjoint subsets / sqrt 8 (Phase 5az).
Reported beside it, no verdict (it depends on the oxide, which the authors fitted): the share of the profile beyond
0.25 um (Fig. 3) or 0.20 um (Figs. 4-6).
A curve is FITTED if every verdict level is within 10 % (the tolerance of the earlier phases; the depth scale alone is
+-5 %), FAR if any level is off by more than 25 %, MISSED otherwise; UNDECIDED if a level is within 2 honest errors of the
10 % line or has too few ions.

## Runs (compare_hobler95.py; own runs/ folder)
implant_si('B', 20 keV), 300 K, depth 9000 A, default 400 dose steps; wafer='110', flat=(1,-1,1) for Figs. 3, 5, 6, 7 (the
flat is the <111> edge = the tilt axis; `compare_hobler95.py geometry` asserts that at twist 0 the beam stays in the (1-11)
plane and that tilt 30 is exactly [121]; logged in geometry.log before this commit); the default (100) wafer for Fig. 4.
- 1e13: 'srim, no damage' and 'preset, no damage' (as in Phase 5bj), 102,400 ions.
- every dose: 'preset, damage' (preset 'boron_imsil', default damage numbers of the code: f_rec 0.139, N_sat 4e21, default
  de-channeling rule), 102,400 ions at 1e13 and 1e14, 409,600 at 1e15 and 1e16.
Sensitivity rows, no verdict, fixed now: Fig. 3 at 1e13 with a bare surface, with 20 A oxide, with divergence 0.5 deg;
Fig. 6 at 1e13 with tilt 31; Fig. 3 at 1e15 and Fig. 7 with the paper's own damage numbers passed explicitly
(f_rec = 1/8, N_sat = 4e21).
NOT run: the paper's own stopping set (q 0.12, y 0.16 eV^-0.12, f 0.6). It cannot be passed to the code without adding a
table, and adding one is the user's decision; it is put to him in the report.

## Statements fixed beforehand
- PRIMARY, [110] at 1e13 (Fig. 3), preset, no damage: THE EXCESS IS CONFIRMED by independent data if both levels are more
  than 25 % too deep; THE EXCESS IS NOT CONFIRMED (the preset fits the independent data, and the disagreement of Phases
  5k-5bj is then with Cai's Fig. 2 only) if the curve is FITTED; otherwise MIXED, with the numbers.
- CONTROL, [100] at 1e13 (Fig. 4), preset, no damage: FITTED or not. (Same paper, same SIMS; the preset was validated on
  (100) wafers before.) If the control is not fitted, the primary is read with that in mind and said so.
- Secondary, counted and listed, no single verdict: the other eleven curves with 'preset, damage' (dose series along
  [110] and [100]; (111) plane and [211] at three doses); srim beside the preset at 1e13.
- Nothing is adopted or changed.

## Disclosure (what was seen before the runs)
- The figures were looked at, with the authors' own histograms (their simulator, fitted to these data, ends at about
  0.6 um along [110]); the SIMS level depths above were printed.
- The SIMS edge along [110] at 20 keV lies at 5418 A (level 1). Cai's Fig. 2 has 2920 A at 15 keV and 4566 A at 35 keV at
  the same level: this paper's 20 keV profile is DEEPER than Cai's 35 keV profile. The preset gave 4511 A at 15 keV and
  7120 A at 35 keV on a real (110) wafer (Phase 5bj). So the result is EXPECTED to be: the preset close to this paper's
  data, i.e. "not confirmed". No 20 keV run on a (110) wafer exists; nothing of this phase has been simulated.
- The authors write that their own simulation does not reproduce the shape of the [110] trailing edge at the lower
  levels ("not understood at present"); a growing deviation with level would be in line with that.
- Phase 5bj noted that Cai's <110> depths times cos 45 deg... the reverse: that the simulated depths times cos 45 deg agree
  with Cai (+9 to -7 %). If the preset fits here, that reading (Cai's depth axis measured along the normal of tilted (100)
  wafers, or an equivalent factor) becomes the candidate explanation; it stays a hypothesis: Cai's paper does not say so.
