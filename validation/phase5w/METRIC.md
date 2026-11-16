# Phase 5w - phosphorus 140 keV against Posselt et al. 2003 (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5w-posselt2003 and committed, with the digitised curves, the
digitiser and the script, before any simulation of this project is compared with these data.

## Why this data set
Phases 5r-5v left one question open: near a channel at high dose the default de-channeling rule and
the five times weaker one (the interstitial mode) bracket the Tian data, and the unstated surface
oxide decides between them. Posselt, Maeder, Groetzschel, Behar, Appl. Phys. Lett. 83, 545 (2003)
(read in full) give P 140 keV into (001) Si along [001] (aligned by the RBS/C procedure) and at
7 deg tilt / 22.5 deg rotation, at about 5e13 and 5e15 cm^-2 (exact doses in the figures), at room
temperature and at 300 / 350 C, with SIMS (stated accuracy of the depth calibration 5-10 %). At
300 / 350 C "damage buildup does not occur" (their finding), so those four curves test stopping and
lattice vibrations WITHOUT a damage model, and the four RT curves then test the damage treatment.
Surface: their simulations assume a native oxide of 1.5 nm (a simulation setting of the authors, not
a measurement); it is used here as the nominal condition, with 0 A as a sensitivity row.

## Data
Figs. 1 and 2, thick black lines, digitised by digitise_posselt.py (axes from the tick marks, residual
<= 0.002 decades; overlays in validation/phase5w/overlays inspected). Eight curves, data/posselt2003.
Limits of the digitisation: near the maximum the lines of both orientations and the histograms lie on
top of each other (not digitised); fig2a 7 deg only down to 3e18 (below that the line is noisy and its
histogram runs beside it); fig2b 0 deg down to 2e18; fig1b 0 deg from 484 nm on.
(Added after the first comparison: fig2b 0 deg had a gap from about 520 to 755 nm under two of its
levels; it was closed with a third segment and the curve now runs to 1009 nm; see VALIDATION.md.)

## Quantities
Depth of the deepest crossing of a level (absolute concentration; simulation: counts per 200 A bin x
stated dose / (ions started x bin width); jackknife over 20 groups). Levels:
| curve | levels (cm^-3) |
|---|---|
| fig1a / fig1b, 0 deg (5.94e13 RT; 5.77e13 350 C) | 3e17, 1e17, 3e16 |
| fig1a / fig1b, 7 deg (6.61e13 RT; 5.42e13 350 C) | 3e17, 1e17, 3e16 |
| fig2a 0 deg (4.8e15 RT) | 1e19, 3e18, 1e18, 3e17, 1e17 |
| fig2a 7 deg (6.71e15 RT) | 1e19, 3e18 |
| fig2b 0 deg (5.16e15, 300 C) | 3e19, 1e19, 3e18 |
| fig2b 7 deg (5.98e15, 350 C) | 3e19, 1e19, 3e18, 1e18 |
A level is used if the digitised curve crosses it; a level beyond which a model has fewer than 20
ions counts as not fitted for that model. FITS a curve = every used level within +-10 % in depth.

## Simulations
implant_si, P 140 keV, 409,600 ions, crystal depth 20,000 A, oxide 15 A (row 'ox15', nominal) and 0 A
(row 'ox0'), divergence 0, 400 dose steps (400 against 800 checked on fig2a 0 deg for every damage
model), temperature as stated (300 K; 573 K; 623 K) with this code's Debye temperature (490 K;
Crystal-TRIM uses 500 K).
Part A - no damage (damage=False), the four curves at 300 / 350 C. Candidates: stopping srim (default)
and imsil (stopping='hobler', hobler_table='imsil': IMSIL phosphorus set).
Part B - damage, the four RT curves. For each stopping: REF = default dose model (f_rec 1.0, N_sat 2e22,
rho_a 2e22) and I2 = interstitial mode with vacant sites removed, f_rec 0.8, N_sat = N_Si (Herzog's
25 keV calibration).
Rule: Part A: a stopping PASSES if in one oxide row it fits all four hot curves. Part B: a
(stopping, damage) pair PASSES if in one oxide row it fits all four RT curves; it is only meaningful
for a stopping that passed Part A, and is reported for both anyway. Nothing is adopted in any case.
Also reported (diagnostic, the paper's main finding): on axis at low dose the profile is deeper at RT
than at 350 C, at high dose the opposite: sign of depth(RT) - depth(hot) at the 1e17 (low dose) and
3e18 (high dose) levels, SIMS against each model.

## Disclosure
The figures were looked at while digitising, including the Crystal-TRIM histograms (which follow the
SIMS closely with their own fitted parameters C_el = 1.38, C_a, p_t). Known from earlier phases: srim
stopping is 20-45 % too shallow on axis for boron and for 25 keV phosphorus; the IMSIL P set gets
Herzog's 25 keV channelled ranges right. One timing run was made (25,600 ions, both stoppings, fig2a
conditions): only the run time and the number of stopped ions were printed. No simulated profile has
been compared with these curves. Expected outcome: not known.
