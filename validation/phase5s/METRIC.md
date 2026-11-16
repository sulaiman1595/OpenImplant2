# Phase 5s - dose-step convergence of the earlier implant_si results (fixed BEFORE the runs)

Written 2026-11-15 on branch phase5s-dose-steps and committed before any of these runs.

Why: Phase 5r found that implant_si's default of 50 dose steps is not converged for P 25 keV at
1.5e15 on axis (the first step sees a perfect crystal; 400 steps were needed). Every earlier
comparison of the statistical dose model was run with 50 steps. This phase is a numerical check:
no model, parameter or default changes; nothing is chosen.

Callers of implant_si (grep in validation/): phase5a compare.py (Tian 1998 SIMS curves, all species,
up to 8e15), phase5p tian_reruns.py (the boron curves with the preset), phase5e (damage_model
'tian1997', not adopted), phase5i / phase5p Park screen-oxide tests (B 1e14), phases 5f / 5g / 5k / 5l /
5m / 5n / 5o (doses 1e13-1.5e13), phase4 gate4 and pc_run error checks (As, tilted; gate4 already
compares 25 with 100 steps).

What is run (64,000 ions as in Phases 5a / 5p; same seeds; the 50-step runs are the cached ones):
A. The 13 Tian curves of Phase 5a, statistical model, default srim stopping: 50 / 200 / 400 steps.
B. The 7 boron curves with preset='boron_imsil' (Phase 5p part A): 50 / 200 / 400 steps.
C. Spot checks, 50 against 400 steps: Park case B 80 keV, 1e14, bare, 0/0 (Phase 5i quantity: depth at
   1e17 and 3e16); Cai-type low dose B 15 keV 1e13 0/0 with the preset (depth at C_max 10^(-k/2)).
(400 steps with 64,000 ions needs chunk=32; the random streams are per ion, so chunk does not change
results: checked on one case, bit for bit, before the runs.)
Not re-run: Phase 5e (model not adopted), KADM (it has no dose steps of this kind).

Quantities: exactly those of Phase 5a / 5p (depth d_k at C_max x 10^(-k/2), half-decade levels,
jackknife over 20 groups; a level is used if the run has at least 20 ions beyond it).
- A curve is CONVERGED AT 50 if every level used at both step numbers agrees between 50 and 400 steps
  within 3 % or within 2 combined jackknife sigma. 200 against 400 is reported the same way; if 200
  and 400 disagree, 800 steps are added for that curve.
- For every curve the comparison with the SIMS (relative depth error per level, RMS over the levels,
  as in Phase 5p) is given for 50 steps and for the largest step number run, and the summary
  statements of Phases 5a / 5p that change are listed.

Disclosure: the 50-step results are known (VALIDATION.md, Phases 5a and 5p). Expectation from Phase
5r: more steps make high-dose near-axis tails shallower; boron has a small f_rec (0.139), so the
effect may be small. Not known.
