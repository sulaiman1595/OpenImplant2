# Phase 5be - a cone model for the beam divergence (opt-in), and what it changes (fixed BEFORE the comparison runs)

Written 2026-11-16 on branch phase5be-cone-divergence, committed with the code, the test and the scripts before any
comparison run. The user left the choice of work to this session ("pick what makes more sense", "continue"); this removes
an approximation used in Phases 5ax-5bd (a Gaussian standing in for the cone the papers describe).

## The option (R6: off by default; the default path is unchanged bit for bit)
`divergence_model='cone'` in engine.beam_directions / engine.simulate / crystal.simulate_si / implant_si / implant_kadm and
`--divergence-model cone` on the command line: the beam directions are spread uniformly in solid angle within a cone of
half angle `divergence` about the beam axis. Source (R2): Klein, Park, Tasch, IEEE Trans. Electron Devices 39, 1614 (1992),
read in full: "Two different models for the beam divergence are now available, one which spreads the incoming ion beam
isotropically within a cone defined by the divergence angle characteristic of the ion implant machine, and a second
which gives a Gaussian spread ... where the input divergence angle sets the three-sigma angle". "Uniform in solid angle"
is this code's reading of "isotropically within a cone". The second model is the existing default with divergence / 3.
Default `divergence_model='gaussian'`: the code path of every earlier phase.

## Regression (regress.sh), before the comparison
pytest (87 tests: one new, for the cone directions); gate4 against its reference log; cached runs reproduced exactly with
the default model: one without divergence (Phase 5aw), one with divergence 0.25 through a 10 A oxide (Phase 5ax), one
with damage at 8e15 (Phase 5bd), and one BF2 run (Phase 5ay).

## Comparison (compare_cone.py)
The verdict geometry of Phase 5ax again (Klein boron 15 and 35 keV, 1e13; eight off-axis curves and two on-axis; preset,
oxide 10 A, 409,600 ions) with divergence_model='cone', divergence 0.5 (the stated half angle), against the cached
Gaussian runs of Phase 5ax (standard deviation 0.25 = the same variance). Level depths at 1e17, 10^16.5, 1e16; errors from
8 disjoint subsets; states by the rule of Phase 5ax with honest errors, for BOTH models (so like for like).

## Statements fixed beforehand
- The Gaussian of equal variance "was an adequate stand-in" if every one of the 30 level depths differs by less than 2 %
  between the two models and no curve changes between FITTED and MISSED; otherwise it "was not", and the earlier phases
  that used it (5ax, 5ay, 5ba, 5bb, 5bd) are named as affected (not re-run here).
- Reported: the states of the ten curves with the cone model.
- Nothing becomes a default; no preset changes.

## Disclosure
Known: Phase 5ax with the Gaussian 0.25: 7 fitted, 1 undecided (15 keV 30 / 4), both on-axis curves fitted; with 0.167: 6 / 1 / 1.
The divergence acts mainly near the axis. No cone run exists except the direction test (no transport).
