# Phase 5az - why do small and large runs differ? Then: which earlier verdicts are exposed (fixed BEFORE the analysis)

Written 2026-11-16 on branch phase5az-error-check. The user asked for a re-check of earlier results (answer "Yes").

## The finding to explain (Phase 5ay)
The same BF2 curves with 102,400 and with 1,638,400 ions gave level depths that differ by up to 8 jackknife errors.
Three candidate causes, with different consequences:
- (a) the jackknife error is too small: the depth of the deepest crossing of a noisy histogram is not a smooth statistic.
  Would affect every phase, low dose included.
- (b) the reading is biased at low counts (noise on a shallow tail moves the deepest crossing). Every phase.
- (c) the simulation itself depends on the number of ions per dose step (400 steps: 256 ions per step with 102,400 ions,
  4,096 with 1,638,400). Only damage-affected runs.

## Step 1 (no new runs): subsets.py
Each of the 18 cached 1,638,400-ion runs of Phase 5ay (validation/phase5ay/runs/*_16x.npz) is split into 16 disjoint subsets
(every 16th stopped ion, so every dose step is sampled); each subset is a 102,400-ion sample of the LARGE run's physics.
For every curve, setting and level of Phase 5ay: the depth from the full run, from each subset (with its own jackknife
error over 20 groups), and the depth of the actual 102,400-ion run (compare_gupta.json).
Readings fixed beforehand (levels that not all subsets reach are left out and counted):
- (a) R = standard deviation of the 16 subset depths / mean subset jackknife error. Jackknife ADEQUATE if the median R over
  all levels is <= 1.5 and fewer than 10 % of levels have R > 3; otherwise UNDERSTATED (report median and maximum).
- (b) bias = mean of the subsets - full run. Reading BIASED if at more than 10 % of the levels |bias| > 3 sd / 4 (three
  standard errors of the mean) and > 1 % of the depth.
- (c) z = (actual small run - mean of the subsets) / sd. ION-NUMBER DEPENDENCE of the simulation is indicated if more than
  10 % of the levels have |z| > 3 (expected by chance: under 1 %).

## Step 2 (new runs; fixed here, run whatever step 1 says): seeds.py
- Eight seeds at 102,400 ions for the two worst cases of Phase 5ay (model A, 1e13, 0 / 0; boron alone, 1e14, 8 / 30): scatter
  between independent small runs against their jackknife errors, and their mean against the large run.
- Damage-free control: boron 15 keV, 1e13, rotation 30 / tilt 4, the setting of Phase 5ax but damage=False: eight seeds at
  102,400 ions and one run at 1,638,400. With independent ions (c) cannot act: any excess scatter here is (a) or (b).
- Convergence of the large run: one curve (model A, 1e14, 0 / 0, the curve that missed) at 6,553,600 ions (16,384 per step):
  "converged" if every level is within 1 % of the 1,638,400-ion depth.

## Step 3: screening of earlier phases (rule fixed here)
If (a) or (b): every phase with cached runs is screened without new simulations where the cache allows it (subsets, or the
honest scatter factor found in step 1 applied to its logged errors); a level is EXPOSED if it lies within two honest
errors of its tolerance line. Priority: the comparisons behind the user's preset decisions (boron_imsil: Phases 5k, 5af,
5ag, 5p / 5s; phosphorus_imsil: 5n, 5r, 5w; arsenic_weak: 5aj, 5am) and verdicts recorded as marginal (5ar, 5aw, 5ax).
If (c): the exposure is limited to damage-affected runs with few ions per step; the same list is screened for ions per
step, and a sample is re-run at 4,096 ions per step with its own addition to this METRIC before it is run.
Earlier verdicts stand as logged; this phase reports "state then / state now / changed" as labelled additions.
No code change. Any change of a default or of the guidance on ion numbers is the user's decision.

## Addendum, written after steps 1-3 and before step 4 (2026-11-16)
Known when this was written: steps 1-3 (subsets.log, seeds.log, screen.log). The reading "the single-run jackknife is
erratic" was NOT one of the three fixed above; it was found afterwards.
Step 4 (rerun.py), fixed here:
- The levels screen.py found exposed are re-run with 16 times the ions, every setting as then: Phase 5k, Cai 7 / 30 at 15
  and 35 keV with the preset set (819,200 ions; n_batches 50, no damage, 16 A oxide); Phase 5ar, Tian BF2 5e14 with model A
  (1,638,400); Phase 5aw, Klein bare at 15 keV 0 / 9, 35 keV 0 / 9, 35 keV 30 / 4 (1,638,400). Judged with the tolerance of
  their phase and honest errors (8 disjoint subsets / sqrt 8); borderline = within two honest errors. Reported as
  "state then / state now"; the earlier verdicts stand as logged.
- Phase 5ay re-judged with honest errors (the 1,638,400-ion runs; sd of the 16 subsets / 4).
- The honest-error estimator checked on the 24 seed runs; how often the single-run jackknife is under half the true scatter.
Step 4b (screen_generic.py): the phases not screened in step 3 (5af, 5ag, 5p, 5s, 5n, 5r, 5w, 5aj, 5am): honest relative
errors of level depths from every cached run, and a count of logged deviations near a 10 % line. Approximate by design
(it does not redo their comparisons); it says where to look.
