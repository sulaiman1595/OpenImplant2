# Phase 5bl - boron at high dose on axis: one de-channeling strength for both data sets? (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bl-boron-rule; committed with the script before any new run. The user said: start
everything that is recommended (the plan given to him after Phase 5bk, step 2).
CORRECTION of that plan: it called Fig. 2 of Hobler et al. 1995 (35 keV, tilt 7) "a third data point from the same lab".
It is not: its measured lines are from Tasch et al., J. Electrochem. Soc. 136, 810 (1989) (the paper's Ref. 33), i.e. the
Texas group; its rotation angle is not given in the caption. It is NOT used here.

## The question
Phase 5bk: on the high-dose on-axis boron implants of Hobler et al. 1995 the default rule (rho_dechannel = 2e22) shuts
the channels too strongly; the weak rule (2 N_Si = 1e23) and the paper's mechanism fit the level depths. Phase 5bd: on
Klein's 15 keV on-axis series the default fits 3 of 4 curves and the weak rule is 8-27 % too deep. Phase 5v: the
interstitial mechanism made Tian's 8e15 "1 / 0" boron curves worse (3-4 % RMS -> 15-27 %).
Is there a strength in between that fits both, and does the paper's mechanism fit Klein's series?

## What is already settled without runs
The DOSE is not the reason: Klein's 5e14 and 2e15 bracket Hobler's 1e15. With the default rule Klein has -3 to -8 % at
both, Hobler [100] -9 to -25 %; with the weak rule Klein has +1 to +8 % (5e14) and +8 to +27 % (2e15), Hobler +12 to -3 %.

## Runs (rule_scan.py)
Preset 'boron_imsil', default damage numbers, 400 dose steps; each data set with the settings and the reading of its own
phase (Klein: oxide 10 A inferred, divergence 0.25, 819,200 ions, depths at the three normalised levels; Hobler: oxide
15 A / 10 A (the authors' fits), no divergence, 409,600 ions, level depths below the own maximum, verdict levels as in
Phase 5bk). Curves: Klein 2e15 and 8e15; Hobler [100] 1e15, [110] 1e15, [110] 1e16.
Settings: rho_dechannel = 2e22 (default; cached runs), 4e22, 7e22, 2 N_Si (weak; cached where they exist), and the paper's
mechanism (dechanneling='interstitial', vacated sites kept, f_rec 1/8, N_sat 4e21; cached for Hobler).
4e22 and 7e22 are NOT published values: they are a scan of this project, for diagnosis only (R2, R5); neither can become
a default or a preset by this phase.

## Criteria fixed beforehand
- A curve FITS if every level is inside its tolerance (10 %; for Klein the larger of 10 % and the reading half-width, as
  in Phase 5bd) by more than 2 honest errors (8 subsets); NOT if a level is outside by more than 2 errors; UNDECIDED
  otherwise (also when a level has fewer than 40 ions in its bin).
- For the two Hobler curves at 1e15 additionally the CHANNELED-SHARE RATIO: (share of the profile beyond 0.20 um for
  [100], 0.25 um for [110]) at 1e15 divided by the same at 1e13, simulated over measured; inside 0.80-1.25, else NOT.
  (The ratio to 1e13 largely cancels the oxide, which the authors fitted. Measured ratios: [100] 0.134 / 0.248 = 0.54;
  [110] 0.369 / 0.561 = 0.66. The 1e13 simulation is the default-rule run of Phase 5bk for every setting: at 1e13 the
  damage changes the level depths by at most 2 points. The tolerance is a choice of this phase: SIMS concentration +-5 %,
  the reading of two integrals.)
- A setting FITS BOTH if all five curves FIT; DOES NOT FIT BOTH if any is NOT.
- Statements: which of the four strengths fit both (possibly NONE: then the cause lies outside this one number); whether
  the paper's mechanism fits both.
- Nothing is adopted or changed. A preset is the user's decision.

## Disclosure
Known before the runs: default and weak for Klein (all levels), default for all Hobler curves, weak for Hobler [100] and
[110] at 1e15, the mechanism for all three Hobler curves (level depths and shares; Phase 5bk). Default: Hobler share
ratio = (0.155 / 0.582) / 0.66 = 0.40 for [110] and (0.049 / 0.259) / 0.54 = 0.35 for [100]: NOT. Weak: [110]
(0.452 / 0.582) / 0.66 = 1.18, [100] (0.168 / 0.259) / 0.54 = 1.20: inside; [100] level 1 at +11.8 +- 0.4 %: outside.
So "default" and "weak" are already known not to fit both; the open cells are 4e22 and 7e22, the mechanism on Klein, and
the weak rule at 1e16. Expected from the logged numbers: at best a narrow window; the mechanism probably too deep for
Klein (as for Tian's curves in Phase 5v). Not known.
