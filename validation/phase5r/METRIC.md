# Phase 5r - metric for the phosphorus dose dependence against Herzog et al. (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5r-imsil-damage and committed, with the digitised curves, the
digitiser and the scripts, before any simulation of this project is compared with the higher-dose
curves.

## Question
Herzog et al. (ESSDERC 95, read in full) give IMSIL's damage settings for phosphorus: modified
Kinchin-Pease, E_d = 15 eV, nu_stable = nu_gen f_rec (1 - N_V / N_sat), f_rec = 0.8 ("determined
from the 1e14 cm^-2 implantation"), N_sat = N_Si ("concluded from the high dose implantations");
"interstitials are located at random positions in the lattice". Does this engine, with those numbers,
reproduce the decrease of the channeling tail with dose that the paper's SIMS curves show?

## What the paper does NOT give (R4)
implant_si turns damage into de-channeling by the MCIMPL rule: a collision partner is placed at random
with probability (rho_V + rho_I) / rho_a, rho_a = 2e22 cm^-3 (Hoessinger eq. 3.174). IMSIL instead
puts interstitials at random positions; no density like rho_a is stated, and the rule of this code
is not that mechanism (same mapping problem as Phase 5e). f_rec and N_sat were fitted with IMSIL's
mechanism, so with this code's rule they are not "IMSIL's damage model". The density is therefore a
new explicit input, implant_si(rho_dechannel=...), default None = 2e22 (default path bit for bit).

## Data
Fig. 1 panels c ([100], doses 1.5e13 / 1.5e14 / 1.5e15) and a (tilt 7, 1.3e13 / 1.2e14 / 1.2e15; doses
read on the page image). Lowest dose: Phase 5n curves. Two higher doses: digitise_herzog_doses.py
(line following from seeds; overlays in validation/phase5r/overlays inspected). In panel c the SIMS
lines of the two higher doses cannot be told apart beyond about 0.17 um: one common tail
(c_sims_merged_tail.csv), used for both through its straight-line fit (rms scatter 0.042 decades =
about 55 A). Panel d ([110]) is NOT digitised for the higher doses: lines and staircases lie on top of
each other in the plateau.

## Quantities
Depth of the deepest crossing of a level (as Phase 5n: 100 A bins, concentration = counts x stated
dose / (ions started x bin width); jackknife over 20 groups), DIVIDED by the reference depth d_ref =
depth of the 1e17 level of the lowest-dose curve of the same panel (SIMS: its own; simulation: the
candidate's own lowest-dose run in the same row). The ratios measure how the tail changes with dose
and leave the unsettled lowest-dose baseline (Phase 5n: stopping, oxide) out.
| panel | dose | levels (cm^-3) |
|---|---|---|
| c DECISION | 1.5e14 | 3e18; 1e18 and 3e17 (merged tail) |
| c DECISION | 1.5e15 | 3e19, 1e19, 3e18; 1e18 and 3e17 (merged tail) |
| a VETO | 1.2e14 | 3e18, 1e18, 3e17, 1e17 |
| a VETO | 1.2e15 | 3e19, 1e19, 3e18, 1e18, 3e17, 1e17 |
A level is used if the SIMS curve crosses it. Each candidate is judged on its own ion count: a level
beyond which a candidate has fewer than 20 ions counts as NOT fitted for that candidate (its tail is
missing). FITS a panel = every used ratio within +-10 %. Absolute depth errors are reported, not judged.

## Candidates (all with the IMSIL phosphorus stopping P1: stopping='hobler', hobler_table='imsil')
| name | f_rec | N_sat | rho_dechannel | what it is |
|---|---|---|---|---|
| D0 | 1.0 | 2e22 | 2e22 | this code's default for P (Wittmann Table 3.4; MCIMPL) |
| D1 | 0.8 | N_Si | 2e22 | Herzog's numbers through this code's rule: a HYBRID, this code's mapping |
| D2 | 0.8 | N_Si | N_Si | both defect kinds counted, relative to the atom density (choice of this code) |
| D3 | 0.8 | N_Si | 2 N_Si | random partner with probability N_I / N_Si: this code's reading of "interstitials at random positions" (vacancies not counted) |
N_Si = 8 / a^3 = 4.99e22 cm^-3. None of D1-D3 is the published model; the rows show how much the
unstated rule matters.

## Rows and rule
Oxide 0 and 10 A (unstated; Phase 5n rows), divergence 0, 300 K, 51,200 ions per run, crystal depth
8000 A. A candidate PASSES if in at least one of the two rows it fits panel c and panel a (same row).
Nothing is adopted in any case: no default changes, no preset (that is the user's decision).

## Preconditions (run first; predisclosure.py)
1. De-channeling probability against dose for D0-D3 from the generated-defect profile of a
   damage-free run (no SIMS involved): shows which doses can distinguish the candidates.
2. Dose steps: implant_si applies the dose in n_batches steps, the first step sees a perfect crystal.
   Panel c, 1.5e15, oxide 0, D1 and D3, with 50 / 200 / 400 steps: the ratios at 3e18 and 3e17 must
   agree between two successive step numbers within 3 % (or 2 jackknife sigma). The smallest step
   number that agrees with the next one is used for ALL runs of the comparison.

## Disclosure
f_rec and N_sat were fitted by the authors on these same 1e14 and 1e15 curves (CALIBRATION, R5), with
IMSIL; this is a test of this engine and of the mapping, not of the parameters. Known before the run:
Phase 5n (lowest dose; P1 fits panels a and d without oxide, +13 % at one level of c; 10 A oxide
15-23 % too shallow; damage at 1.5e13 alone moves the mean depth by 23 % with D0). The figure and the
overlays have been looked at, including the paper's IMSIL staircases. SIMS reference values from the
digitiser log: panel c merged tail 1e18 at 1835 A, 3e17 at 2510 A. No simulation of this project has
been compared with the higher-dose curves. Expected outcome: not known.

## Addendum after the preconditions (2026-11-15, before compare_doses.py was run)
predisclosure.log: with 50 dose steps the high-dose tail is NOT converged (D1, 1.5e15: ratio at 1e18
0.79 with 50 steps, 0.54 with 200, 0.51 with 400). By the rule as written 200 steps would be used (it
"agrees" with 400 only through the 2-sigma clause, the jackknife error of one level being large).
Two changes, both on the side of numerical accuracy, both made before the comparison script was run:
- 400 dose steps for all runs (checked against 800 steps, steps800.log: D0, D1, D3 agree within 2 %
  at every level that has enough ions);
- 204,800 ions per run instead of 51,200: at 1.5e15 the 3e17 level has only 11-52 ions beyond it with
  51,200 ions (it sits at the 20-ion limit), and the deepest crossing is then noisy.
Disclosure: the SIMS ratios were known from the digitiser when the step-check numbers were looked at
(e.g. panel c, 1.5e15: 0.52 / 0.68 / 0.93 at 3e18 / 1e18 / 3e17), so the direction of the outcome for
D0, D1 and D3 without oxide was visible before the formal comparison. Levels, tolerance, candidates,
rows and the rule are unchanged.
